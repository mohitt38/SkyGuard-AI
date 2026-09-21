from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from app.core.config import get_settings, get_skyguard_config, reload_config
from app.db.session import init_db, reset_engine
from app.ml.persist import clear_model_cache
from app.services.detection.types import HistoryRow
from fastapi.testclient import TestClient


@pytest.fixture
def cfg():
    return get_skyguard_config()


@pytest.fixture
def ts() -> datetime:
    return datetime(2026, 1, 1, 10, 0, tzinfo=UTC)


@pytest.fixture
def normal_history(ts: datetime) -> list[HistoryRow]:
    rows = []
    for i in range(20):
        rows.append(
            HistoryRow(
                timestamp=ts + timedelta(minutes=10 * i),
                temperature_c=25.0 + 0.05 * i,
                pressure_hpa=1012.0 - 0.02 * i,
                humidity_pct=70.0 + 0.04 * i,
            )
        )
    return rows


@pytest.fixture
def last_ts(normal_history: list[HistoryRow]) -> datetime:
    return normal_history[-1].timestamp


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    db_path = tmp_path / "test.sqlite"
    monkeypatch.setenv("SKYGUARD_DATABASE_URL", f"sqlite:///{db_path.as_posix()}")
    get_settings.cache_clear()
    get_skyguard_config.cache_clear()
    reset_engine(f"sqlite:///{db_path.as_posix()}")
    init_db()
    clear_model_cache()
    from app.main import create_app

    application = create_app()
    with TestClient(application) as test_client:
        yield test_client
    clear_model_cache()
    reload_config()


@pytest.fixture
def tiny_csv(tmp_path: Path) -> Path:
    path = tmp_path / "tiny.csv"
    path.write_text(
        "station_id,timestamp,temperature_c,pressure_hpa,humidity_pct,is_synthetic\n"
        "AWS_001,2026-01-01T10:00:00,25.1,1012.0,70.0,true\n"
        "AWS_001,2026-01-01T10:10:00,25.2,1012.1,70.2,true\n"
        "AWS_001,2026-01-01T10:20:00,25.3,1011.9,70.1,true\n"
        "AWS_001,2026-01-01T10:30:00,55.0,1012.0,70.0,true\n",
        encoding="utf-8",
    )
    return path
