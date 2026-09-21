# SkyGuard AI — Data and Machine Learning

**Source of truth:** `docs/CONTEXT.md`  
**This file does not contain measured model scores until an evaluation artifact exists.**

---

## 1. Input schema

| Field | Required | Domain notes |
| --- | --- | --- |
| `station_id` | yes | Non-empty string. Demo IDs `AWS_001`, `AWS_002` are synthetic labels, not official IMD IDs. |
| `timestamp` | yes | Timezone-aware or naive ISO-8601; stored as UTC. |
| `temperature_c` | physically required; may be null to simulate dropout | Float °C |
| `pressure_hpa` | same | Float hPa |
| `humidity_pct` | same | Float percent |

No other meteorological sensor is an model input.

Optional columns in files (ignored by the model): `source`, `is_synthetic`, `injected_anomaly_type`, `injected_variable`.

---

## 2. Data validation

Performed before detection:

- Missing `station_id` → reject
- Unparseable timestamp → reject
- Non-numeric T/P/RH when present → `ingestion_status=invalid`, COMMUNICATION_ERROR evidence
- Duplicate `(station_id, timestamp)` → `duplicate`, not silently merged
- Out-of-order timestamp → accepted but flagged in evidence; rolling windows sort by time
- Humidity outside `[0, 100]` when present → PHYSICAL_INCONSISTENCY (RH% domain)
- Null T/P/RH → COMMUNICATION_ERROR candidate (missing)

---

## 3. Data sources

### 3.1 What is in this repository

| Item | Path | Nature |
| --- | --- | --- |
| Sample series | `data/sample/aws_sample.csv` | **Synthetic** demonstration data |
| Sample labels | `data/sample/aws_sample_labels.csv` | Synthetic injection labels |
| Generator | `scripts/generate_synthetic_data.py` | Reproducible clean series |
| Injector | `scripts/inject_anomalies.py` | Reproducible labelled faults |

These files are **not** real AWS observations and **not** IMD data.

### 3.2 What is not in this repository

- No verified public meteorological dataset is bundled at initial implementation.
- No official IMD dump is included. Official dataset URLs/licenses were **not provided** in the supplied SIH problem statement.

### 3.3 If a public dataset is added later

Use the checklist in Section 16. Do not drop large files into Git.

---

## 4. Synthetic data strategy

**Classification:** PROJECT DESIGN DECISION. Generation heuristics are **not** meteorological laws.

Default generator settings (`config/skyguard.yaml`):

| Parameter | Default | Meaning |
| --- | --- | --- |
| `seed` | 42 | Full reproducibility |
| `interval_minutes` | 10 | Demo sampling interval (ASSUMPTION, not official IMD cadence) |
| `days` | 7 | Length of the committed sample |
| `stations` | AWS_001, AWS_002 | Synthetic IDs |
| Temperature | diurnal sine + small Gaussian noise | Smooth “normal” pattern |
| Pressure | slow random walk around a configured baseline | Smooth “normal” pattern |
| Humidity | bounded walk with a mild inverse coupling to the temperature anomaly of the day | Generation convenience only |

The mild T–RH coupling exists so the clean joint distribution is not a rectangle. It is **not** a claim about real climatology.

Every generated CSV includes `is_synthetic=true` (or an equivalent metadata sidecar).

---

## 5. Anomaly injection

Configurable, seeded.

| Type | Mechanism | Label |
| --- | --- | --- |
| Spike | Add a large signed offset to one variable for 1–2 steps | `SPIKE` |
| Frozen | Repeat the last valid value for `frozen_duration` steps | `FROZEN_VALUE` |
| Missing | Set one or more of T/P/RH to empty / drop the row | `COMMUNICATION_ERROR` |
| Garbled / dropout | Set the selected variable to NaN for `dropout_duration_steps` (schema stays numeric; parser treats empty/NaN as missing) | `COMMUNICATION_ERROR` |
| Multivariate / physical | e.g. pair a large temperature jump with humidity forced to an inconsistent dew-point situation, or a joint outlier vs the clean distribution | `PHYSICAL_INCONSISTENCY` or `MULTIVARIATE_ANOMALY` |

Injection parameters (examples of **config knobs**, not physical constants):

- `spike_magnitude_temp_c`
- `frozen_duration_steps`
- `dropout_duration_steps`
- `anomaly_rate`
- `seed`

