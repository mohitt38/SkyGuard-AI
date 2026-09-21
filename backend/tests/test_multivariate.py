from datetime import timedelta

from app.ml.persist import clear_model_cache
from app.schemas.enums import AnomalyType
from app.services.detection.ensemble import detect_observation
from app.services.detection.multivariate import detect_multivariate

from tests.helpers import make_obs


def _joint_obs(last_ts, last, t_delta=12.0, p_delta=-12.0, h_delta=25.0):
    return make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25.0) + t_delta,
        p=(last.pressure_hpa or 1012.0) + p_delta,
        h=min(100.0, (last.humidity_pct or 70.0) + h_delta),
    )


def test_multivariate_layer_flags_joint_tprh(cfg, normal_history, last_ts) -> None:
    current = _joint_obs(last_ts, normal_history[-1])
    result = detect_multivariate(current, normal_history, cfg.detection)
    assert result.fired
    assert result.anomaly_type == AnomalyType.MULTIVARIATE_ANOMALY
    assert result.evidence["temperature_c_joint_flag"]
    assert result.evidence["pressure_hpa_joint_flag"]
    assert len(result.evidence["deviant_variables"]) >= 2
    assert any("changed by" in msg for msg in result.messages)


def test_multivariate_layer_ignores_single_variable(cfg, normal_history, last_ts) -> None:
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25.0) + 12.0,
        p=last.pressure_hpa,
        h=last.humidity_pct,
    )
    result = detect_multivariate(current, normal_history, cfg.detection)
    assert not result.fired
    assert result.evidence.get("temperature_c_joint_flag") is True
    assert result.evidence.get("pressure_hpa_joint_flag") is False


def test_ensemble_classifies_joint_deviation_as_multivariate(normal_history, last_ts, monkeypatch) -> None:
    monkeypatch.setattr("app.ml.infer.load_model", lambda force=False: None)
    clear_model_cache()
    current = _joint_obs(last_ts, normal_history[-1])
    result = detect_observation(current, normal_history)
    assert result.is_anomaly
    assert result.anomaly_type == AnomalyType.MULTIVARIATE_ANOMALY
    assert result.detector_evidence["multivariate"]["fired"]
    assert "changed by" in result.explanation
    assert "probability" not in result.explanation.lower()


def test_univariate_spike_is_not_labelled_multivariate(normal_history, last_ts, monkeypatch) -> None:
    monkeypatch.setattr("app.ml.infer.load_model", lambda force=False: None)
    clear_model_cache()
    current = make_obs(last_ts + timedelta(minutes=10), t=55.0)
    result = detect_observation(current, normal_history)
    assert result.is_anomaly
    assert result.anomaly_type == AnomalyType.SPIKE
