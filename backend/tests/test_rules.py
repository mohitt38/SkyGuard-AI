from datetime import timedelta

from app.schemas.enums import AnomalyType
from app.services.detection.rules import detect_rules
from app.services.detection.types import HistoryRow

from tests.helpers import make_obs


def test_spike_detector(cfg, normal_history, last_ts) -> None:
    current = make_obs(last_ts + timedelta(minutes=10), t=55.0)
    result = detect_rules(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.SPIKE
    assert "Temperature changed" in " ".join(result.messages)


def test_frozen_detector(cfg, last_ts) -> None:
    history = [
        HistoryRow(last_ts - timedelta(minutes=10 * i), 25.4, 1012.0, 70.0) for i in range(8, 0, -1)
    ]
    current = make_obs(last_ts, t=25.4, p=1012.0, h=70.0)
    result = detect_rules(current, history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.FROZEN_VALUE


def test_missing_detector(cfg, normal_history, last_ts) -> None:
    current = make_obs(last_ts + timedelta(minutes=10), t=None)
    result = detect_rules(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.COMMUNICATION_ERROR


def test_humidity_range(cfg, normal_history, last_ts) -> None:
    current = make_obs(last_ts + timedelta(minutes=10), h=140.0)
    result = detect_rules(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.PHYSICAL_INCONSISTENCY


def test_two_variable_jump_is_multivariate(cfg, normal_history, last_ts) -> None:
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 12.0,
        p=(last.pressure_hpa or 1012) - 12.0,
        h=last.humidity_pct,
    )
    result = detect_rules(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.MULTIVARIATE_ANOMALY
    assert len(result.evidence.get("spiked_variables", [])) >= 2


def test_normal_row_not_rule_anomaly(cfg, normal_history, last_ts) -> None:
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 0.1,
        p=last.pressure_hpa,
        h=last.humidity_pct,
    )
    result = detect_rules(current, normal_history, cfg.detection)
    assert not result.fired
