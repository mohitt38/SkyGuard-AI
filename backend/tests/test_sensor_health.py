from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from app.services.sensor_health import compute_health


def _obs(i: int, missing: bool = False):
    ts = datetime(2026, 1, 2, tzinfo=UTC) + timedelta(minutes=10 * i)
    return SimpleNamespace(
        id=i + 1,
        station_id="AWS_001",
        timestamp=ts,
        temperature_c=None if missing else 25.0,
        pressure_hpa=1012.0,
        humidity_pct=70.0,
    )


def _anom(obs_id: int, kind: str = "SPIKE"):
    return SimpleNamespace(observation_id=obs_id, anomaly_type=kind)


def test_health_perfect_series() -> None:
    observations = [_obs(i) for i in range(30)]
    end = observations[-1].timestamp
    health = compute_health(observations, [], end)
    assert health.health_score == 100.0
    assert health.trend == "stable"
    assert health.warning is None


def test_health_drops_with_anomalies_and_warns() -> None:
    observations = [_obs(i) for i in range(20)]
    anomalies = [_anom(i + 1) for i in range(10)]
    end = observations[-1].timestamp
    health = compute_health(observations, anomalies, end)
    assert health.health_score < 75
    assert health.warning is not None
    assert "inspection recommended" in health.warning.lower()