The injector writes a label file: `timestamp, station_id, injected_anomaly_type, injected_variable, event_id, step_in_event, event_length`, plus pre-injection originals.

`event_id` is `station:type:start_index`. `step_in_event` is 0 for the onset row. Frozen holds copy the start-row value; the first labelled frozen row therefore still equals the pre-hold observation. Evaluation does **not** rewrite those labels. It records them as not-yet-detectable until `frozen_min_steps` identical values exist.

---

## 6. Feature engineering

Built only from T, P, RH, and time. Causal unless noted.

| Feature | Definition |
| --- | --- |
| `temperature_c` | raw (imputed for ML only with causal median; raw table unchanged) |
| `pressure_hpa` | raw |
| `humidity_pct` | raw |
| `temperature_delta` | T(t) − T(t−1) |
| `pressure_delta` | P(t) − P(t−1) |
| `humidity_delta` | H(t) − H(t−1) |
| `temperature_roll_median` | median of last W values including t |
| `pressure_roll_median` | same |
| `humidity_roll_median` | same |
| `temperature_roll_mad` | MAD of last W |
| `pressure_roll_mad` | MAD of last W |
| `humidity_roll_mad` | MAD of last W |
| `hour_sin`, `hour_cos` | time-of-day encoding |
| `doy_sin`, `doy_cos` | day-of-year encoding (limited seasonal cue) |
| `dew_point_c` | Magnus / Alduchov–Eskridge (see §8) |
| `dew_point_gap_c` | `temperature_c - dew_point_c` |

Missing inputs: ML features are marked invalid; Isolation Forest is skipped and the ensemble relies on other layers.

---

## 7. Rule detector

Configurable. Documented defaults are **sanity / demo settings**, not official IMD limits.

| Check | Default idea | Evidence |
| --- | --- | --- |
| Missing / non-finite | any of T/P/RH null or NaN | COMMUNICATION_ERROR |
| Humidity domain | not in [0, 100] | PHYSICAL_INCONSISTENCY |
| Temperature envelope | configurable, default −20…55 °C | RANGE_VIOLATION — envelope only; 55 °C appears in the PS **example**, it is not adopted as a universal law |
| Pressure envelope | configurable, default 870…1080 hPa | RANGE_VIOLATION — wide demo envelope, not an official spec |
| Frozen | `frozen_min_steps` (default 6) identical values on one channel | FROZEN_VALUE |
| Spike / jump | `|delta|` ≥ configured per-variable threshold **or** robust z of delta ≥ configured z | SPIKE |
| Joint jump | `joint_min_variables` (default 2) of T/P/RH jump in the same interval | MULTIVARIATE_ANOMALY |

Rate-of-change defaults exist so the demo runs before a station baseline is learned. The statistical and joint-multivariate layers are preferred for station-specific joint deviations.

A dedicated `detect_multivariate` layer repeats the same T/P/RH delta and robust-z checks and fires only when at least `joint_min_variables` channels are jointly unusual. It does not read injection labels. Derived dew-point is used only by the physical layer (published Magnus / Alduchov–Eskridge formula), not as an extra AWS sensor.

---

## 8. Physical consistency

### 8.1 Relative humidity domain

Relative humidity as a percentage is defined on [0, 100]. Values outside that interval are invalid as RH%, independent of weather.

### 8.2 Dew point versus air temperature

**Rule:** estimated dew-point temperature must not exceed air temperature beyond a small numerical tolerance (default 0.3 °C).

**Important limitation:** in this MVP dew point is *derived* from the same temperature and humidity. With the Magnus formula, \(T_d > T\) occurs only when RH% is above 100. The check is still implemented as a published-formula sanity test (and would matter if an independently measured dew point were added later). It is not a second meteorological sensor.

**Formula used (August–Roche–Magnus form with Alduchov & Eskridge 1996 coefficients):**

Let \(T\) be air temperature in °C and \(RH\) relative humidity in percent, \(0 < RH \le 100\).

\[
\gamma = \ln(RH/100) + \frac{a T}{b + T}
\]

\[
T_d = \frac{b \gamma}{a - \gamma}
\]

with \(a = 17.625\), \(b = 243.04\).

**Source actually used:**

Alduchov, O. A., and R. E. Eskridge, 1996: Improved Magnus form approximation of saturation vapor pressure. *Journal of Applied Meteorology*, 35, 601–609.

