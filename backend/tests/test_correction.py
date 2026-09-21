from datetime import UTC, datetime, timedelta

from app.services.correction import suggest_corrections
from app.services.detection.types import HistoryRow

from tests.helpers import make_obs


def test_linear_interpolation() -> None:
    ts = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    history = [HistoryRow(ts, 25.4, 1012.0, 70.0)]
    future = [HistoryRow(ts + timedelta(minutes=20), 25.8, 1012.0, 70.0)]
    current = make_obs(ts + timedelta(minutes=10), t=55.0)
    result = suggest_corrections(current, history, future, window=12)
    assert result.method == "linear_interpolation"
    assert result.temperature_c == 25.6


def test_rolling_median_fallback() -> None:
    ts = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    history = [
        HistoryRow(ts + timedelta(minutes=10 * i), 25.0 + 0.01 * i, 1012.0, 70.0) for i in range(10)
    ]
    current = make_obs(ts + timedelta(minutes=100), t=55.0)
    result = suggest_corrections(current, history, None, window=12)
    assert result.method == "rolling_median"
    assert result.temperature_c is not None
    assert abs(result.temperature_c - 25.0) < 1.0


def test_no_history_no_suggestion() -> None:
    ts = datetime(2026, 1, 1, tzinfo=UTC)
    result = suggest_corrections(make_obs(ts, t=55.0), [], None, window=12)
    assert result.method is None
    assert result.temperature_c is None


def test_humidity_estimate_clipped_to_domain() -> None:
    ts = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    history = [HistoryRow(ts, 25.4, 1012.0, 90.0)]
    future = [HistoryRow(ts + timedelta(minutes=20), 25.8, 1012.0, 130.0)]
    current = make_obs(ts + timedelta(minutes=10), h=140.0)
    result = suggest_corrections(current, history, future, window=12)
    assert result.humidity_pct is not None
    assert 0.0 <= result.humidity_pct <= 100.0
    assert result.humidity_pct == 100.0
