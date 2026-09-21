# SkyGuard AI — Product Requirements Document

**Status:** Active MVP specification  
**Source of truth:** `docs/CONTEXT.md`  
**Problem Statement:** SIH 2026 PS 26073  
**Team:** Mohit, Vandita, Sakina

Requirement IDs in this document are the contract for implementation. Every MVP feature maps to at least one FR or NFR.

Label legend used in this PRD:

- **OFFICIAL SIH REQUIREMENT** — taken from the supplied problem statement
- **PROJECT DESIGN DECISION** — team choice
- **MVP FEATURE** — must ship
- **OPTIONAL FEATURE** — allowed, not required for done
- **FUTURE EXTENSION** — out of current build
- **ASSUMPTION**
- **LIMITATION**

---

## 1. Executive summary

SkyGuard AI is a local, explainable anomaly-detection system for Automatic Weather Station (AWS) observations. It monitors **temperature, atmospheric pressure, and relative humidity only**, flags probable data faults (spikes, frozen values, missing/communication errors, range and consistency problems), and shows evidence, an anomaly confidence score, optional estimated corrections, and a sensor-health indicator.

It is a **software** project for Smart India Hackathon 2026 and a B.Tech final-year demonstration. It is **not** a weather forecast system, not an IMD production deployment, and not a hardware product.

The first runnable dataset is **synthetic and labelled as such**. No official IMD observation file is bundled.

---

## 2. Problem

**Classification:** OFFICIAL SIH REQUIREMENT (problem framing).

Automatic Weather Stations produce continuous meteorological observations used for monitoring and disaster-related services. Faulty or inconsistent readings (spikes, stuck sensors, dropouts, physically inconsistent triples) can mislead operators.

The supplied problem statement asks for AI/ML software that:

- detects anomalies in real-time streams
- identifies spikes, frozen values, communication errors, and inconsistent multivariate observations
- learns normal temporal/seasonal patterns of the three parameters
- provides confidence scores and explainable reasoning
- indicates possible sensor degradation / maintenance need
- optionally suggests corrected values
- visualises results on a dashboard

The official example: a station suddenly reporting temperature around 55°C with extreme humidity and abnormal pressure while neighbours stay normal should be treated as a **probable sensor anomaly**. Those numbers are illustrative, not official thresholds.

---

## 3. Users

| User | Need |
| --- | --- |
| Demo operator / teammate | Run the system locally, replay a stream, show alerts |
| Faculty / viva examiner | Understand method, limits, and reproducibility |
| SIH mentor / jury | See a focused, explainable demo aligned to PS 26073 |
| Future station analyst (not in MVP deployment) | Would inspect anomaly evidence and health trends |

There are **no end-user accounts**. Local single-operator use is assumed (ASSUMPTION A-001 in CONTEXT.md).

---

## 4. Stakeholders

| Stakeholder | Role |
| --- | --- |
| Ministry of Earth Sciences / IMD | Official problem owner (organization/department on the PS) |
| SIH 2026 organisers | Evaluation using the published criteria |
| Team Mohit, Vandita, Sakina | Builders |
| Faculty guide | Academic review |

No official IMD integration credentials or APIs were supplied.

---

## 5. Objectives

| ID | Objective | Source |
| --- | --- | --- |
| OBJ-001 | Detect spike, frozen, missing/communication, range, and consistency anomalies on T/P/RH | OFFICIAL + MVP |
| OBJ-002 | Combine rule, statistical, physical, and ML evidence | PROJECT DESIGN DECISION |
| OBJ-003 | Show category, severity, confidence, explanation | OFFICIAL |
| OBJ-004 | Suggest estimated corrections without overwriting raw data | PS-optional; MVP FEATURE |
| OBJ-005 | Show analytical sensor health | OFFICIAL (degradation/maintenance signal) |
| OBJ-006 | Demonstrate real-time behaviour via labelled replay | OFFICIAL (real-time) + PROJECT DESIGN DECISION (replay) |
| OBJ-007 | Evaluate on labelled synthetic data and record **measured** metrics | OFFICIAL (simulated anomalies allowed) |
| OBJ-008 | Remain reproducible, documented, and locally runnable | PROJECT DESIGN DECISION / academic need |