This is an approximation. It is not applied when RH is missing, non-positive, or T is missing. We do **not** claim additional invented impossibilities (for example “45°C and 99% RH cannot occur”).

---

## 9. Statistical detector

For each variable \(x\):

1. Take the last \(W\) points at or before \(t\) (default \(W=36\), 6 hours at 10-minute interval).
2. \(m = \mathrm{median}(x)\)
3. \(\mathrm{MAD} = \mathrm{median}(|x - m|)\)
4. Robust z = \(0.6745 \cdot (x_t - m) / (\mathrm{MAD} + \varepsilon)\)

Flag if \(|z| \ge z_{\mathrm{thresh}}\) (default 4.0).

This is a standard robust z-score construction (MAD scaled to be comparable to a Gaussian sigma). \(\varepsilon\) avoids divide-by-zero on flat signals (flatness is the frozen detector’s job).

A single-variable robust-z hit is classified as SPIKE. Two or more variables above `robust_z_threshold` in the same observation are classified as MULTIVARIATE_ANOMALY.

---

## 10. Isolation Forest

**Algorithm source actually used:** Liu, F. T., Ting, K. M., and Zhou, Z.-H., 2008: Isolation Forest. *ICDM*. Implementation: scikit-learn `sklearn.ensemble.IsolationForest`.

Default hyperparameters (PROJECT DESIGN DECISION, not claimed optimal):

| Parameter | Default |
| --- | --- |
| `n_estimators` | 100 |
| `contamination` | `auto` |
| `random_state` | 42 |
| `n_jobs` | 1 (reproducible) |

Train primarily on **clean** temporally earlier data.

Decision function is mapped to a 0–1 anomaly score for the ensemble (higher = more anomalous). Mapping is a monotone logistic transform of `decision_function`, not a calibrated probability.

The ML layer **fires** only when `IsolationForest.predict` returns `-1` (sklearn’s outlier label) and the mapped score is at least the layer fire threshold. This avoids treating the uncalibrated 0.5 midpoint as an alert.

A fired Isolation Forest layer is **not** enough for a user-facing alert. Independent ML alerts require mapped score ≥ `ml_independent_min_score` (default **0.70**, configurable in `config/skyguard.yaml`). Training records clean-validation mapped-score p50/p99 so that floor can be compared with typical inlier scores. The floor is not auto-raised to chase metrics.

---

## 11. Ensemble logic

```text
combined = w_rule * s_rule + w_stat * s_stat + w_ml * s_ml + w_phys * s_phys
is_anomaly = combined >= threshold
          or rule/statistical/physical/joint-multivariate fired
          or (Isolation Forest predict == -1 and mapped_score >= ml_independent_min_score)
```

Defaults: weights 0.30 / 0.25 / 0.30 / 0.15, threshold 0.50, `ml_independent_min_score` 0.70.

**Decision D-017:** `is_anomaly` is true if `combined >= threshold`, or the rule / statistical / physical / joint-multivariate layer fires, or Isolation Forest predicts `-1` with mapped score ≥ `ml_independent_min_score`. Treating every sklearn outlier label as an alert produced a large false-alarm rate on the synthetic hold-out (measured; see below). Confidence is `100 * max(combined, strongest fired layer score)`.

If the ML model file is missing, `s_ml = 0` and evidence records `ml_status=unavailable`. The system still runs.

**Category choice:** among fired layers, walk this taxonomy (first match wins). This is structural precedence, not injection-label lookup:

1. COMMUNICATION_ERROR  
2. FROZEN_VALUE  
3. PHYSICAL_INCONSISTENCY  
4. RANGE_VIOLATION  
5. MULTIVARIATE_ANOMALY  
6. SPIKE  

Joint T/P/RH deviation is more specific than a univariate spike, so multivariate sits above spike. Missing/stuck/physical faults still outrank it. Isolation Forest’s type is consulted only when no rule / statistical / physical / joint layer fired.

**Severity** (PROJECT DESIGN DECISION):

| Combined score | Severity |
| --- | --- |
| ≥ 0.85 | CRITICAL |
| ≥ 0.70 | HIGH |
| ≥ 0.55 | MEDIUM |
| ≥ threshold | LOW |

---

## 12. Confidence score

```text
anomaly_confidence_score = round(100 * max(combined, strongest_fired_layer_score))
```

Label in UI/API: **Anomaly Confidence Score**.

