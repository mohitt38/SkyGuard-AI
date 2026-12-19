# SkyGuard AI — Project Context (Source of Truth)

All implementation and documentation decisions MUST remain consistent with this file.

If another document disagrees with this file, this file wins until it is explicitly updated.

---

## 1. Project identity

| Field | Value |
| --- | --- |
| Project name | SkyGuard AI |
| Problem Statement ID | 26073 |
| Official title | AI/ML-Based Intelligent Anomaly Detection for Automatic Weather Stations (AWS) |
| Organization | Ministry of Earth Sciences (MoES) |
| Department | India Meteorological Department |
| Category | Software |
| Theme | Disaster Management |
| Program | Smart India Hackathon 2026 |
| Official SIH portal | https://sih.gov.in/sih2026PS |
| GitHub repository | https://github.com/mohitt38/SkyGuard-AI |

**Project purpose (plain language):**

SkyGuard AI is software that watches Automatic Weather Station observations and flags abnormal, inconsistent, or likely-faulty readings. For the MVP it uses **only** three meteorological parameters:

1. Temperature (°C)
2. Atmospheric Pressure (hPa)
3. Relative Humidity (%)

The system is a “doctor for weather-station sensor data”: it does **not** forecast weather, rainfall, floods, or disasters. It detects **data anomalies** that could make AWS observations untrustworthy.

---

## 2. SIH information

**Classification of this section:** OFFICIAL SIH REQUIREMENT (as supplied in the project prompt).

The official problem description supplied for this project states these goals:

- Detect anomalies in real-time AWS data streams.
- Identify sensor faults, spikes, frozen values, and communication errors.
- Learn normal temporal and seasonal patterns of temperature, pressure, and humidity.
- Perform multivariate consistency analysis among atmospheric parameters.
- Provide confidence scores and explainable AI-based reasoning.
- Predict possible sensor degradation and maintenance requirements.
- Optionally suggest corrected/imputed values.
- Use historical AWS datasets, simulated anomalies, or streaming sensor data.

**Expected output (official):**

- Real-time anomaly alerts
- Severity and confidence scores
- Root-cause classification
- Visualization dashboard
- Sensor health status
- Corrected data estimation (optional)

**Suggested technology (official, not mandatory):**

- Explainable AI such as SHAP/LIME
- Edge AI on ESP32

**Official evaluation criteria (weights as supplied):**

| Criterion | Weight |
| --- | --- |
| Innovation & Novelty | 25% |
| Detection Accuracy | 20% |
| Real-Time Capability | 15% |
| Explainability | 10% |
| Scalability | 10% |
| Practical Deployability | 10% |
| Visualization/UI | 5% |
| Energy Efficiency | 5% |

**Official illustrative example (not a universal threshold):**

An AWS suddenly reporting temperature around 55°C, extremely high humidity, and abnormal pressure variation while neighboring stations remain normal should be analysed as a **probable sensor anomaly**.

Those example values are **not** treated as official physical limits.

Information that was **not** provided in the supplied SIH problem statement:

- Official IMD API endpoints
- Official BIS/IMD sensor specifications
- Official station IDs, networks, or dataset URLs
- Official accuracy targets or benchmark scores
- Mandatory hardware or ESP32 requirement
- Contact information
- Official dataset license

---

## 3. Team information

| Member | Primary responsibility (PROJECT DESIGN DECISION) |
| --- | --- |
| Mohit | AI/ML, anomaly detection, model training, backend logic, ensemble, explainability, correction, APIs |
| Vandita | Frontend, dashboard, charts, anomaly visualization, sensor-health UI, UX |
| Sakina | Data pipeline, synthetic anomaly generation, evaluation, testing, documentation, validation |

All three members must understand the whole system. Ownership is for workload, not secrecy.

---

## 4. Exact problem objective

Build an explainable AI/ML software system that:

1. Ingests AWS observations of temperature, pressure, and humidity.
2. Detects spikes, frozen/flatline values, missing/communication errors, range problems, and multivariate/physical inconsistencies.
3. Combines rule, statistical, physical, and ML detectors.
4. Returns a probable anomaly category, severity, anomaly confidence score, and human-readable evidence.
5. Preserves raw observations and may **suggest** estimated corrections.
6. Tracks an analytical sensor-health indicator.
7. Demonstrates real-time behaviour via a labelled simulated stream (hardware is not required).
8. Evaluates detectors on labelled synthetic anomalies with real measured metrics.