---

## 6. Scope

In scope: CONTEXT.md Section 6 (A–Q).  
Out of scope: CONTEXT.md Section 7.

MVP vs optional:

| Item | Status |
| --- | --- |
| Three-parameter detection pipeline | MVP FEATURE |
| Isolation Forest | MVP FEATURE |
| SHAP or documented fallback | MVP FEATURE |
| Correction estimates | MVP FEATURE (PS lists optional) |
| Replay WebSocket | MVP FEATURE |
| Multi-station spatial compare | OPTIONAL / FUTURE EXTENSION |
| ESP32 | FUTURE EXTENSION |
| Extra ML models | OPTIONAL / FUTURE EXTENSION |
| Official/real dataset | OPTIONAL when provenance is verified |

---

## 7. Functional requirements

### Ingestion and validation

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-001 | Accept a single observation via `POST /api/v1/observations` with the core schema | Must |
| FR-002 | Accept a batch via `POST /api/v1/observations/batch` | Must |
| FR-003 | Load observations from CSV with the same schema | Must |
| FR-004 | Reject or flag malformed types, missing `station_id`, invalid timestamps | Must |
| FR-005 | Persist raw values even when anomalous; never overwrite raw fields with estimates | Must |
| FR-006 | Support multiple `station_id` values; no hard-coded single station in business logic | Must |
| FR-007 | Detect duplicate timestamps per station and out-of-order timestamps | Must |

### Synthetic data

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-008 | Generate reproducible clean synthetic T/P/RH series with a configurable seed | Must |
| FR-009 | Inject labelled SPIKE, FROZEN_VALUE, COMMUNICATION_ERROR, and multivariate/physical anomalies | Must |
| FR-010 | Support garbled/invalid rows for validation tests | Must |
| FR-011 | Label every generated file as synthetic in headers or companion metadata | Must |

### Detection

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-012 | Rule layer: missing/malformed, humidity domain, frozen window, configurable rate-of-change, configurable sanity envelopes | Must |
| FR-013 | Statistical layer: causal rolling median + MAD robust z-score | Must |
| FR-014 | Physical layer: RH domain; dew point must not exceed air temperature (documented formula) | Must |
| FR-015 | ML layer: Isolation Forest on features derived only from T, P, RH, and time | Must |
| FR-016 | Ensemble combines the four weighted layers (rule / statistical / physical / ML) with configurable weights and threshold. Joint T/P/RH consistency is an additional evidence/type layer, not a fifth weight. | Must |
| FR-017 | Classify the strongest evidence-supported category from: SPIKE, FROZEN_VALUE, COMMUNICATION_ERROR, RANGE_VIOLATION, PHYSICAL_INCONSISTENCY, MULTIVARIATE_ANOMALY | Must |
| FR-018 | Assign severity LOW / MEDIUM / HIGH / CRITICAL from documented rules | Must |
| FR-019 | Wording must say “probable anomaly category”, never confirmed hardware root cause | Must |

### Confidence and explainability

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-020 | Emit Anomaly Confidence Score on 0–100 scale | Must |
| FR-021 | UI/API must not call it a probability unless calibration is implemented and evaluated | Must |
| FR-022 | Every anomaly has a human-readable explanation referring to actual observation values | Must |
| FR-023 | Explanation lists which detectors fired and feature contribution for ML-driven cases | Must |
| FR-024 | Explanations are generated from detector evidence, not from an LLM | Must |

### Correction

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-025 | When possible, suggest estimated T/P/RH using linear interpolation or rolling median | Must |
| FR-026 | Label suggestions as Suggested / Estimated Value | Must |
| FR-027 | Explain which correction method was used | Must |

