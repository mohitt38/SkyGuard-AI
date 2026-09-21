"""CSV replay labelled as Simulated Real-Time Stream."""

from __future__ import annotations

import asyncio
from pathlib import Path

from app.core.config import get_skyguard_config, resolve_path
from app.core.exceptions import CsvError, ReplayBusyError
from app.core.logging import get_logger
from app.db import session as db_session
from app.schemas.observation import ObservationCreate
from app.schemas.replay import ReplayStartRequest, ReplayStartResponse
from app.services.csv_io import load_observations
from app.services.hub import hub
from app.services.ingest import ingest_observation

log = get_logger(__name__)

MODE = "Simulated Real-Time Stream"


class ReplayManager:
    def __init__(self) -> None:
        self.task: asyncio.Task[None] | None = None
        self.running = False

    async def start(self, request: ReplayStartRequest) -> ReplayStartResponse:
        if self.running:
            raise ReplayBusyError()
        cfg = get_skyguard_config()
        csv_path = resolve_path(request.csv_path or cfg.replay.default_csv)
        if not csv_path.exists():
            raise CsvError(f"Replay CSV not found: {csv_path}")
        rows = load_observations(csv_path, skip_invalid=True)
        if request.station_id:
            rows = [row for row in rows if row.station_id == request.station_id]
        rows.sort(key=lambda row: (row.timestamp, row.station_id))
        interval_ms = request.interval_ms or cfg.replay.interval_ms
        if request.reset_db:
            db_session.Base.metadata.drop_all(bind=db_session.engine)
            db_session.init_db()
        self.running = True
        self.task = asyncio.create_task(self._run(rows, interval_ms), name="skyguard-replay")
        return ReplayStartResponse(status="started", mode=MODE, rows_queued=len(rows))

    async def stop(self) -> dict[str, str]:
        if not self.running:
            return {"status": "idle"}
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None
        await hub.broadcast({"type": "replay_status", "payload": {"status": "stopped", "mode": MODE}})
        return {"status": "stopped"}

    async def _run(self, rows: list[ObservationCreate], interval_ms: int) -> None:
        await hub.broadcast({"type": "replay_status", "payload": {"status": "started", "mode": MODE}})
        try:
            for row in rows:
                if not self.running:
                    break
                db = db_session.SessionLocal()
                try:
                    from app.core.exceptions import DuplicateObservationError

                    try:
                        result = ingest_observation(db, row)
                        db.commit()
                    except DuplicateObservationError:
                        db.rollback()
                        await asyncio.sleep(interval_ms / 1000.0)
                        continue
                    await hub.broadcast(
                        {
                            "type": "observation",
                            "payload": {
                                **result.model_dump(mode="json"),
                                "mode": MODE,
                            },
                        }
                    )
                except Exception:
                    db.rollback()
                    log.exception("Replay failed on %s %s", row.station_id, row.timestamp)
                finally:
                    db.close()
                await asyncio.sleep(interval_ms / 1000.0)
            await hub.broadcast({"type": "replay_status", "payload": {"status": "completed", "mode": MODE}})
        except asyncio.CancelledError:
            raise
        finally:
            self.running = False
            self.task = None


replay_manager = ReplayManager()


def default_csv() -> Path:
    return resolve_path(get_skyguard_config().replay.default_csv)
