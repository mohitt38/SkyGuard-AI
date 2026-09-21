# SkyGuard AI — Assumptions and Limitations

**Source of truth:** `docs/CONTEXT.md`

This file is required so teammates, faculty, and SIH reviewers can see what the system is **not**.

Nothing here is an official IMD or SIH guarantee.

---

## 1. Assumptions

| ID | Assumption | Why we made it |
| --- | --- | --- |
| A-001 | A laptop with the verified Python 3.13.2 interpreter and Node 20+ is enough to run the demo | Official hardware was not provided |
| A-002 | A 10-minute sampling interval is acceptable for synthetic AWS-like series | Official cadence was not provided in the PS text we were given |
| A-003 | WebSocket replay of a CSV is a valid demonstration of “real-time capability” | Hardware is not mandatory; PS allows streaming/simulated data |
| A-004 | Isolation Forest on three variables plus derived features is a reasonable unsupervised MVP | PS asks for AI/ML anomaly detection, not a specific algorithm |
| A-005 | Linear interpolation / rolling median is enough for optional correction | PS marks correction as optional; we keep the method explainable |
| A-006 | Demo station IDs `AWS_001` / `AWS_002` will not be mistaken for official IDs if labelled synthetic | Needed for multi-station schema without real IDs |
| A-007 | Local unauthenticated access is acceptable for a student demo | No security requirement was supplied |

---

## 2. Limitations

### Data

- The committed dataset is **synthetic**. It is not real AWS telemetry and not IMD data.
- Synthetic anomalies are controlled injections. They do not cover every real sensor failure mode.
- Neighbouring-station spatial comparison is **not** implemented in the MVP. The official example mentions neighbours; that is an OPTIONAL / FUTURE EXTENSION.
- Seasonal learning is limited to Fourier time features and whatever Isolation Forest can see in a short series. A multi-year climatology is not included.

### Hardware and deployment

- No AWS instrument is connected.
- No ESP32 / Edge AI build exists in this MVP. The PS *suggests* Edge AI; it is not treated as a core dependency.
- The stack is a local monolith. It is not a production IMD service.
- Energy-efficiency (5% of official SIH criteria) is **not measured**. We do not invent a joule figure. Replay-on-laptop is the demo; edge power use is a future topic.

### Science and claims

- Detectors output a **probable anomaly category** and evidence. They do not diagnose hardware (power supply, wiring, radiation shield, etc.).
- Configurable T/P envelopes are sanity bounds, not official operating ranges.
- Dew-point check uses a published Magnus approximation. It is not a complete thermodynamic audit.
- We do not claim statements such as “45°C + 99% humidity is impossible.”
- Suggested values are **estimates**, never ground truth, and never silent replacements of raw data.

### Machine learning

- Isolation Forest is unsupervised and can flag rare but genuine weather extremes as unusual. Distinguishing “true weather” from “sensor fault” is not solved completely, especially without neighbour stations or forecasts (forecasts are out of scope).
- Anomaly Confidence Score is a scaled ensemble score, **not** a calibrated probability.
- If the model file is missing, ML contribution is zero; rules still run.
- SHAP may be skipped on some Python/SHAP version combinations; a fallback is used.
- Metrics in the Evaluation page are shown only after a real evaluation run. Any number not in `artifacts/evaluation/` does not exist for this project.

### Product

- Three meteorological parameters only.
- No rainfall, wind, radar, satellite, flood model, or NWP.
- No mobile app, chatbot, or LLM.
- No user accounts.
- Scalability is architectural (station_id, modular pipeline), not a load-tested cluster.

### Process

- Official IMD APIs, station lists, and dataset licenses were **not provided** in the supplied problem statement. They are not invented here.

---

## 3. Language we will not use

| Do not say | Say instead |
| --- | --- |
| “98% accurate / production ready for IMD” | Report the measured evaluation JSON, or “not yet evaluated” |
| “Hardware power failure confirmed” | “Probable anomaly category: SPIKE” plus evidence |
| “This is real IMD AWS data” | “Synthetic demonstration series” |
| “Confidence 93% probability” | “Anomaly Confidence Score 93/100” |
| “Corrected true temperature” | “Suggested / estimated value” |
| “ESP32 deployment is working” | “ESP32 is a documented future extension” |

---

## 4. Implications for SIH scoring honesty

| Official criterion | How this project addresses it without over-claim |
| --- | --- |
| Innovation & Novelty | Layered explainable ensemble on a focused 3-variable problem |
| Detection Accuracy | Measured on labelled synthetic injections; numbers only after evaluate.py |
| Real-Time Capability | Simulated stream with measured processing_ms |
| Explainability | Template evidence + SHAP/fallback |
| Scalability | Multi-station schema, single process |
| Practical Deployability | Local install, no cloud |
| Visualization/UI | Dashboard pages in the PRD |
| Energy Efficiency | Not measured; ESP32 not built — state this openly |

---

## 5. When a limitation becomes a task

If a verified dataset, neighbour-station feed, or ESP32 prototype is added later:

1. Update `docs/CONTEXT.md` first.
2. Follow the Real Dataset Integration Checklist in `docs/DATA_AND_ML.md`.
3. Re-run evaluation.
4. Do not rewrite old metric files; add a new timestamped artifact.
