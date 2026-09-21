import numpy as np
from app.ml.features import FEATURE_NAMES, features_for_frame, features_from_history, vectorize
from app.ml.infer import _decision_to_score
from app.services.synthetic import generate_clean_frame
from sklearn.ensemble import IsolationForest


def test_feature_vector_length(normal_history, last_ts) -> None:
    feats = features_from_history(last_ts, 25.5, 1012.0, 70.0, normal_history, window=16)
    assert feats is not None
    vec = vectorize(feats)
    assert vec.shape == (len(FEATURE_NAMES),)
    assert np.isfinite(vec).all()


def test_features_skip_missing(normal_history, last_ts) -> None:
    assert features_from_history(last_ts, None, 1012.0, 70.0, normal_history) is None


def test_isolation_forest_fits_clean_synthetic() -> None:
    frame = generate_clean_frame(seed=42)
    X, kept = features_for_frame(frame, window=12)
    assert len(X) > 50
    n_train = int(0.7 * len(X))
    model = IsolationForest(n_estimators=20, random_state=42, n_jobs=1)
    model.fit(X[:n_train])
    scores = model.decision_function(X[n_train : n_train + 10])
    assert scores.shape[0] == 10


def test_decision_map_is_monotone() -> None:
    assert _decision_to_score(-1.0) > _decision_to_score(1.0)
    assert 0.0 < _decision_to_score(0.0) < 1.0
