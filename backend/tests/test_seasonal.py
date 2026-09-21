from datetime import datetime, timezone

from app.core.config import DetectionConfig
from app.schemas.observation import ObservationCreate
from app.services.detection.seasonal import detect_seasonal


def test_seasonal_fires_far_from_hourly_typical() -> None:
    current = ObservationCreate(
        station_id="DEMO_FAULT",
        timestamp=datetime(2026, 1, 1, 10, tzinfo=timezone.utc),
        temperature_c=55.0,
    )
    result = detect_seasonal(current, {"temperature_c": 31.0, "n": 14}, DetectionConfig())
    assert result.fired is True


def test_seasonal_quiet_near_typical() -> None:
    current = ObservationCreate(
        station_id="LIVE_UDAIPUR",
        timestamp=datetime(2026, 1, 1, 10, tzinfo=timezone.utc),
        temperature_c=31.4,
    )
    result = detect_seasonal(current, {"temperature_c": 31.0, "n": 14}, DetectionConfig())
    assert result.fired is False