---

## 5. Official requirements vs project choices

### 5.1 Official requirements (from the supplied PS)

See Section 2. These are the only items treated as official.

### 5.2 Project design decisions (not official SIH mandates)

- Local FastAPI + React dashboard (no cloud, no Kubernetes).
- SQLite for the demo database; schema kept PostgreSQL-compatible.
- Isolation Forest as the MVP unsupervised ML detector.
- SHAP (with a documented non-SHAP fallback) for ML feature contribution.
- Synthetic sample data committed in-repo because no verified public AWS dataset is bundled at initial implementation.
- Corrected-value estimation implemented as a **supported MVP feature** even though the PS marks it optional.
- ESP32 / Edge AI documented as a **future extension**, not built in the MVP.
- Multi-station spatial comparison documented as optional/future; architecture still requires `station_id` on every observation.
- Seasonal modelling is limited to timestamp-derived features (hour, day-of-year) plus any pattern Isolation Forest can learn from the available series. A dedicated seasonal model is a future extension if a long verified historical dataset is added.

---

## 6. Scope

### CORE MVP — MUST IMPLEMENT

| ID | Capability |
| --- | --- |
| A | Data ingestion |
| B | Data validation |
| C | Synthetic anomaly generation |
| D | Rule-based anomaly detection |
| E | Statistical anomaly detection |
| F | ML-based anomaly detection |
| G | Combined / ensemble decision logic |
| H | Anomaly classification |
| I | Confidence score |
| J | Explainability |
| K | Corrected-value suggestion |
| L | Sensor health |
| M | Real-time / replayed streaming |
| N | Dashboard |
| O | Evaluation metrics |
| P | Documentation |
| Q | Automated tests |

### OPTIONAL / SECONDARY (not required for MVP completeness)

- Multi-station comparison using the same three parameters
- Dedicated seasonal modelling on a long verified historical dataset
- More advanced correction models
- Edge / ESP32 deployment
- Additional ML models for comparison

---

## 7. Non-scope

Do **not** implement unless explicitly requested later:

- Satellite, radar, rainfall, flood, weather forecasting, or NWP
- Wind, solar radiation, visibility, soil moisture, or any sensor beyond the three MVP variables
- Mobile app, chatbot, LLM, voice assistant
- Authentication / user accounts (not required for local demo)
- Microservices, Kubernetes, cloud infrastructure, Redis, Kafka, blockchain
- Computer vision
- Claiming production readiness for IMD
- Claiming hardware root-cause diagnosis

---

## 8. Core input schema

Every observation must support:

| Field | Type | Meaning |
| --- | --- | --- |
| `station_id` | string | Station identifier (synthetic IDs such as `AWS_001` are demo labels, **not** official IMD IDs) |
| `timestamp` | ISO-8601 datetime | Observation time (UTC stored, displayed locally if needed) |
| `temperature_c` | float or null | Air temperature in °C |
| `pressure_hpa` | float or null | Atmospheric pressure in hPa |
| `humidity_pct` | float or null | Relative humidity in % |

Example (synthetic):

```text
station_id     = AWS_001
timestamp      = 2026-01-01T10:00:00
temperature_c  = 25.4
pressure_hpa   = 1012.3
humidity_pct   = 71.0
```

Optional metadata (location, source label) may exist. **Anomaly models must not use any meteorological variable other than the three above** plus features derived from them and from timestamp.

---

## 9. Expected outputs

For each processed observation the system may emit:

- `is_anomaly` (boolean)
- `anomaly_type` (probable category — not a confirmed hardware fault)
- `severity` (`LOW` / `MEDIUM` / `HIGH` / `CRITICAL`)
- `confidence_score` (0–100 **Anomaly Confidence Score**, not a calibrated probability unless later evaluated as such)
- `explanation` (human-readable, evidence-based)
- `detector_evidence` (which layers fired and their scores)
- `suggested_temperature` / `suggested_pressure` / `suggested_humidity` (nullable; labelled estimated)
- `processing_ms`
- Updated sensor-health snapshot for that station

Dashboard views: Home, Live, Alerts, Health, Scores, How it works.

---

## 10. Architecture summary

Layered monolith (PROJECT DESIGN DECISION):