It is **not** a calibrated probability. Probability calibration is a FUTURE EXTENSION.

---

## 13. Explainability

Templates fill measured numbers, for example:

- “Temperature increased by 28.7°C compared with the previous observation interval.”
- “Temperature remained unchanged for 15 consecutive observations.”
- “Three consecutive observations were missing temperature.”
- “Estimated dew point exceeds air temperature by 1.2°C (Magnus/Alduchov–Eskridge approximation).”
- “3 of 3 meteorological variables deviate together from the recent causal baseline (joint minimum 2).”

ML: SHAP TreeExplainer when it succeeds; otherwise rank features by absolute robust z versus the training median. Never invent contribution stories.

---

## 14. Correction

| Situation | Method |
| --- | --- |
| Previous and next finite values exist | Linear interpolation |
| Only past window | Causal rolling median |
| Insufficient history | No suggestion (`null`) |

Always labelled **Suggested / Estimated Value**. Raw columns stay untouched. Humidity estimates are clipped to [0, 100] so an interpolation cannot propose an impossible RH%. No suggestion is emitted when the past window is empty.

---

## 15. Sensor health

Lookback default: 24 hours.

Components (PROJECT DESIGN DECISION, not a medical/hardware diagnosis):

```text
health = 100
  - 40 * missing_rate
  - 35 * anomaly_rate
  - 15 * min(1, frozen_events / 3)
  - 10 * min(1, spike_count / 5)
health = clip(health, 0, 100)
```

Trend: `worsening` if recent-half anomaly_rate exceeds earlier-half by ≥ 0.05.

Warning threshold default: health < 75 → “Possible sensor degradation — inspection recommended.”

---

## 16. Model training

Command (from repository root, venv active):

```text
python scripts/train_model.py
```

which calls `python -m app.ml.train` with `PYTHONPATH=backend`.

Steps:

1. Load clean synthetic train split (or generate it).
2. Validate schema.
3. Engineer features.
4. Temporal split (default 70% train / 15% val / 15% test by time, per station then concatenated in time order — **no row shuffle**).
5. Fit Isolation Forest.
6. Optional threshold check on validation contamination proxy (not presented as official accuracy).
7. Save `artifacts/models/isolation_forest.joblib` + `metadata.json`.
8. Upsert `model_metadata` row.

---

## 17. Test split and leakage

