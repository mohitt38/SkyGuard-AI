from types import SimpleNamespace

from app.services.evaluation import frozen_prefix_not_yet_detectable
from app.services.injection import inject_anomalies
from app.services.synthetic import generate_clean_frame


def test_frozen_prefix_before_min_steps() -> None:
    label = SimpleNamespace(injected_anomaly_type="FROZEN_VALUE", step_in_event=0)
    assert frozen_prefix_not_yet_detectable(label, 6) is True
    label.step_in_event = 4
    assert frozen_prefix_not_yet_detectable(label, 6) is True
    label.step_in_event = 5
    assert frozen_prefix_not_yet_detectable(label, 6) is False


def test_non_frozen_never_treated_as_prefix() -> None:
    label = SimpleNamespace(injected_anomaly_type="SPIKE", step_in_event=0)
    assert frozen_prefix_not_yet_detectable(label, 6) is False
    assert frozen_prefix_not_yet_detectable(None, 6) is False


def test_injection_labels_include_event_metadata() -> None:
    clean = generate_clean_frame(seed=42)
    _, labels = inject_anomalies(clean, seed=42)
    assert not labels.empty
    assert {"event_id", "step_in_event", "event_length"}.issubset(labels.columns)
    frozen = labels[labels["injected_anomaly_type"] == "FROZEN_VALUE"]
    assert not frozen.empty
    assert (frozen.groupby("event_id")["step_in_event"].min() == 0).all()
    lengths = frozen.groupby("event_id")["event_id"].count()
    assert (lengths >= 2).all()
    multi = labels[labels["injected_anomaly_type"] == "MULTIVARIATE_ANOMALY"]
    assert not multi.empty
    assert (multi["injected_variable"] == "temperature_c,pressure_hpa,humidity_pct").all()
