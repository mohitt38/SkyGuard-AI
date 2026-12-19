# SkyGuard AI

SkyGuard helps an operator decide whether a temperature, pressure or relative humidity reading from an Automatic Weather Station needs investigation. It addresses Smart India Hackathon 2026 problem 26073 and serves as the team's final-year software project.

## Station monitoring

1. Choose **Monitor a station** on Home. Select a station or an earlier replay in the Live monitor. The station overview, recent readings and health score relate to that selection.
2. Read temperature (°C), atmospheric pressure (hPa) and relative humidity (%). Timestamps carry an explicit UTC offset when sent to the browser. The current alert belongs to the latest displayed observation. Older alerts remain in **Recent alerts**. Red dashed chart markers identify persisted flagged timestamps, including dropouts.
3. Open an alert to inspect its probable category, severity, confidence score, raw values, detector evidence and suggested estimates. The alert card leads with a finding from the detector that identified the probable category. Expand **Full detector explanation** to inspect the detailed findings. The card reports whether Isolation Forest evaluated that particular observation, skipped incomplete input or was unavailable. Estimates are stored separately from raw data.
4. Use **Show sample fault** for a demonstration of an isolated 55.4 °C reading. **Get city weather** uses a named city, or browser location when the city field is empty. This path uses OpenWeather with Open-Meteo context. City/grid observations and generated demonstration readings have distinct source labels.
5. Choose **Play saved series** to replay the sample station. Every run receives a unique station identity. **Stop** ends playback in this browser. Already ingested observations, alerts and health snapshots remain available from the database. The browser also saves its own returned results in IndexedDB so a reload can restore that visitor’s demo history.

## How a reading moves through the system

React and TypeScript render the dashboard. FastAPI validates the station ID, timestamp and measurements. The ingestion service reads earlier observations for that station, runs detection, and stores the observation, optional anomaly event and sensor-health snapshot through SQLAlchemy. Station and timestamp form a unique observation key.

Rules identify missing values, jumps, frozen channels and range violations. Rolling median and median absolute deviation establish a local baseline. Physical checks use humidity bounds and dew point. A joint check identifies multiple unusual channels. The Isolation Forest scores complete observations using 18 features derived from the three measurements and time. For live city observations, two further checks can use nearby grid temperatures and the recent baseline for that hour.

Four layers contribute to the weighted score. The defaults are 0.30 for rules, 0.25 for statistics, 0.15 for physical checks and 0.30 for Isolation Forest. Strong individual evidence can also trigger an alert. Confidence combines the weighted score with the strongest fired layer. It measures anomaly evidence on a 0–100 scale. Sensor health summarizes recent missing or anomalous readings and their trend. A declining score can prompt inspection.

## Replay and monitoring history

The web monitor obtains a session from POST /api/v1/replay/session, then submits each row through the same observation API as other inputs. It waits for each response before advancing. This lets the presentation website replay without a long-lived background process or WebSocket. Outside playback, the monitor refreshes its selected station approximately every four seconds. GET /api/v1/sensors enumerates saved runs. The separate background replay and WebSocket APIs remain available for local clients.

SQLite is the default local store. The Vercel configuration uses a temporary, instance-local SQLite file unless SKYGUARD_DATABASE_URL is configured with a persistent database. Different function instances or a cold start can therefore lose access to earlier demo history. The dashboard merges the current API results with its own stored readings by station and UTC timestamp. Clearing browser storage removes this device’s copy. A shared persistent database is needed for long-term monitoring across instances and devices.

## Presentation model and evidence

The presentation bundle in data/release contains the trained Isolation Forest, its metadata and the measured evaluation JSON. The hosted API reads the trio from SKYGUARD_RELEASE_DIR. GET /health reports whether the model loaded. GET /api/v1/model/info exposes its version. GET /api/v1/evaluation/summary reports the model version used for scoring. Match those versions when quoting results.

The bundled run used seed 42, two synthetic stations, 2,016 readings, 129 labelled anomalous readings and 50 injected fault events. The model version is 20261219T090452Z.

| Measure | Result |
| --- | --- |
| Events flagged at least once | 50 of 50 |
| All labelled readings | 86 detected, 43 missed |
| Unlabelled readings flagged | 98 |
| All-row precision / recall / F1 | 0.4674 / 0.6667 / 0.5495 |
| Detectable-window precision / recall / F1 | 0.4674 / 1.0000 / 0.6370 |

A frozen reading must repeat before the detector can establish a freeze. The detectable-window metric excludes undetected early freeze rows. The all-row metric includes them. The evaluator scores the full injected copy of the synthetic sample. Generalization to independent stations, seasons and genuine extreme weather requires separate validation.

## Reproduce and run

Use Python 3.12 with the dependencies from pyproject.toml and Node.js for the frontend. From a local virtual environment at the repository root:

```sh
python -m pip install -e ".[dev]"
python scripts/train_model.py
python scripts/evaluate.py
python -m pytest backend/tests -q
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

In a second terminal, run `npm ci` and `npm run dev` inside frontend, then open http://127.0.0.1:5173. Run `npm test` and `npm run build` there to check the UI. A local training run writes to artifacts/models and artifacts/evaluation. To update the presentation bundle, copy the resulting isolation_forest.joblib, metadata.json and evaluation/latest.json into data/release together. Verify that metadata.version matches latest.model_version and use the pinned scikit-learn version for training and inference.

## Team and further reading

Mohit owns detection, ML and backend services. Vandita owns the dashboard. Sakina owns data generation, evaluation, testing and documentation. The [requirements](docs/CONTEXT.md), [architecture](docs/ARCHITECTURE.md), [data and ML notes](docs/DATA_AND_ML.md), [API reference](docs/API.md) and [team handbook](docs/SkyGuard_AI_Team_Handbook.pdf) provide the detailed background.