- Split by timestamp, not by random rows.
- Rolling features for a time \(t\) use only \(t' \le t\).
- Injected anomalies for evaluation are applied to the hold-out copy, not mixed back into training.

---

## 18. Metrics

Computed **only** by the evaluation CLI. Definitions:

| Metric | Definition used |
| --- | --- |
| Accuracy | (TP+TN)/N |
| Precision | TP/(TP+FP) |
| Recall | TP/(TP+FN) |
| F1 | harmonic mean of precision and recall |
| False alarm rate | FP/(FP+TN) |
| Per-type P/R/F1 | one-vs-rest on labelled injected type vs predicted type among true anomaly rows, plus detection (binary) per type |
| Detection latency | mean/median steps from injection onset to first `is_anomaly=true` |
| Processing latency | p50/p95 of `processing_ms` **measured** during the run |
| Correction MAE/RMSE | on injected variables where a suggestion exists, vs pre-injection true synthetic value |

Primary reporting emphasis: Precision, Recall, F1, false-alarm rate, and event-level recall.

**Row vs event labels**

- A **row label** is one `(station_id, timestamp)` written by the injector.
- An **event** is every row sharing the same `event_id`.
- Event-level recall = fraction of events with at least one flagged row.
- Frozen events include a prefix: the first labelled row equals the pre-hold value, and later rows hold that value. The detector reports `FROZEN_VALUE` only after `frozen_min_steps` identical readings (streak at step `k` is `k+1`). Those prefix misses are a labelling-window effect.
- Headline row-level metrics use the **detectable window**: undetected frozen prefix rows are excluded from FN. Labels themselves are not rewritten. `row_level_all_labelled_rows` remains in the JSON as an audit of every injected row.

### 18.1 Measured results (this machine)

These numbers come from `python scripts/evaluate.py` on **labelled synthetic injections**. They are **not** official IMD operational accuracy.

| Field | Value |
| --- | --- |
| Run timestamp (UTC) | 2026-09-21T08:49:22Z |
| Artifact | `artifacts/evaluation/20260921T084922Z.json` |
| Dataset | `synthetic_injected:aws_sample.csv` (2016 rows, seed 42, 129 labelled rows, 50 events) |
| Model version | `20260921T084845Z` |
| Clean-validation mapped IF p50 / p99 | 0.4987 / 0.5294 |
| Independent IF floor | 0.70 (above clean p99; not auto-tuned to chase metrics) |
| **Headline (detectable window)** precision | 0.4674 |
| Headline recall | 1.0 |
| Headline F1 | 0.637 |
| Headline false alarm rate | 0.0519 |
| Headline confusion | TP 86, FP 98, FN 0, TN 1789 (n=1973 scored rows) |
| All-labelled-rows precision / recall / F1 | 0.4674 / 0.6667 / 0.5495 |
| All-labelled-rows confusion | TP 86, FP 98, FN 43, TN 1789 (n=2016) |
| Event-level recall | 1.0 (50 / 50 injected events) |
| Frozen label audit | 72 labelled frozen rows; 45 prefix not-yet-detectable; 43 prefix undetected |
| Detection latency (steps) | mean 0.86, median 0.0 |
| Processing time | p50 16.098 ms, p95 27.948 ms, mean 17.127 ms |
| Correction MAE / RMSE | 1.0701 / 2.6635 (n=103 suggested values vs pre-injection synthetic originals) |

Per-type on the **detectable window** (predicted type vs injected type):

| Type | Precision | Recall | F1 | Support |
| --- | --- | --- | --- | --- |
| COMMUNICATION_ERROR | 1.0 | 1.0 | 1.0 | 24 |
| FROZEN_VALUE | 1.0 | 1.0 | 1.0 | 27 |
| PHYSICAL_INCONSISTENCY | 0.8182 | 1.0 | 0.9 | 9 |
| MULTIVARIATE_ANOMALY | 0.3077 | 1.0 | 0.4706 | 4 |
| SPIKE | 0.1651 | 0.9 | 0.2791 | 20 |

How to read this:

- Headline row metrics exclude undetected frozen prefix rows from FN. The 43 all-labelled FN rows are those prefix misses (45 prefix rows, 43 undetected). Labels were not rewritten.
- Event-level recall is 1.0 because every injected event is flagged on at least one row (frozen events typically from step 5 onward).
- Multivariate type recall is 1.0 on the 4 injected joint T/P/RH rows. Type precision is 0.31 because other jointly unusual rows (including snap-back after an injection) can also be classified MULTIVARIATE_ANOMALY. The detector does not read injection labels.
- Spike type precision is low for the same reason: nearby unlabelled rows can look like jumps.
- False-alarm rate 0.0519 is higher than an earlier under-injected run because the injector now places the configured ~2.5% unique events (50) instead of collapsing multi-step freezes into the event budget.
- Do not quote these figures as “production accuracy.” Re-run `python scripts/evaluate.py` after any config or code change.

Earlier timestamped JSON files under `artifacts/evaluation/` were kept (not silently overwritten). The API Evaluation page reads `latest.json`.

---

## 19. Reproducibility

- Seed in config and CLI (`--seed`).
- `n_jobs=1` for Isolation Forest.
- Pinned/constrained dependencies in `pyproject.toml`.
- Timestamped evaluation JSON: `dataset_id`, seed, injection config, model version, ISO time, metrics.

---

## 20. Real Dataset Integration Checklist

Use this before swapping synthetic data for a public or official series.

1. Record source name and URL.
2. Record access date.
3. Confirm the file is a time series of station observations (not forecasts, radar, or satellite).
4. Confirm it contains (or can derive) temperature, pressure, humidity.
5. Record native time resolution.
6. Record license / terms of use. Do not commit data if the license forbids it.
7. **Do not claim the data is from IMD** unless the source file or landing page explicitly says so.
8. Store the dataset **outside Git** (path in `.env` as `SKYGUARD_DATA_PATH`).
9. Write a small adapter that maps columns to the core schema.
10. Keep `is_synthetic=false` only for that adapter output.
11. Re-run validation, training, and evaluation.
12. Update this file with the provenance table. Do not invent statistics.

Provenance table template:

| Field | Value |
| --- | --- |
| Source | *fill only when a real file is used* |
| URL | |
| Access date | |
| Variables used | |
| Time resolution | |
| License / usage note | |
| IMD? | Yes only if the source states it |

Current status: **no verified external dataset integrated.**
