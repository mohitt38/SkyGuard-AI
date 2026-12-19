"""Evaluate detectors on labelled synthetic injections. Records measured metrics only."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from app.core.config import get_settings, get_skyguard_config, resolve_path
from app.core.logging import get_logger, setup_logging
from app.core.paths import ensure_dir
from app.ml.persist import load_model
from app.schemas.observation import ObservationCreate
from app.services.csv_io import load_observation_frame
from app.services.detection.ensemble import detect_observation
from app.services.detection.types import HistoryRow

log = get_logger(__name__)

FROZEN_TYPE = "FROZEN_VALUE"


def _prf(tp: int, fp: int, fn: int) -> dict[str, float | int]:
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "support": tp + fn,
    }


def frozen_prefix_not_yet_detectable(label: Any, frozen_min_steps: int) -> bool:
    """True for labelled frozen rows that occur before the detector can legally fire.

    Injection labels every row of an 8-step hold as FROZEN_VALUE, including the first
    row (which still equals the pre-hold value). The rule layer requires
    ``frozen_min_steps`` identical readings, so streak at step k is k+1 and the
    earliest detectable frozen row is step ``frozen_min_steps - 1``.

    Labels are not rewritten. This flag only changes how those rows enter FN counts.
    """
    if label is None:
        return False
    atype = getattr(label, "injected_anomaly_type", None)
    if atype != FROZEN_TYPE:
        return False
    step = getattr(label, "step_in_event", None)
    if step is None or (isinstance(step, float) and np.isnan(step)):
        return False
    try:
        step_i = int(step)
    except (TypeError, ValueError):
        return False
    return step_i < max(int(frozen_min_steps) - 1, 0)


def _event_key(station: str, label: Any) -> str:
    eid = getattr(label, "event_id", None)
    if eid is not None and not (isinstance(eid, float) and np.isnan(eid)):
        text = str(eid).strip()
        if text and text.lower() != "nan":
            return text
    return f"{station}:{getattr(label, 'injected_anomaly_type', '?')}:{getattr(label, 'timestamp', '?')}"


def _binary_from_pairs(pairs: list[tuple[int, int]]) -> tuple[dict[str, float | int], dict[str, int], float]:
    y_true_a = np.asarray([t for t, _ in pairs], dtype=int)
    y_pred_a = np.asarray([p for _, p in pairs], dtype=int)
    tp = int(((y_true_a == 1) & (y_pred_a == 1)).sum())
    fp = int(((y_true_a == 0) & (y_pred_a == 1)).sum())
    fn = int(((y_true_a == 1) & (y_pred_a == 0)).sum())
    tn = int(((y_true_a == 0) & (y_pred_a == 0)).sum())
    binary = _prf(tp, fp, fn)
    accuracy = (tp + tn) / max(len(pairs), 1)
    far = fp / (fp + tn) if (fp + tn) else 0.0
    confusion = {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "n": len(pairs)}
    binary["accuracy"] = round(float(accuracy), 4)
    return binary, confusion, float(far)


def run_evaluation(
    sample_csv: Path | None = None,
    labels_csv: Path | None = None,
) -> dict:
    setup_logging()
    cfg = get_skyguard_config()
    sample_csv = sample_csv or resolve_path(cfg.paths.sample_csv)
    labels_csv = labels_csv or resolve_path(cfg.paths.labels_csv)
    if not sample_csv.exists() or not labels_csv.exists():
        raise FileNotFoundError(
            "Sample or labels CSV missing. Run scripts/generate_synthetic_data.py "
            "and scripts/inject_anomalies.py first."
        )

    frame = load_observation_frame(sample_csv, coerce_numbers=True)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    labels = pd.read_csv(labels_csv)
    labels["timestamp"] = pd.to_datetime(labels["timestamp"], utc=True)
    label_map = {
        (str(row.station_id), pd.Timestamp(row.timestamp)): row
        for row in labels.itertuples(index=False)
    }

    type_true: list[str | None] = []
    type_pred: list[str | None] = []
    type_skip_fn: list[bool] = []
    latencies: list[float] = []
    abs_err: list[float] = []
    pending_onset: dict[str, dict[str, Any]] = {}
    raw_pairs: list[tuple[int, int]] = []
    detectable_pairs: list[tuple[int, int]] = []
    frozen_labelled = 0
    frozen_prefix = 0
    frozen_prefix_missed = 0

    histories: dict[str, list[HistoryRow]] = {}
    futures_by_station: dict[str, list[HistoryRow]] = {}

    # Pre-build future lists from the full frame for interpolation during evaluation.
    for station, group in frame.sort_values("timestamp").groupby("station_id"):
        rows = []
        for rec in group.itertuples(index=False):
            rows.append(
                HistoryRow(
                    timestamp=pd.Timestamp(rec.timestamp).to_pydatetime(),
                    temperature_c=None if pd.isna(rec.temperature_c) else float(rec.temperature_c),
                    pressure_hpa=None if pd.isna(rec.pressure_hpa) else float(rec.pressure_hpa),
                    humidity_pct=None if pd.isna(rec.humidity_pct) else float(rec.humidity_pct),
                )
            )
        futures_by_station[str(station)] = rows

    for rec in frame.sort_values(["station_id", "timestamp"]).itertuples(index=False):
        station = str(rec.station_id)
        ts = pd.Timestamp(rec.timestamp).to_pydatetime()
        obs = ObservationCreate(
            station_id=station,
            timestamp=ts,
            temperature_c=None if pd.isna(rec.temperature_c) else float(rec.temperature_c),
            pressure_hpa=None if pd.isna(rec.pressure_hpa) else float(rec.pressure_hpa),
            humidity_pct=None if pd.isna(rec.humidity_pct) else float(rec.humidity_pct),
        )
        hist = histories.setdefault(station, [])
        future = [row for row in futures_by_station[station] if row.timestamp > ts][:3]
        result = detect_observation(obs, hist, future)
        latencies.append(result.processing_ms)
        hist.append(
            HistoryRow(ts, obs.temperature_c, obs.pressure_hpa, obs.humidity_pct)
        )

        key = (station, pd.Timestamp(rec.timestamp))
        label = label_map.get(key)
        true_flag = 1 if label is not None else 0
        pred_flag = 1 if result.is_anomaly else 0
        not_yet = frozen_prefix_not_yet_detectable(label, cfg.detection.frozen_min_steps)
        raw_pairs.append((true_flag, pred_flag))
        if not (not_yet and pred_flag == 0):
            detectable_pairs.append((true_flag, pred_flag))
        type_true.append(getattr(label, "injected_anomaly_type", None) if label is not None else None)
        type_pred.append(result.anomaly_type)
        type_skip_fn.append(not_yet)

        if label is not None and getattr(label, "injected_anomaly_type", None) == FROZEN_TYPE:
            frozen_labelled += 1
            if not_yet:
                frozen_prefix += 1
                if pred_flag == 0:
                    frozen_prefix_missed += 1

        if label is not None:
            onset_key = _event_key(station, label)
            if onset_key not in pending_onset:
                pending_onset[onset_key] = {
                    "detected": pred_flag == 1,
                    "delay": 0,
                    "injected_anomaly_type": str(label.injected_anomaly_type),
                }
            elif not pending_onset[onset_key]["detected"]:
                pending_onset[onset_key]["delay"] += 1
                if pred_flag == 1:
                    pending_onset[onset_key]["detected"] = True
            if result.is_anomaly:
                for field, suggested, original in (
                    (
                        "temperature_c",
                        result.suggested_temperature,
                        getattr(label, "original_temperature_c", None),
                    ),
                    (
                        "pressure_hpa",
                        result.suggested_pressure,
                        getattr(label, "original_pressure_hpa", None),
                    ),
                    (
                        "humidity_pct",
                        result.suggested_humidity,
                        getattr(label, "original_humidity_pct", None),
                    ),
                ):
                    if suggested is None or original is None or (isinstance(original, float) and np.isnan(original)):
                        continue
                    if field in str(getattr(label, "injected_variable", "")):
                        abs_err.append(abs(float(suggested) - float(original)))

    raw_binary, raw_confusion, raw_far = _binary_from_pairs(raw_pairs)
    det_binary, det_confusion, det_far = _binary_from_pairs(detectable_pairs)

    per_type_raw: dict[str, dict[str, float | int]] = {}
    per_type_detectable: dict[str, dict[str, float | int]] = {}
    types = sorted({t for t in type_true if t})
    for atype in types:
        t_tp = sum(1 for t, p in zip(type_true, type_pred, strict=False) if t == atype and p == atype)
        t_fp = sum(1 for t, p in zip(type_true, type_pred, strict=False) if t != atype and p == atype)
        t_fn_raw = sum(1 for t, p in zip(type_true, type_pred, strict=False) if t == atype and p != atype)
        t_fn_det = sum(
            1
            for t, p, skip in zip(type_true, type_pred, type_skip_fn, strict=False)
            if t == atype and p != atype and not skip
        )
        per_type_raw[atype] = _prf(t_tp, t_fp, t_fn_raw)
        per_type_detectable[atype] = _prf(t_tp, t_fp, t_fn_det)

    event_total = len(pending_onset)
    event_hits = sum(1 for item in pending_onset.values() if item["detected"])
    event_recall = event_hits / event_total if event_total else 0.0
    delays = [item["delay"] for item in pending_onset.values() if item["detected"]]
    model = load_model()
    payload = {
        "dataset_id": f"synthetic_injected:{sample_csv.name}",
        "seed": cfg.seed,
        "model_version": None if model is None else model.metadata.get("version"),
        "generated_at": datetime.now(UTC).isoformat(),
        "injection_config": cfg.injection.model_dump(),
        "detection_config": {
            "frozen_min_steps": cfg.detection.frozen_min_steps,
            "joint_min_variables": cfg.detection.joint_min_variables,
            "ml_independent_min_score": cfg.detection.ml_independent_min_score,
            "layer_fire_threshold": cfg.detection.layer_fire_threshold,
            "ensemble": cfg.detection.ensemble.model_dump(),
        },
        "metrics": {
            "accuracy": det_binary["accuracy"],
            "precision": det_binary["precision"],
            "recall": det_binary["recall"],
            "f1": det_binary["f1"],
            "false_alarm_rate": round(float(det_far), 4),
            "confusion": det_confusion,
            "row_level_all_labelled_rows": {
                "accuracy": raw_binary["accuracy"],
                "precision": raw_binary["precision"],
                "recall": raw_binary["recall"],
                "f1": raw_binary["f1"],
                "false_alarm_rate": round(float(raw_far), 4),
                "confusion": raw_confusion,
                "note": (
                    "Counts every injected label row, including frozen prefix rows that "
                    "cannot yet meet frozen_min_steps. Use this to audit label coverage; "
                    "do not treat prefix misses as detector faults."
                ),
            },
            "row_level_detectable_window": {
                "accuracy": det_binary["accuracy"],
                "precision": det_binary["precision"],
                "recall": det_binary["recall"],
                "f1": det_binary["f1"],
                "false_alarm_rate": round(float(det_far), 4),
                "confusion": det_confusion,
                "note": (
                    "Frozen prefix rows that were not flagged are excluded from FN. "
                    "Injection labels are unchanged. A prefix row that is flagged still "
                    "counts as TP."
                ),
            },
            "per_anomaly_type": per_type_detectable,
            "per_anomaly_type_all_labelled_rows": per_type_raw,
            "event_level": {
                "events_total": event_total,
                "events_detected": event_hits,
                "recall": round(float(event_recall), 4),
                "grouping": "event_id from the injector (station:type:start_index)",
                "note": (
                    "An injected event counts as detected if any of its rows is flagged. "
                    "Frozen events are not expected on the first frozen_min_steps-1 rows "
                    "because those rows have not yet formed a long enough identical streak."
                ),
            },
            "frozen_label_audit": {
                "labelled_rows": frozen_labelled,
                "prefix_rows_not_yet_detectable": frozen_prefix,
                "prefix_rows_undetected": frozen_prefix_missed,
                "frozen_min_steps": cfg.detection.frozen_min_steps,
                "methodology": (
                    "The injector holds the start-row value for frozen_duration_steps and "
                    "labels every held row FROZEN_VALUE. The first labelled row equals the "
                    "pre-hold observation. The detector reports FROZEN_VALUE only after "
                    "frozen_min_steps identical values. Prefix misses are therefore a "
                    "labelling-window effect, not a silent rewrite of ground truth."
                ),
            },
            "detection_latency_steps": {
                "mean": None if not delays else round(float(np.mean(delays)), 3),
                "median": None if not delays else round(float(np.median(delays)), 3),
                "events_detected": len(delays),
                "events_total": len(pending_onset),
            },
            "processing_ms": {
                "p50": None if not latencies else round(float(np.percentile(latencies, 50)), 3),
                "p95": None if not latencies else round(float(np.percentile(latencies, 95)), 3),
                "mean": None if not latencies else round(float(np.mean(latencies)), 3),
            },
            "correction": {
                "mae": None if not abs_err else round(float(np.mean(abs_err)), 4),
                "rmse": None if not abs_err else round(float(np.sqrt(np.mean(np.square(abs_err)))), 4),
                "n": len(abs_err),
            },
        },
        "notes": [
            "Metrics were measured on labelled synthetic injections.",
            "This is not official IMD operational accuracy.",
            "Anomaly Confidence Score is not a calibrated probability.",
            "Headline row-level metrics use the detectable window (frozen prefix FN excluded).",
            "row_level_all_labelled_rows is the unadjusted audit of every injection label.",
        ],
    }

    out_dir = ensure_dir(resolve_path(cfg.paths.eval_dir))
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    stamped = out_dir / f"{stamp}.json"
    latest = out_dir / "latest.json"
    text = json.dumps(payload, indent=2)
    stamped.write_text(text, encoding="utf-8")
    latest.write_text(text, encoding="utf-8")
    log.info("Wrote evaluation to %s", stamped)
    return payload


def load_latest_evaluation() -> dict | None:
    release = get_settings().release_dir
    directory = resolve_path(release or get_skyguard_config().paths.eval_dir)
    path = directory / "latest.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
