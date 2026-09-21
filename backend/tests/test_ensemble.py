from datetime import timedelta

from app.ml.persist import clear_model_cache
from app.schemas.enums import AnomalyType
from app.services.detection.ensemble import detect_observation
from app.services.detection.types import LayerResult

from tests.helpers import make_obs


def test_ensemble_detects_spike_and_confidence(normal_history, last_ts, monkeypatch) -> None:
    monkeypatch.setattr("app.ml.infer.load_model", lambda force=False: None)
    clear_model_cache()
    current = make_obs(last_ts + timedelta(minutes=10), t=55.0)
    result = detect_observation(current, normal_history)
    assert result.is_anomaly
    assert result.anomaly_type == "SPIKE"
    assert 0 < result.confidence_score <= 100
    assert result.severity in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}
    assert "Probable anomaly category" in result.explanation
    assert result.detector_evidence["rule"]["fired"]


def test_ensemble_normal(normal_history, last_ts, monkeypatch) -> None:
    monkeypatch.setattr("app.ml.infer.load_model", lambda force=False: None)
    clear_model_cache()
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 0.08,
        p=last.pressure_hpa,
        h=last.humidity_pct,
    )
    result = detect_observation(current, normal_history)
    assert result.is_anomaly is False
    assert result.confidence_score < 50 or result.anomaly_type is None


def test_confidence_is_not_called_probability(normal_history, last_ts, monkeypatch) -> None:
    monkeypatch.setattr("app.ml.infer.load_model", lambda force=False: None)
    clear_model_cache()
    current = make_obs(last_ts + timedelta(minutes=10), t=54.0)
    result = detect_observation(current, normal_history)
    assert "probability" not in result.explanation.lower()


def test_isolation_forest_type_does_not_outrank_univariate_spike(
    normal_history, last_ts, monkeypatch
) -> None:
    ml_layer = LayerResult(
        name="ml",
        fired=True,
        score=0.82,
        anomaly_type=AnomalyType.MULTIVARIATE_ANOMALY,
        evidence={"sklearn_predict": -1, "mapped_score": 0.82},
        messages=["Isolation Forest score 0.82"],
    )
    monkeypatch.setattr("app.services.detection.ensemble.detect_ml", lambda *args, **kwargs: ml_layer)
    current = make_obs(last_ts + timedelta(minutes=10), t=55.0)
    result = detect_observation(current, normal_history)
    assert result.is_anomaly
    assert result.anomaly_type == AnomalyType.SPIKE


def test_weak_isolation_forest_alone_does_not_alert(normal_history, last_ts, monkeypatch) -> None:
    weak = LayerResult(
        name="ml",
        fired=True,
        score=0.55,
        anomaly_type=AnomalyType.MULTIVARIATE_ANOMALY,
        evidence={"sklearn_predict": -1, "mapped_score": 0.55},
        messages=["Isolation Forest score 0.55"],
    )
    monkeypatch.setattr("app.services.detection.ensemble.detect_ml", lambda *args, **kwargs: weak)
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 0.08,
        p=last.pressure_hpa,
        h=last.humidity_pct,
    )
    result = detect_observation(current, normal_history)
    assert result.is_anomaly is False
    assert result.detector_evidence["ml_independent_alert"] is False
    assert result.detector_evidence["ml_independent_min_score"] == 0.70


def test_strong_isolation_forest_can_alert_independently(normal_history, last_ts, monkeypatch) -> None:
    strong = LayerResult(
        name="ml",
        fired=True,
        score=0.82,
        anomaly_type=AnomalyType.MULTIVARIATE_ANOMALY,
        evidence={"sklearn_predict": -1, "mapped_score": 0.82},
        messages=[
            "Isolation Forest marked the multivariate observation as unusual "
            "(anomaly score 0.82; top features: temperature_delta)."
        ],
    )
    monkeypatch.setattr("app.services.detection.ensemble.detect_ml", lambda *args, **kwargs: strong)
    last = normal_history[-1]
    current = make_obs(
        last_ts + timedelta(minutes=10),
        t=(last.temperature_c or 25) + 0.08,
        p=last.pressure_hpa,
        h=last.humidity_pct,
    )
    result = detect_observation(current, normal_history)
    assert result.is_anomaly is True
    assert result.detector_evidence["ml_independent_alert"] is True
    assert "0.82" in result.explanation
