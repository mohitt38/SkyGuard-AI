from datetime import UTC, datetime

import pytest
from app.core.exceptions import CsvError
from app.schemas.observation import ObservationCreate
from app.services.csv_io import frame_to_observations, load_observation_frame
from pydantic import ValidationError


def test_valid_observation() -> None:
    obs = ObservationCreate(
        station_id="AWS_001",
        timestamp=datetime(2026, 1, 1, 10, 0, tzinfo=UTC),
        temperature_c=25.4,
        pressure_hpa=1012.3,
        humidity_pct=71.0,
    )
    assert obs.station_id == "AWS_001"


def test_missing_station_rejected() -> None:
    with pytest.raises(ValidationError):
        ObservationCreate(
            station_id="",
            timestamp=datetime(2026, 1, 1, tzinfo=UTC),
            temperature_c=1.0,
            pressure_hpa=1000.0,
            humidity_pct=50.0,
        )


def test_null_values_allowed_for_dropout() -> None:
    obs = ObservationCreate(
        station_id="AWS_001",
        timestamp=datetime(2026, 1, 1, tzinfo=UTC),
        temperature_c=None,
        pressure_hpa=1012.0,
        humidity_pct=70.0,
    )
    assert obs.temperature_c is None


def test_csv_missing_columns(tmp_path) -> None:
    path = tmp_path / "bad.csv"
    path.write_text("station_id,timestamp\nAWS_001,2026-01-01T00:00:00\n", encoding="utf-8")
    with pytest.raises(CsvError, match="missing required columns"):
        load_observation_frame(path)


def test_csv_invalid_number(tmp_path) -> None:
    path = tmp_path / "garbled.csv"
    path.write_text(
        "station_id,timestamp,temperature_c,pressure_hpa,humidity_pct\n"
        "AWS_001,2026-01-01T00:00:00,not-a-number,1012.0,70.0\n",
        encoding="utf-8",
    )
    frame = load_observation_frame(path)
    with pytest.raises(CsvError, match="Non-numeric"):
        frame_to_observations(frame)


def test_csv_skip_invalid(tmp_path) -> None:
    path = tmp_path / "mixed.csv"
    path.write_text(
        "station_id,timestamp,temperature_c,pressure_hpa,humidity_pct\n"
        "AWS_001,not-a-time,25.0,1012.0,70.0\n"
        "AWS_001,2026-01-01T00:00:00,25.0,1012.0,70.0\n",
        encoding="utf-8",
    )
    from app.services.csv_io import load_observations

    rows = load_observations(path, skip_invalid=True)
    assert len(rows) == 1


def test_station_timestamp_survives_storage_and_refresh(client) -> None:
    source = {"station_id": "TEST_TZ", "timestamp": "2026-01-01T15:30:00+05:30", "temperature_c": 24}
    saved = client.post("/api/v1/observations", json=source).json()
    assert saved["observation"]["timestamp"] == "2026-01-01T10:00:00Z"
    fetched = client.get("/api/v1/observations", params={"station_id": "TEST_TZ"}).json()
    assert fetched["items"][0]["timestamp"] == saved["observation"]["timestamp"]
