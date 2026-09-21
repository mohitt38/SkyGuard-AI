# SkyGuard AI — Architecture

**Source of truth:** `docs/CONTEXT.md`  
**Requirement IDs:** `docs/PRD.md`  
**Classification of stack choices:** PROJECT DESIGN DECISION unless marked official.

This document describes the system that is implemented. It is not an IMD reference architecture.

---

## 1. High-level architecture

SkyGuard AI is a **single-machine layered monolith**:

- Python FastAPI backend (validation, detection, persistence, replay, evaluation read-out)
- SQLite database (demo store; types kept compatible with PostgreSQL)
- React + TypeScript dashboard
- WebSocket for simulated real-time updates

No microservices, message brokers, or cloud resources are required.

```mermaid
flowchart LR
  subgraph sources [Sources]
    CSV[Synthetic CSV]
    API[REST ingest]
  end
  subgraph backend [Backend]
    VAL[Pydantic validation]
    DET[Detection ensemble]
    DB[(SQLite)]
    WS[WebSocket hub]
  end
  UI[React dashboard]
  CSV --> VAL
  API --> VAL
  VAL --> DET
  DET --> DB
  DET --> WS
  DB --> UI
  WS --> UI
```

---

## 2. Data flow

```mermaid
sequenceDiagram
  participant R as Replay or API
  participant V as Validator
  participant S as Store
  participant E as Ensemble
  participant Q as Query API
  participant U as UI
  R->>V: observation T/P/RH
  V->>S: persist raw row
  V->>E: detect
  E->>S: anomaly_event optional
  E->>S: health snapshot
  E-->>R: processing_ms
  S-->>Q: reads
  E-->>U: WebSocket event
  Q-->>U: REST
```

Causal rule: detectors that describe “recent behaviour” use only observations at or before the current timestamp for that `station_id`.

Correction interpolation may use a later point **only** when the series is already complete (historical batch / evaluation). The explanation must say “linear interpolation using previous and next observations”. Live replay without a future point uses rolling median of the past window only.

---

## 3. Backend layers

```text
backend/app/
  api/          HTTP + WebSocket routes
  schemas/      Pydantic request/response models
  services/     business logic (ingest, detect, correct, health, replay, eval)
  ml/           features, train, persist, infer
  db/           SQLAlchemy models + session
  core/         settings, logging, exceptions
  utils/        small helpers
```

Rules:

- Routes do not contain detection math.
- Thresholds are read from `Settings` / `config/skyguard.yaml`.
- One ensemble entry point: `services.detection.ensemble.detect_observation`.

---

## 4. Frontend layers

```text
frontend/src/
  pages/        Overview, Live, Anomalies, Health, Evaluation, About
  components/   AnomalyCard, charts, layout
  services/     REST + WebSocket clients
  hooks/        stream + query hooks
  types/        mirrors API schemas
  utils/        formatting
```

The UI never invents metrics. If evaluation or model artifacts are missing, pages show an explicit empty state.

---

## 5. ML pipeline

```mermaid
flowchart TD
  G[Generate clean synthetic series] --> F[Feature engineering]
  F --> SPLIT[Temporal split train / val / test]
  SPLIT --> FIT[Fit Isolation Forest on train]
  FIT --> META[Save model + metadata]
  META --> INF[Inference path]
  LAB[Inject labelled anomalies on hold-out] --> EVAL[Evaluation CLI]
  INF --> EVAL
```

Features are derived only from temperature, pressure, humidity, and timestamp (see `docs/DATA_AND_ML.md`).

---

## 6. Anomaly pipeline

```mermaid
flowchart TD
  O[Raw observation] --> R[Rule scores]
  O --> ST[Statistical scores]
  O --> P[Physical scores]
  O --> MV[Joint T/P/RH]
  O --> M[ML score]
  R --> C[Weighted combined score]
  ST --> C
  P --> C
  M --> C
  R --> D{specific layer or strong IF or combined?}
  ST --> D
  P --> D
  MV --> D
  C --> D
  M --> D
  D -->|yes| CAT[Category + severity + confidence]
  D -->|no| OK[Normal]
  CAT --> X[Explanation]
  CAT --> COR[Optional estimates]
```

Default weights (PROJECT DESIGN DECISION, **not claimed optimal**):

| Detector | Weight |
| --- | --- |
| Rule | 0.30 |
| Statistical | 0.25 |
| ML | 0.30 |
| Physical | 0.15 |

Joint T/P/RH multivariate consistency is an evidence/type layer. It can independently raise an alert when two or more approved variables deviate together. It is **not** a fifth ensemble weight.

