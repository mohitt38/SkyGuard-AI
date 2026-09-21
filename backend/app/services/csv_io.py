"""CSV load/save for the core observation schema."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from app.core.exceptions import CsvError
from app.schemas.observation import ObservationCreate

REQUIRED_COLUMNS = ["station_id", "timestamp", "temperature_c", "pressure_hpa", "humidity_pct"]


def _parse_timestamp(value: object) -> datetime:
    ts = pd.to_datetime(value, utc=True)
    if pd.isna(ts):
        raise CsvError(f"Invalid timestamp: {value!r}")
    dt = ts.to_pydatetime()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt


def _optional_float(value: object) -> float | None:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, str) and value.strip() == "":
        return None
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise CsvError(f"Non-numeric meteorological value: {value!r}") from exc
    if pd.isna(number):
        return None
    return float(number)


def load_observation_frame(
    path: Path,
    *,
    allow_extra: bool = True,
    coerce_numbers: bool = False,
) -> pd.DataFrame:
    if not path.exists():
        raise CsvError(f"CSV not found: {path}")
    try:
        frame = pd.read_csv(path, dtype=str)
    except Exception as exc:  # noqa: BLE001 — surface file errors to the API
        raise CsvError(f"Could not read CSV: {exc}") from exc
    missing = [col for col in REQUIRED_COLUMNS if col not in frame.columns]
    if missing:
        raise CsvError(f"CSV missing required columns: {', '.join(missing)}")
    if not allow_extra:
        extra = [col for col in frame.columns if col not in REQUIRED_COLUMNS]
        if extra:
            raise CsvError(f"Unexpected columns: {', '.join(extra)}")
    if coerce_numbers:
        for col in ("temperature_c", "pressure_hpa", "humidity_pct"):
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
    return frame


def frame_to_observations(frame: pd.DataFrame, *, skip_invalid: bool = False) -> list[ObservationCreate]:
    rows: list[ObservationCreate] = []
    for idx, record in frame.iterrows():
        try:
            station = str(record["station_id"]).strip()
            if not station or station.lower() == "nan":
                raise CsvError("Missing station_id")
            rows.append(
                ObservationCreate(
                    station_id=station,
                    timestamp=_parse_timestamp(record["timestamp"]),
                    temperature_c=_optional_float(record["temperature_c"]),
                    pressure_hpa=_optional_float(record["pressure_hpa"]),
                    humidity_pct=_optional_float(record["humidity_pct"]),
                )
            )
        except (CsvError, ValueError) as exc:
            if skip_invalid:
                continue
            raise CsvError(f"Row {idx}: {exc}") from exc
    return rows


def load_observations(path: Path, *, skip_invalid: bool = False) -> list[ObservationCreate]:
    return frame_to_observations(load_observation_frame(path), skip_invalid=skip_invalid)


def write_observation_frame(path: Path, frame: pd.DataFrame) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
