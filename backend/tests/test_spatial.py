from datetime import datetime, timezone

from app.core.config import DetectionConfig
from app.schemas.enums import AnomalyType
from app.schemas.observation import ObservationCreate
from app.services.detection.spatial import detect_spatial


def test_spatial_fires_when_neighbours_agree_and_this_station_does_not() -> None:
    current = ObservationCreate(
        station_id="DEMO_FAULT",
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        temperature_c=55.0,
        pressure_hpa=978.0,
        humidity_pct=97.0,
    )
    neighbours = [
        {"label": "N", "temperature_c": 31.0},
        {"label": "S", "temperature_c": 31.4},
        {"label": "E", "temperature_c": 30.8},
    ]
    result = detect_spatial(current, neighbours, DetectionConfig())
    assert result.fired is True
    assert result.anomaly_type == AnomalyType.SPATIAL_INCONSISTENCY


def test_spatial_quiet_when_all_points_agree() -> None:
    current = ObservationCreate(
        station_id="LIVE_UDAIPUR",
        timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc),
        temperature_c=31.2,
    )
    neighbours = [
        {"label": "N", "temperature_c": 31.0},
        {"label": "S", "temperature_c": 31.5},
    ]
    result = detect_spatial(current, neighbours, DetectionConfig())
    assert result.fired is False
