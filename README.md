# SkyGuard AI

AI/ML-Based Intelligent Anomaly Detection for Automatic Weather Stations (AWS)


---

## What it is

SkyGuard AI monitors **temperature (°C), atmospheric pressure (hPa), and relative humidity (%)** from Automatic Weather Station–style observations and flags probable data faults: spikes, frozen values, missing/communication errors, range problems, and multivariate/physical inconsistencies.

It is explainable software for a student SIH / final-year demo. It is **not** a weather forecast system and **not** an official IMD production deployment.

The sample files in `data/sample/` are **synthetic**. They are not real AWS or IMD observations.

---

## Key features

- Rule, statistical (robust z-score), physical (dew-point consistency), joint T/P/RH, and Isolation Forest detectors
- Configurable ensemble with probable anomaly type, severity, and Anomaly Confidence Score (0–100, not a calibrated probability)
- Evidence-based explanations (SHAP when available; otherwise deviation ranking)
- Suggested / estimated values without overwriting raw data
- Sensor-health indicator (analytical, not a hardware diagnosis)
- Simulated real-time CSV replay over WebSocket
- Dashboard: Home, Live, Alerts, Health, Scores, How it works (desktop + phone)
- Public demo: https://skyguardai-live.vercel.app (same-origin FastAPI; OpenWeather key is a host secret)
- Reproducible generation, training, evaluation, and tests

---

## Architecture

```text
CSV / REST  →  validate  →  rule + stats + physical + Isolation Forest
                         →  ensemble  →  SQLite + WebSocket  →  React UI
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

---

## Tech stack

Python · FastAPI · Pydantic · Pandas / NumPy / SciPy · scikit-learn · SHAP · SQLAlchemy / SQLite · React · TypeScript · Vite · Recharts · pytest

---

## Quick start (Windows)

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
python scripts/generate_synthetic_data.py
python scripts/inject_anomalies.py
python scripts/train_model.py
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Second terminal:

```bat
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

Full instructions: [docs/SETUP_AND_RUN.md](docs/SETUP_AND_RUN.md)

---

## Sample demo

Public site: https://skyguardai-live.vercel.app

1. Open **Live** → **Show sample fault** (demonstration 55.4°C row, not city weather).
2. Point at **Alert raised**, then evidence and suggested estimate.
3. Or **Play saved series** for the labelled synthetic file (banner: Simulated Real-Time Stream).
4. **Get city weather** shows a healthy public city feed — often no alert.

---

## Project structure

```text
backend/     FastAPI app and pytest
frontend/    React dashboard
scripts/     generate / inject / train / evaluate
data/sample/ synthetic CSVs
config/      skyguard.yaml (thresholds)
docs/        PRD, architecture, API, guides
artifacts/   local DB, models, metrics (gitignored)
```

---

## Team

| Member | Focus |
| --- | --- |
| Mohit | AI/ML, detection, APIs |
| Vandita | Dashboard and UX |
| Sakina | Data, evaluation, tests, docs |

---

## Documentation

Start with [PROJECT.md](PROJECT.md) for the station-monitor workflow, release model, measured results, and deployment limits.

### Final-year report and conference manuscript

| Document | Editable Word | PDF |
| --- | --- | --- |
| Major project report | [DOCX](Submission/SkyGuard%20AI%20Major%20Project%20Report.docx) | [PDF](Submission/SkyGuard%20AI%20Major%20Project%20Report.pdf) |
| IEEE-style conference manuscript | [DOCX](Submission/SkyGuard%20AI%20IEEE%20Conference%20Paper.docx) | [PDF](Submission/SkyGuard%20AI%20IEEE%20Conference%20Paper.pdf) |


Reproduce the paper?s detector comparison with python scripts/evaluate_detector_comparison.py from the project environment.

| Doc | Purpose |
| --- | --- |
| [docs/CONTEXT.md](docs/CONTEXT.md) | **Source of truth** |
| [docs/PRD.md](docs/PRD.md) | Requirements |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Design |
| [docs/DATA_AND_ML.md](docs/DATA_AND_ML.md) | Data and models |
| [docs/API.md](docs/API.md) | HTTP / WebSocket |
| [docs/SETUP_AND_RUN.md](docs/SETUP_AND_RUN.md) | Run book |
| [docs/PROJECT_GUIDEBOOK.md](docs/PROJECT_GUIDEBOOK.md) | Handoff |
| [docs/TEAM_GUIDE.md](docs/TEAM_GUIDE.md) | Team workflow |
| [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md) | Demo / viva |
| [docs/ASSUMPTIONS_AND_LIMITATIONS.md](docs/ASSUMPTIONS_AND_LIMITATIONS.md) | Limits |

---

## Evaluation

Run `python scripts/evaluate.py` and read `artifacts/evaluation/`.

A measured synthetic run on this development machine (2026-09-21T08:49:22Z, seed 42, Isolation Forest `20260921T084845Z`):

- Event-level recall **1.0** (50 / 50 injected events)
- Detectable-window precision **0.4674**, recall **1.0**, F1 **0.637**
- All-labelled-rows precision **0.4674**, recall **0.6667**, F1 **0.5495** (frozen prefix FN included)
- False-alarm rate **0.0519**
- Multivariate type F1 **0.4706** (recall 1.0 on 4 injected joint rows)
- Processing p50 / p95 **16.1 / 27.9 ms**

These are **not** official IMD scores. Full table and caveats: [docs/DATA_AND_ML.md](docs/DATA_AND_ML.md) §18.1.

---

## Limitations

Synthetic data · no hardware · three parameters only · confidence is not a probability · ESP32 not built · no IMD production claim.

See [docs/ASSUMPTIONS_AND_LIMITATIONS.md](docs/ASSUMPTIONS_AND_LIMITATIONS.md).
