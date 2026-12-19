# SkyGuard AI — Setup and Run

This guide is for someone who has never seen the repository. Primary environment: **Windows**. Linux/macOS commands are noted where they differ.

**Source of truth:** `docs/CONTEXT.md`

---

## 1. Prerequisites

| Tool | Version used in this project’s development machine | Notes |
| --- | --- | --- |
| Python | 3.13.2 (quality-gate verified) | 64-bit. `pyproject.toml` declares `>=3.11`; 3.11 was not executed in this pass |
| Node.js | 20+ (development machine had 22.14.0) | includes npm |
| Git | any recent | only needed to clone |

You do **not** need AWS hardware, an ESP32, Docker, or cloud accounts.

---

## 2. Get the code

```bat
git clone https://github.com/mohitt38/SkyGuard-AI.git
cd SkyGuard-AI
```

If you already have the folder open (for example `D:\Office\College`), skip clone.

---

## 3. Environment file

```bat
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Default values work for the sample replay. For optional city weather, paste
`OPENWEATHER_API_KEY` into `.env` (never commit that file).

---

## 4. Python virtual environment and backend install

From the repository root:

**Windows (PowerShell or cmd):**

```bat
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

This installs the `app` package from `backend/` plus test/lint tools.

---

## 5. Frontend install

```bat
cd frontend
npm install
cd ..
```

---

## 6. Database initialization

SQLite is created automatically on first backend start at:

`artifacts/skyguard.sqlite`

To reset the demo database, stop the backend and delete that file (and optionally `artifacts/skyguard.sqlite-wal` / `-shm` if present). It is recreated empty on the next start.

---

## 7. Sample data generation

A committed synthetic sample already exists:

- `data/sample/aws_sample.csv`
- `data/sample/aws_sample_labels.csv`

To regenerate (venv active, repo root):

```bat
python scripts/generate_synthetic_data.py
```

This **overwrites** the sample CSVs using `config/skyguard.yaml` (seed default 42). The files remain **synthetic**.

---

## 8. Anomaly injection

```bat
python scripts/inject_anomalies.py
```

Writes labelled files under `data/sample/` (see script output). Injection parameters live in `config/skyguard.yaml`.

---

## 9. Model training

```bat
python scripts/train_model.py
```

Writes:

- `artifacts/models/isolation_forest.joblib`
- `artifacts/models/metadata.json`

If training has not been run, the API still starts; Isolation Forest scores are skipped and other detectors run.

---

## 10. Backend startup

venv active, repository root:

```bat
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

Check:

- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/docs  (OpenAPI, local only)

---

## 11. Frontend startup

Second terminal:

```bat
cd frontend
npm run dev
```

Open http://localhost:5173

The frontend expects the API at `http://127.0.0.1:8000` (see `frontend/.env.example` / Vite env).

---

## 12. Live replay mode (Simulated Real-Time Stream)

1. Backend and frontend running.
2. Open **Live Monitor**.
3. Click **Start replay** (calls `POST /api/v1/replay/start`).
4. Charts update as rows are processed. The banner must read **Simulated Real-Time Stream**.
5. **Stop replay** calls `POST /api/v1/replay/stop`.

CLI equivalent (with backend already up):

```bat
curl -X POST http://127.0.0.1:8000/api/v1/replay/start
```

Windows without curl: use the dashboard button or:

```bat
python -c "import urllib.request; urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8000/api/v1/replay/start', method='POST'))"
```

---

## 12b. Optional live city weather (OpenWeatherMap)

Software only — no Arduino. This is city/grid weather, not a physical AWS.

1. Create a free key at https://openweathermap.org/api (Current Weather).
2. Put it in the repo-root `.env` as `OPENWEATHER_API_KEY=...` (file is gitignored).
3. Backend must already be running on port 8000.
4. From the repository root, venv active:

```bat
python scripts/poll_openweather.py --once
python scripts/poll_openweather.py
```

Default city is Delhi (`LIVE_DELHI`). Do **not** click Start replay while this is running.
A new key can take up to 2 hours to activate.

---

## 13. Evaluation command

venv active, repository root, after training (recommended):

```bat
python scripts/evaluate.py
```

Writes a **timestamped** JSON under `artifacts/evaluation/` plus `latest.json`.  
The Evaluation page reads `GET /api/v1/evaluation/summary`.

Do not type invented metrics into documentation. Copy numbers only from that JSON after a real run.

---

## 14. Test commands

**Backend (repo root, venv active):**

```bat
pytest backend/tests -q
```

**Frontend:**

```bat
cd frontend
npm test
```

**Lint (optional):**

```bat
ruff check backend
```

---

## 15. Typical first-time sequence (Windows)

```bat
cd /d D:\Office\College
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
python scripts/generate_synthetic_data.py
python scripts/inject_anomalies.py
python scripts/train_model.py
python scripts/evaluate.py
pytest backend/tests -q
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

Other terminal:

```bat
cd /d D:\Office\College\frontend
npm install
npm run dev
```

---

## 16. Troubleshooting

| Symptom | What to check |
| --- | --- |
| `uvicorn` not found | venv not active; re-run `pip install -e ".[dev]"` |
| `ModuleNotFoundError: app` | use `--app-dir backend` or `pip install -e .` from root |
| Frontend cannot reach API | backend on port 8000; CORS; Vite proxy / `VITE_API_BASE` |
| Isolation Forest missing | run `python scripts/train_model.py`; other detectors still work |
| SHAP import error | app falls back to deviation ranking; see logs |
| Empty Evaluation page | run `python scripts/evaluate.py` |
| Database locked | only one backend process; stop the other uvicorn |
| Port 8000 in use | change `--port` and `VITE_API_BASE` |
| Tests fail on first clone | generate data + train once if a test expects artifacts; committed sample should be enough for most tests |

---

## 17. What not to expect

- No login screen.
- No ESP32 pairing.
- No official IMD live feed.
- Replay is simulated, even when it looks “live”.

---

## 18. Public site (Vercel)

Live demo: https://skyguardai-live.vercel.app

The repo root is the Vercel project. `api/index.py` serves FastAPI. `vercel.json` rewrites `/health` and `/api/v1/*` to that function, then SPA routes to `index.html`. Desktop and phone layouts are both in the UI.

Set `OPENWEATHER_API_KEY` only in the Vercel project secrets (and in a local gitignored `.env`). Never commit it.

The presentation deployment includes the trained model and its matching evaluation in `data/release`. Check `/health` for model readiness and compare the version at `/api/v1/model/info` with `model_version` at `/api/v1/evaluation/summary`. Browser replay uses ordinary HTTP ingestion requests. This browser retains its received demo history in IndexedDB. SQLite under `/tmp` is temporary and local to each function instance. For a persistent presentation history, use the local application or configure a shared database. See [PROJECT.md](../PROJECT.md) for the full workflow.