Default decision threshold: combined score ≥ 0.50, **or** a rule / statistical / physical / joint-multivariate fire, **or** Isolation Forest `predict == -1` with mapped score ≥ `ml_independent_min_score` (default 0.70).

Type selection walks a taxonomy among fired layers (communication, frozen, physical, range, multivariate, spike). It does not look up injection labels.

---

## 7. Database design

Four tables. No user/auth entities.

### observations

| Column | Notes |
| --- | --- |
| id | PK |
| station_id | indexed |
| timestamp | unique per (station_id, timestamp) |
| temperature_c | nullable |
| pressure_hpa | nullable |
| humidity_pct | nullable |
| ingestion_status | `ok` / `invalid` / `duplicate` |
| created_at | server time |

### anomaly_events

| Column | Notes |
| --- | --- |
| id | PK |
| observation_id | FK |
| station_id | denormalised for query speed |
| anomaly_type | enum string |
| severity | enum string |
| confidence_score | 0–100 float |
| explanation | text |
| suggested_temperature / pressure / humidity | nullable |
| correction_method | nullable |
| detector_evidence | JSON |
| created_at | |

### sensor_health_snapshots

| Column | Notes |
| --- | --- |
| id | PK |
| station_id | |
| window_start / window_end | |
| health_score | 0–100 |
| anomaly_rate | |
| missing_rate | |
| frozen_event_count | |
| spike_count | |
| observation_count | |
| trend | `improving` / `stable` / `worsening` |
| created_at | |

### model_metadata

| Column | Notes |
| --- | --- |
| id | PK |
| model_name | |
| version | |
| trained_at | |
| dataset_id | |
| feature_list | JSON |
| configuration | JSON |
| metrics | JSON (only measured) |
| artifact_path | |

---

## 8. Streaming flow

1. `POST /api/v1/replay/start` with optional CSV path, station filter, interval_ms.
2. Backend task reads rows in timestamp order.
3. Each row is validated, stored, detected, and broadcast on `WS /api/v1/stream`.
4. `POST /api/v1/replay/stop` cancels the task.
5. UI banner: **Simulated Real-Time Stream**.

Processing time is measured with `perf_counter` around the detect+persist path.

---

## 9. Explainability flow

1. Rule / statistical / physical / joint-multivariate layers emit structured evidence (delta, window length, z-score, dew-point gap, deviant variable list).
2. Text templates fill those numbers — no free-form generation.
3. If Isolation Forest flags the row and SHAP runs successfully, feature contributions are attached.
4. If SHAP fails or is unavailable, contributions are relative absolute deviations of scaled features from the training median.
5. Ensemble picks the category with the strongest supporting evidence object.

---

## 10. Correction flow

1. Never write estimates into observation columns.
2. If previous and next valid values exist → linear interpolation.
3. Else → causal rolling median of the configured window.
4. Store method name + estimates on the anomaly event.

---

## 11. Sensor-health flow

After each observation (or on a short debounce), recompute for that station over the configured lookback window:

- completeness = non-missing / expected slots
- anomaly_rate = anomalies / observations
- frozen and spike counts
- health_score = documented weighted combination (PROJECT DESIGN DECISION)
- trend = compare current anomaly_rate to the previous half-window

Copy: “Possible sensor degradation — inspection recommended.” when score is below the warning threshold.

---

## 12. Evaluation flow

```text
labelled CSV
  -> load
  -> run detectors (or use stored predictions)
  -> compare is_anomaly / type vs labels
  -> write artifacts/evaluation/<timestamp>.json
  -> copy latest.json for the API
```

Row-level headline metrics use the **detectable window**: frozen prefix rows that cannot yet meet `frozen_min_steps` are excluded from false negatives. Injection labels are not rewritten. Event-level recall groups rows by injector `event_id` and counts an event as detected if any row is flagged.

The Evaluation page reads `GET /api/v1/evaluation/summary`. If no file exists, it says evaluation has not been run.

---

## 13. Process topology (local demo)

```text
Terminal A: uvicorn app.main:app --reload --app-dir backend --port 8000
Terminal B: npm run dev   (frontend, port 5173)
Browser    : http://localhost:5173
SQLite     : artifacts/skyguard.sqlite
```

---

## 14. Scalability (conceptual, not a distributed build)

MVP scalability means:

- every row has `station_id`
- per-station buffers for rolling statistics
- batch and stream share one detect function
- SQL schema can move to PostgreSQL later

It does **not** mean Kubernetes, queues, or multi-region deploy.

---

## 15. Security (local MVP)

- No authentication (PROJECT DESIGN DECISION).
- CORS allow-list for localhost frontend.
- CSV upload validated by schema; no shell execution of files.
- Secrets only via environment; none required for default demo.