### Sensor health

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-028 | Track counts: observations, missing, spikes, frozen events, anomalies, completeness, anomaly rate, recent trend | Must |
| FR-029 | Publish a 0–100 health score that is an analytical indicator only | Must |
| FR-030 | Warning copy may say inspection is recommended; must not declare hardware damage | Must |

### Real-time / replay

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-031 | Start/stop CSV replay via API | Must |
| FR-032 | Stream processed observations and anomalies over WebSocket | Must |
| FR-033 | Dashboard labels replay as “Simulated Real-Time Stream” | Must |
| FR-034 | Record processing time per observation | Must |

### Dashboard

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-035 | Overview: status, station, latest observation, anomaly status, health | Must |
| FR-036 | Live Monitor: T/P/RH charts with anomaly markers | Must |
| FR-037 | Anomaly Explorer: filters for type, severity, station, time, confidence; show explanation | Must |
| FR-038 | Sensor Health page with score, rates, frozen events, trend | Must |
| FR-039 | Evaluation page shows **only measured** metrics, or an explicit “not yet run” state | Must |
| FR-040 | Methodology / About page: purpose, architecture, detectors, limitations | Must |
| FR-041 | Anomaly cards follow the alert format in CONTEXT / this PRD Section 12 | Must |

### Model and evaluation

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-042 | CLI training pipeline: generate/load clean data → features → temporal split → fit → persist model + metadata | Must |
| FR-043 | `GET /api/v1/model/info` returns model version, features, training identity, and **recorded** metrics only | Must |
| FR-044 | Evaluation CLI measures precision, recall, F1, accuracy, FAR, per-type scores, latency, correction MAE/RMSE | Must |
| FR-045 | Evaluation writes timestamped artifacts; does not silently destroy previous runs | Must |

### Query APIs

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-046 | `GET /health` liveness | Must |
| FR-047 | `GET /api/v1/observations` list/filter | Must |
| FR-048 | `GET /api/v1/anomalies` and `GET /api/v1/anomalies/{id}` | Must |
| FR-049 | `GET /api/v1/sensors/{station_id}/health` and `/timeline` | Must |
| FR-050 | `GET /api/v1/evaluation/summary` | Must |

---

## 8. Non-functional requirements

| ID | Requirement | Priority |
| --- | --- | --- |
| NFR-001 | Runnable locally on Windows with documented commands; Linux/macOS notes where straightforward | Must |
| NFR-002 | Deterministic generation/training when seed is fixed | Must |
| NFR-003 | Centralised thresholds in `config/skyguard.yaml` (no scattered magic numbers) | Must |
| NFR-004 | Structured application logs for ingest, detect, train, stream, DB, errors | Must |
| NFR-005 | Helpful errors for bad CSV, missing columns, invalid types, model missing, DB errors | Must |
| NFR-006 | CORS limited to local frontend origin(s) | Must |
| NFR-007 | No secrets in source; `.env.example` only | Must |
| NFR-008 | Automated backend tests via one documented command; frontend unit tests for core UI logic | Must |
| NFR-009 | Observation-level inference must be fast enough for demo replay (measure, do not invent) | Must |
| NFR-010 | Type hints on backend public functions; Pydantic request/response models | Must |
| NFR-011 | Architecture conceptually supports many stations; MVP is a single-process app | Must |
| NFR-012 | No crash without a logged/returned message on expected failure paths | Must |

---

## 9. Inputs

- JSON observation objects (API)
- CSV files with core columns
- `config/skyguard.yaml` and environment variables
- Optional trained model artifacts under `artifacts/models/`
- Optional evaluation artifacts under `artifacts/evaluation/`

Meteorological model inputs: **temperature_c, pressure_hpa, humidity_pct** and derived features only.

---

## 10. Outputs

- Persisted observations and anomaly events
- REST JSON and WebSocket events
- Dashboard views
- Model metadata
- Evaluation JSON (after a run)
- Logs

---

## 11. User journeys

### UJ-001 Faculty demo

