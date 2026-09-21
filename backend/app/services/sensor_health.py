"""Analytical sensor-health indicator. Not a hardware diagnosis."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import HealthConfig, get_skyguard_config
from app.db.models import AnomalyEvent, Observation, SensorHealthSnapshot
from app.schemas.enums import AnomalyType, Trend
from app.utils.time import as_utc


@dataclass
class HealthCompute:
    station_id: str
    window_start: datetime
    window_end: datetime
    health_score: float
    anomaly_rate: float
    missing_rate: float
    frozen_event_count: int
    spike_count: int
    observation_count: int
    trend: str
    warning: str | None


def compute_health(
    observations: list[Observation],
    anomalies: list[AnomalyEvent],
    window_end: datetime,
    cfg: HealthConfig | None = None,
) -> HealthCompute:
    cfg = cfg or get_skyguard_config().detection.health
    window_end = as_utc(window_end)
    window_start = window_end - timedelta(hours=cfg.lookback_hours)
    in_window = [
        obs for obs in observations if window_start <= as_utc(obs.timestamp) <= window_end
    ]
    n = len(in_window)
    if n == 0:
        return HealthCompute(
            station_id=observations[0].station_id if observations else "UNKNOWN",
            window_start=window_start,
            window_end=window_end,
            health_score=100.0,
            anomaly_rate=0.0,
            missing_rate=0.0,
            frozen_event_count=0,
            spike_count=0,
            observation_count=0,
            trend=Trend.STABLE,
            warning=None,
        )

    missing = 0
    for obs in in_window:
        if obs.temperature_c is None or obs.pressure_hpa is None or obs.humidity_pct is None:
            missing += 1
    missing_rate = missing / n

    obs_ids = {obs.id for obs in in_window}
    window_anoms = [a for a in anomalies if a.observation_id in obs_ids]
    anomaly_rate = len(window_anoms) / n
    frozen_event_count = sum(1 for a in window_anoms if a.anomaly_type == AnomalyType.FROZEN_VALUE)
    spike_count = sum(1 for a in window_anoms if a.anomaly_type == AnomalyType.SPIKE)

    health = (
        100.0
        - 40.0 * missing_rate
        - 35.0 * anomaly_rate
        - 15.0 * min(1.0, frozen_event_count / 3.0)
        - 10.0 * min(1.0, spike_count / 5.0)
    )
    health = max(0.0, min(100.0, health))

    mid = window_start + (window_end - window_start) / 2
    early_ids = {obs.id for obs in in_window if as_utc(obs.timestamp) < mid}
    late_ids = {obs.id for obs in in_window if as_utc(obs.timestamp) >= mid}
    early_rate = (sum(1 for a in window_anoms if a.observation_id in early_ids) / len(early_ids)) if early_ids else 0.0
    late_rate = (sum(1 for a in window_anoms if a.observation_id in late_ids) / len(late_ids)) if late_ids else 0.0
    if late_rate - early_rate >= cfg.trend_delta:
        trend = Trend.WORSENING
    elif early_rate - late_rate >= cfg.trend_delta:
        trend = Trend.IMPROVING
    else:
        trend = Trend.STABLE

    warning = None
    if health < cfg.warning_below:
        warning = "Possible sensor degradation — inspection recommended."

    return HealthCompute(
        station_id=in_window[0].station_id,
        window_start=window_start,
        window_end=window_end,
        health_score=round(health, 1),
        anomaly_rate=round(anomaly_rate, 4),
        missing_rate=round(missing_rate, 4),
        frozen_event_count=frozen_event_count,
        spike_count=spike_count,
        observation_count=n,
        trend=trend,
        warning=warning,
    )


def persist_health(db: Session, computed: HealthCompute) -> SensorHealthSnapshot:
    row = SensorHealthSnapshot(
        station_id=computed.station_id,
        window_start=computed.window_start,
        window_end=computed.window_end,
        health_score=computed.health_score,
        anomaly_rate=computed.anomaly_rate,
        missing_rate=computed.missing_rate,
        frozen_event_count=computed.frozen_event_count,
        spike_count=computed.spike_count,
        observation_count=computed.observation_count,
        trend=computed.trend,
    )
    db.add(row)
    db.flush()
    return row


def health_for_station(db: Session, station_id: str, window_end: datetime) -> HealthCompute:
    observations = list(
        db.scalars(select(Observation).where(Observation.station_id == station_id)).all()
    )
    anomalies = list(
        db.scalars(select(AnomalyEvent).where(AnomalyEvent.station_id == station_id)).all()
    )
    computed = compute_health(observations, anomalies, window_end)
    previous = list(
        db.scalars(
            select(SensorHealthSnapshot)
            .where(SensorHealthSnapshot.station_id == station_id)
            .order_by(SensorHealthSnapshot.id.desc())
            .limit(4)
        ).all()
    )
    if len(previous) >= 2:
        older = previous[-1].health_score
        if computed.health_score <= older - 5:
            computed.trend = Trend.WORSENING
            extra = "Health score declined across recent snapshots (analytical only, not a failure date)."
            computed.warning = f"{computed.warning} {extra}".strip() if computed.warning else extra
    return computed
