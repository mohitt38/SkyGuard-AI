# SkyGuard AI — API

Base URL (local): `http://127.0.0.1:8000`

All examples use **synthetic** station IDs and values.

OpenAPI UI: `http://127.0.0.1:8000/docs`

---

## Conventions

| Item | Rule |
| --- | --- |
| JSON | camelCase is **not** used; fields are snake_case |
| Time | ISO-8601 |
| Confidence | `confidence_score` is Anomaly Confidence Score 0–100, not a probability |
| Corrections | nullable; labelled estimated in `correction_method` |
| Errors | `{ "detail": "..." }` (FastAPI default) or `{ "error": true, "message": "..." }` |

---

## GET /health

Liveness.

**Response 200**

```json
{
  "status": "ok",
  "service": "skyguard-ai",
  "model_loaded": false
}
```

`model_loaded` is true only after a successful train artifact load.

---

## POST /api/v1/observations

Ingest one observation, run detection, persist.

**Request**

```json
{
  "station_id": "AWS_001",
  "timestamp": "2026-01-01T10:00:00",
  "temperature_c": 25.4,
  "pressure_hpa": 1012.3,
  "humidity_pct": 71.0
}
```

Nulls allowed on T/P/RH to simulate dropouts.

**Response 201**

```json
{
  "observation": {
    "id": 1,
    "station_id": "AWS_001",
    "timestamp": "2026-01-01T10:00:00",
    "temperature_c": 25.4,
    "pressure_hpa": 1012.3,
    "humidity_pct": 71.0,
    "ingestion_status": "ok"
  },
  "anomaly": null,
  "sensor_health": {
    "station_id": "AWS_001",
    "health_score": 100.0,
    "anomaly_rate": 0.0,
    "missing_rate": 0.0,
    "frozen_event_count": 0,
    "trend": "stable"
  },
  "processing_ms": 4.2
}
```

When anomalous, `anomaly` is an anomaly object (see GET anomaly).

**Errors**

| Status | When |
| --- | --- |
| 422 | schema / type validation |
| 409 | duplicate (station_id, timestamp) |

---

## POST /api/v1/observations/batch

**Request**

```json
{
  "observations": [
    {
      "station_id": "AWS_001",
      "timestamp": "2026-01-01T10:10:00",
      "temperature_c": 25.6,
      "pressure_hpa": 1012.1,
      "humidity_pct": 70.5
    }
  ]
}
```

**Response 200** — `{ "accepted": 1, "duplicates": 0, "invalid": 0, "anomalies": 0, "results": [ ... ] }`

---

## GET /api/v1/observations

Query params: `station_id`, `start`, `end`, `limit` (default 500, max 5000), `offset`.

**Response 200**

```json
{
  "items": [],
  "total": 0
}
```

---

## GET /api/v1/anomalies

Query params: `station_id`, `anomaly_type`, `severity`, `start`, `end`, `min_confidence`, `limit`, `offset`.

**Response 200** — `{ "items": [AnomalyEvent], "total": 0 }`

---

## GET /api/v1/anomalies/{id}

**Response 200** — one anomaly. **404** if missing.

Example (synthetic spike):

```json
{
  "id": 12,
  "observation_id": 80,
  "station_id": "AWS_001",
  "timestamp": "2026-01-02T14:00:00",
  "anomaly_type": "SPIKE",
  "severity": "HIGH",
  "confidence_score": 88.0,
  "explanation": "Temperature increased by 29.10°C compared with the previous observation interval.",
  "temperature_c": 55.0,
  "pressure_hpa": 1012.1,
  "humidity_pct": 70.0,
  "suggested_temperature": 25.6,
  "suggested_pressure": null,
  "suggested_humidity": null,
  "correction_method": "linear_interpolation",
  "detector_evidence": {
    "rule": {"fired": true, "score": 1.0, "type": "SPIKE"},
    "statistical": {"fired": true, "score": 0.9},
    "ml": {"fired": true, "score": 0.7},
    "physical": {"fired": false, "score": 0.0}
  },
  "created_at": "2026-01-02T14:00:01"
}
```

---

## GET /api/v1/sensors/{station_id}/health

Latest health snapshot. **404** if the station has no observations.

---

## GET /api/v1/sensors/{station_id}/timeline

Query: `start`, `end`, `limit`.

Returns observations joined with optional anomaly summaries for charting.

```json
{
  "station_id": "AWS_001",
  "points": [
    {
      "timestamp": "2026-01-01T10:00:00",
      "temperature_c": 25.4,
      "pressure_hpa": 1012.3,
      "humidity_pct": 71.0,
      "is_anomaly": false,
      "anomaly_type": null,
      "confidence_score": null
    }
  ]
}
```

---

## Station monitoring and browser replay

- `GET /api/v1/sensors` lists stored station and replay IDs in ingestion order, newest first.
- `GET /api/v1/observations` includes the stored `is_anomaly` flag on every returned reading.
- `POST /api/v1/replay/session?station_id=AWS_001` returns chronological sample observations under a new replay station ID. The web monitor submits those rows individually to the ordinary ingestion endpoint.
- The background replay endpoint below returns its generated `station_ids`. Older clients may still supply `reset_db`; each run is isolated and preserves all earlier records.

## POST /api/v1/replay/start

**Request** (all optional)

```json
{
  "csv_path": "data/sample/aws_sample.csv",
  "station_id": "AWS_001",
  "interval_ms": 200,
  "reset_db": false
}
```

**Response 200**

```json
{
  "status": "started",
  "mode": "Simulated Real-Time Stream",
  "rows_queued": 1008
}
```

**409** if a replay is already running.

---

## POST /api/v1/replay/stop

**Response 200** `{ "status": "stopped" }` or `{ "status": "idle" }`

---

## WS /api/v1/stream

JSON messages:

```json
{
  "type": "observation",
  "payload": {
    "observation": {},
    "anomaly": null,
    "sensor_health": {},
    "processing_ms": 3.1,
    "mode": "Simulated Real-Time Stream"
  }
}
```

Also `{ "type": "replay_status", "payload": { "status": "started|stopped|completed" } }`.

---

## GET /api/v1/evaluation/summary

**200** with the contents of `artifacts/evaluation/latest.json` if present.

**404**

```json
{
  "error": true,
  "message": "No evaluation has been run. From the repo root, with the venv active, run: python scripts/evaluate.py"
}
```

The payload only contains metrics that were actually written by the evaluator.

---

## GET /api/v1/model/info

**200** when a model artifact or DB row exists.

```json
{
  "loaded": true,
  "model_name": "isolation_forest",
  "version": "1",
  "trained_at": "2026-01-01T00:00:00",
  "dataset_id": "synthetic_clean_v1",
  "feature_list": ["temperature_c", "pressure_hpa"],
  "configuration": {},
  "metrics": {}
}
```

`metrics` is empty unless training/evaluation wrote measured values.

**200** with `"loaded": false` if no artifact (not a 500).

---

## Error catalogue

| Status | Meaning |
| --- | --- |
| 400 | Bad path / unreadable CSV |
| 404 | Missing resource or missing evaluation file |
| 409 | Duplicate observation or replay already running |
| 422 | Pydantic validation |
| 500 | Unexpected server error (logged) |

---

## Out of scope endpoints

No `/login`, no user CRUD, no official IMD proxy.