1. Follow `docs/SETUP_AND_RUN.md`.
2. Start backend and frontend.
3. Open Overview — see latest synthetic station state.
4. Start Simulated Real-Time Stream.
5. Watch Live Monitor; a labelled injected spike produces an anomaly card with type, severity, confidence, explanation, suggested value.
6. Open Sensor Health and Evaluation (measured metrics if evaluation was run).

### UJ-002 Sakina evaluation

1. Generate clean data and inject anomalies with a seed.
2. Train Isolation Forest on the clean temporal train split.
3. Run evaluation on the labelled hold-out.
4. Commit or archive the timestamped metrics file (not invented numbers).

### UJ-003 Mohit model iteration

1. Change features or Isolation Forest config in one place.
2. Retrain via CLI.
3. Confirm `GET /api/v1/model/info` and tests.

### UJ-004 Vandita UI check

1. Use Anomaly Explorer filters.
2. Confirm raw values remain visible beside suggested values.

---

## 12. Dashboard / alert format

Each anomaly card shows:

- Anomaly (human label, e.g. Temperature Spike)
- Severity
- Confidence `NN/100`
- Observation (raw T, P, RH)
- Reason (actual deltas/windows)
- Evidence (which detectors fired)
- Suggested values (if any) + “Estimated correction”
- Status

Avoid decorative animation.

---

## 13. AI/ML requirements

- Unsupervised Isolation Forest trained primarily on clean/mostly-normal data.
- No temporal leakage: features at time *t* use only data at or before *t* (except interpolation correction, which may use a later point when the series is historical and must say so).
- SHAP preferred for contribution; fallback documented.
- Do not use an LLM to invent sensor values or reasons.

---

## 14. Evaluation requirements

Primary metrics on the imbalanced anomaly task: **precision, recall, F1**. Also accuracy, false-alarm rate, per-type precision/recall/F1, detection latency (timestamp difference between anomaly onset and first detection, plus processing_ms), correction MAE/RMSE on variables that were injected and then estimated.

Every experiment record: dataset version, seed, injection config, model version, timestamp, metrics.

---

## 15. Acceptance criteria

Mapped to the master prompt §50:

1. App runs from documented commands.
2. Sample data loads.
3. Synthetic anomalies generate.
4–7. Spike, frozen, missing, multivariate/statistical detection work.
8–9. Isolation Forest and ensemble work.
10–13. Type, severity, confidence, explanation shown.
14–15. Correction suggested; raw preserved.
16–18. Health, replay, dashboard markers work.
19–20. Evaluation produces actual metrics; tests pass.
21–24. Docs complete; no fake official data or hallucinated metrics.
25–26. No hardware dependency; no secrets committed.
27–28. Team and presentation guides usable.

---

## 16. Risks

| Risk | Mitigation |
| --- | --- |
| Synthetic data over-fits the rules that created it | Keep injection parameters configurable; report limits honestly |
| Isolation Forest unavailable at first run | API still serves rule/statistical/physical layers; model info says untrained |
| SHAP version issues on Python 3.13 | Fallback contribution method |
| Jury expects ESP32 | Presentation guide states it is suggested tech, not built |
| Over-claiming | CONTEXT.md “DO NOT ASSUME” + limitations doc |

---

## 17. Limitations

See `docs/ASSUMPTIONS_AND_LIMITATIONS.md`.

---

## 18. Future roadmap

See CONTEXT.md Section 18.

---

## 19. Requirement traceability (implementation map)

| Area | Requirements | Primary owners |
| --- | --- | --- |
| Data pipeline | FR-003, FR-008–FR-011 | Sakina |
| Detectors + ensemble + ML | FR-012–FR-024, FR-042–FR-043 | Mohit |
| Correction + health | FR-025–FR-030 | Mohit |
| API + replay | FR-001–FR-007, FR-031–FR-034, FR-046–FR-050 | Mohit |
| Dashboard | FR-035–FR-041 | Vandita |
| Evaluation + tests + docs | FR-044–FR-045, NFR-008 | Sakina |