```text
CSV / API / replay stream
        |
   validation (Pydantic)
        |
   observation store (SQLite)
        |
   +-- rule detector
   +-- statistical detector
   +-- physical consistency
   +-- joint T/P/RH multivariate consistency
   +-- Isolation Forest (+ SHAP when available)
        |
   ensemble (configurable weights)
        |
   category + severity + confidence + explanation + optional correction
        |
   REST API + WebSocket  -->  React dashboard
```

Hardware is not required. Replay mode is labelled **Simulated Real-Time Stream**.

---

## 11. Chosen tech stack

**Classification:** PROJECT DESIGN DECISION.

| Layer | Choice |
| --- | --- |
| Language | Python (quality-gate verified on 3.13.2; `pyproject.toml` lower bound is 3.11, which was not re-tested in this pass) |
| API | FastAPI + Pydantic v2 |
| Data | Pandas, NumPy, SciPy |
| ML | scikit-learn Isolation Forest |
| Explainability | SHAP, with deviation-ranking fallback |
| ORM / DB | SQLAlchemy 2 + SQLite |
| Frontend | React + TypeScript + Vite + Recharts |
| Streaming | WebSocket |
| Tests | pytest, Vitest |
| Quality | Ruff |
| Packaging | `pyproject.toml` at repository root |

Not used in MVP: Docker, Kubernetes, Redis, Kafka, cloud SDKs, auth providers.

---

## 12. Algorithm choices

| Layer | Algorithm | Why (design decision) |
| --- | --- | --- |
| Rules | Missing/malformed, domain checks, frozen window, configurable rate-of-change | Catches obvious faults with inspectable evidence |
| Statistical | Rolling median + MAD robust z-score | Robust to outliers; simple; no leakage from future if window is causal |
| Physical | RH domain; dew-point ≤ temperature (Magnus / Alduchov–Eskridge coefficients) | Defensible published relationship, not an invented “impossible weather” rule |
| ML | Isolation Forest | Unsupervised, fast, suitable for low-dimension tabular anomalies |
| Ensemble | Weighted score fusion | Transparent; weights configurable; **not claimed optimal** |
| Correction | Linear interpolation, else causal rolling median | Simple, explainable; never overwrites raw values |
| Health | Completeness, anomaly rate, frozen events, recent trend | Analytical indicator only |

---

## 13. Data strategy

1. No verified public AWS/IMD dataset is bundled in this repository at initial implementation.
2. A **clearly labelled synthetic/sample** dataset lives in `data/sample/`.
3. Scripts generate clean series and inject labelled anomalies with a fixed random seed.
4. Synthetic rows must never be described as real IMD/AWS observations.
5. Large external datasets stay outside Git and are documented in `docs/DATA_AND_ML.md` if added later.
6. Station IDs `AWS_001` and `AWS_002` are **demo labels**.

---

## 14. Evaluation strategy

- Evaluate on **labelled synthetic** anomaly-injected series (the PS allows simulated anomalies).
- Temporal split: train on earlier clean data; validate/test on later windows. Do not shuffle time randomly.
- Report precision, recall, F1 (primary), accuracy, false-alarm rate, per-type scores, detection latency, correction MAE/RMSE — **only after a real run**.
- Persist timestamped metric files under `artifacts/evaluation/`. Never overwrite silently without a new timestamped file.
- Until evaluation is executed, documentation must say metrics are **not yet measured**.

---

## 15. Known limitations

See `docs/ASSUMPTIONS_AND_LIMITATIONS.md`. Highlights:

- Synthetic anomalies ≠ all real sensor failures.
- No hardware in MVP.
- Three parameters only.
- Confidence is not a calibrated probability.
- Corrections are estimates.
- No official IMD deployment claim.
- Spatial neighbour check is not in MVP.

---

## 16. Decisions log

