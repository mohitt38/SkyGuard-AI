# SkyGuard AI — Project Guidebook

Human handoff document for teammates, faculty, SIH mentors, and viva examiners.

**If another file conflicts with `docs/CONTEXT.md`, believe CONTEXT.md.**

---

## What is this project?

SkyGuard AI is a software system that watches Automatic Weather Station (AWS) readings and flags **abnormal or likely-faulty data**. It is built for Smart India Hackathon 2026 Problem Statement **26073** and as a B.Tech final-year project.

Team: **Mohit, Vandita, Sakina**.  
Repository: https://github.com/mohitt38/SkyGuard-AI

---

## Why does it exist?

AWS networks feed monitoring used in weather and disaster-related services. If a station suddenly reports a nonsense spike, a stuck value, or a missing stream, operators can be misled. The official problem asks for AI/ML software that detects those **data** problems on temperature, pressure, and humidity — with explanations and optional estimated corrections.

This is **not** a forecast model and **not** a flood model.

---

## What is SIH?

Smart India Hackathon is a national student software/hardware competition. This entry is **Software**, theme **Disaster Management**, organization **Ministry of Earth Sciences (MoES)**, department **India Meteorological Department**. Official portal listed in CONTEXT.md: https://sih.gov.in/sih2026PS

We only treat as official what the supplied problem statement contains. We do not invent IMD APIs or accuracy targets.

---

## What problem are we solving?

**Input:** time-ordered observations of temperature (°C), pressure (hPa), relative humidity (%).  
**Output:** probable anomaly category, severity, anomaly confidence score, evidence-based explanation, sensor-health indicator, optional suggested values, dashboard, evaluation on labelled synthetic faults.

---

## What exactly does SkyGuard AI do?

1. Validates incoming rows.
2. Runs rule, robust-statistics, physical-consistency, joint T/P/RH, and Isolation Forest detectors. The weighted ensemble uses four scores; joint-multivariate contributes type evidence and can fire on its own.
3. Combines them with configurable weights.
4. Stores raw data unchanged.
5. Optionally suggests interpolated/median estimates.
6. Updates a health score (analytical, not a hardware verdict).
7. Streams results to a React dashboard in **Simulated Real-Time Stream** mode.

---

## What technologies are used?

Python, FastAPI, Pydantic, Pandas/NumPy/SciPy, scikit-learn Isolation Forest, SHAP (with fallback), SQLAlchemy + SQLite, React, TypeScript, Vite, Recharts, WebSocket, pytest, Vitest, Ruff.

No Docker/Kubernetes/cloud/auth in the MVP. ESP32 is a future extension.

---

## How does the AI work?

Mostly **unsupervised**. Isolation Forest is trained on **clean** synthetic history so it learns a typical joint pattern of T, P, RH and simple derived features (deltas, rolling medians, time-of-day encodings, dew-point gap).

Rules and statistics catch obvious faults even if the model file is missing. Details: `docs/DATA_AND_ML.md`.

---

## What are the anomaly types?

| Type | Meaning in this project |
| --- | --- |
| SPIKE | Abrupt jump vs recent interval / robust z |
| FROZEN_VALUE | Same reading repeated for N steps |
| COMMUNICATION_ERROR | Missing, null, or garbled fields |
| RANGE_VIOLATION | Outside documented configurable domain/envelope |
| PHYSICAL_INCONSISTENCY | e.g. dew point above air temperature (published formula) |
| MULTIVARIATE_ANOMALY | Two or more of T/P/RH deviate together from the recent causal baseline (or Isolation Forest is the only strong evidence) |

We say **probable category**, not “the sensor board is burned.”

---

## How does explainability work?

Each detector returns numbers (delta, window length, z-score, dew-point gap, SHAP or fallback weights). Templates insert those numbers. No LLM writes the reason.

---

## How does correction work?

If previous and next good values exist → linear interpolation. Else → past-window median. Shown as **Suggested / Estimated Value**. Raw 55.0°C stays 55.0°C in the database.

---

## How does sensor health work?

A 0–100 score from missing rate, anomaly rate, frozen events, and spikes over a lookback window, plus a trend vs the previous half-window. Low score means **inspection recommended**, not “hardware is destroyed.”

---

## How is real-time simulated?

A backend task reads the CSV in time order, waits `interval_ms`, runs the same pipeline as a live POST, and pushes WebSocket events. The UI banner says **Simulated Real-Time Stream**.

---

## How is the project evaluated?

`python scripts/evaluate.py` compares predictions to **injection labels** on synthetic data. Precision, recall, and F1 are the headline **row-level** metrics; also report event-level recall for multi-step freezes/dropouts. Numbers appear only after that command is run. A measured run is recorded in `docs/DATA_AND_ML.md` §18.1. Do not quote memory or guess.

---

## How do I run it?

See `docs/SETUP_AND_RUN.md`. Short version: create venv, `pip install -e ".[dev]"`, generate/train if needed, start uvicorn, start Vite, open localhost:5173.

---

## What does each folder do?

| Path | Role |
| --- | --- |
| `backend/app` | API, detectors, ML, DB |
| `backend/tests` | pytest |
| `frontend` | Dashboard |
| `scripts` | generate, inject, train, evaluate |
| `data/sample` | Synthetic CSVs |
| `config/skyguard.yaml` | Thresholds and weights |
| `docs` | This documentation set |
| `artifacts` | DB, models, evaluation JSON (gitignored) |

---

## Where is each team member working?

| Person | Focus |
| --- | --- |
| Mohit | `backend/app/services/detection`, `backend/app/ml`, APIs |
| Vandita | `frontend/` |
| Sakina | `scripts/`, `data/`, `backend/tests`, `docs/` |

Everyone must be able to run and explain the whole demo.

---

## What are the limitations?

Read `docs/ASSUMPTIONS_AND_LIMITATIONS.md`. Short list: synthetic data, no hardware, three variables, confidence ≠ probability, no IMD production claim, ESP32 not built.

---

## What can we show in the demo?

1. Normal T/P/RH traces.
2. Start simulated stream.
3. Injected spike → alert with type, severity, confidence, explanation, suggested value.
4. Frozen and missing examples in Anomaly Explorer.
5. Sensor health movement.
6. Evaluation JSON (if generated).
7. Architecture slide matching `docs/ARCHITECTURE.md`.

Script: `docs/PRESENTATION_GUIDE.md`.

---

## How can we extend the project?

Verified real dataset (checklist in DATA_AND_ML), neighbour-station check, calibration, extra models, PostgreSQL, ESP32 — only after CONTEXT.md is updated.
