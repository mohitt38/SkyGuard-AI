from datetime import UTC, datetime

from app.schemas.enums import AnomalyType
from app.services.detection.physical import detect_physical
from app.utils.atmosphere import dew_point_c

from tests.helpers import make_obs


def test_dew_point_not_above_temperature_for_valid_pair() -> None:
    td = dew_point_c(25.0, 70.0)
    assert td is not None
    assert td <= 25.0 + 0.3


def test_dew_point_formula_known_ballpark() -> None:
    """Magnus at 20°C / 50% RH is near 9.3°C (published approximation)."""
    td = dew_point_c(20.0, 50.0)
    assert td is not None
    assert 8.5 < td < 10.5


def test_physical_inconsistency_when_rh_above_domain(cfg) -> None:
    ts = datetime(2026, 1, 1, tzinfo=UTC)
    current = make_obs(ts, t=25.0, h=105.0)
    result = detect_physical(current, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.PHYSICAL_INCONSISTENCY


def test_humidity_domain_physical(cfg) -> None:
    ts = datetime(2026, 1, 1, tzinfo=UTC)
    result = detect_physical(make_obs(ts, h=120.0), cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.PHYSICAL_INCONSISTENCY