| ID | Decision | Class |
| --- | --- | --- |
| D-001 | SQLite local DB; PostgreSQL-compatible types | PROJECT DESIGN DECISION |
| D-002 | Isolation Forest as sole MVP ML model | PROJECT DESIGN DECISION |
| D-003 | Implement correction in MVP | MVP FEATURE (PS-optional) |
| D-004 | ESP32 out of MVP | FUTURE EXTENSION |
| D-005 | Default seed `42` | PROJECT DESIGN DECISION |
| D-006 | Default observation interval 10 minutes in synthetic generator | PROJECT DESIGN DECISION |
| D-007 | Ensemble weights start at rule 0.30, statistical 0.25, ml 0.30, physical 0.15 | PROJECT DESIGN DECISION — not claimed optimal |
| D-008 | Anomaly if combined score ≥ 0.50 | PROJECT DESIGN DECISION |
| D-009 | Frozen window default 6 consecutive equal values | PROJECT DESIGN DECISION |
| D-010 | Humidity valid domain 0–100 inclusive | Defensible physical domain of RH% |
| D-011 | Temp/pressure range checks are **configurable sanity envelopes**, not official IMD limits | PROJECT DESIGN DECISION |
| D-012 | Replay labelled “Simulated Real-Time Stream” | PROJECT DESIGN DECISION |
| D-013 | No authentication in MVP | PROJECT DESIGN DECISION |
| D-014 | Demo stations `AWS_001`, `AWS_002` | PROJECT DESIGN DECISION — synthetic |
| D-015 | SHAP preferred; permutation/deviation fallback if SHAP unavailable | PROJECT DESIGN DECISION |
| D-016 | Central config in `config/skyguard.yaml` + env overrides | PROJECT DESIGN DECISION |
| D-017 | An observation is anomalous if the weighted combined score ≥ threshold, **or** the rule / statistical / physical / joint-multivariate layer fires, **or** Isolation Forest predicts an outlier with mapped score ≥ `ml_independent_min_score` (default 0.70). Confidence uses max(combined, strongest fired layer). A single layer weight cannot reach 0.50 alone; a weak Isolation Forest score cannot raise a user-facing alert by itself. | PROJECT DESIGN DECISION — not claimed optimal |

---

The December presentation release adds isolated replay sessions, a station selector, UTC timestamps on API responses and a version-matched model and evaluation bundle. The local WebSocket replay API remains available. The browser paces HTTP requests so hosted replay works across short-lived requests. See [PROJECT.md](../PROJECT.md).

## 17. Assumptions

| ID | Assumption | Class |
| --- | --- | --- |
| A-001 | Judges/faculty can run the demo on a laptop with the verified Python 3.13.2 interpreter and Node 20+ | ASSUMPTION |
| A-002 | 10-minute sampling is a reasonable AWS-like interval for a demo (not an official IMD interval) | ASSUMPTION |
| A-003 | A local WebSocket replay is sufficient to demonstrate “real-time capability” without hardware | ASSUMPTION |
| A-004 | Isolation Forest on engineered 3-variable features is sufficient for an unsupervised MVP | ASSUMPTION |
| A-005 | Linear interpolation / rolling median is sufficient for optional correction | ASSUMPTION |

---

## 18. Future extensions

- Verified public or official AWS dataset integration (checklist in `DATA_AND_ML.md`)
- Multi-station spatial consistency
- Dedicated seasonal / regime models
- Probability calibration for confidence
- Additional model comparison (LOF, One-Class SVM, autoencoder)
- ESP32 / edge prototype
- PostgreSQL deployment
- Field validation with station operators

---

## FACTS WE KNOW

- PS ID 26073, title, MoES / IMD, Software, Disaster Management, SIH 2026.
- Official goals, expected outputs, suggested tech, and evaluation weights listed in Section 2.
- Official example of a sudden ~55°C-class reading as a **probable** sensor anomaly.
- MVP variables are only temperature, pressure, humidity.
- Hardware / ESP32 is suggested, not supplied as a mandatory MVP dependency.
- Team: Mohit, Vandita, Sakina.
- Repository: https://github.com/mohitt38/SkyGuard-AI
- At initial implementation, the local workspace and the GitHub repository were empty.

---

## PROJECT DECISIONS

See Section 16. These are ours. They are **not** official SIH requirements.

---

## DO NOT ASSUME

- Do not invent official IMD APIs, station lists, sensor specs, or datasets.
- Do not invent accuracy / latency numbers.
- Do not call synthetic data “real AWS observations” or “IMD data”.
- Do not claim a hardware root cause (power failure, damaged sensor, etc.).
- Do not treat 55°C or any demo bound as a universal physical law.
- Do not add rainfall, wind, radar, forecasting, chatbots, auth, or cloud infra.
- Do not silently overwrite raw observations.
- Do not treat Anomaly Confidence Score as a calibrated probability.
- Do not claim ESP32 support unless implemented and tested.
- Do not fabricate citations. Only cite sources actually used (algorithm papers / dew-point formula).
