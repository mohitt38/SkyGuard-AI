# SkyGuard AI — Presentation and Viva Guide

**Source of truth:** `docs/CONTEXT.md`  
Do not quote model accuracy unless you are reading a file produced by `python scripts/evaluate.py`.

---

## A. One-line pitch

SkyGuard AI is explainable software that flags faulty or inconsistent Automatic Weather Station readings of temperature, pressure, and humidity — not a weather forecast.

---

## B. 30-second explanation

Automatic Weather Stations can spike, freeze, drop packets, or report internally inconsistent values. For SIH 2026 problem 26073 we built SkyGuard AI: a local system that checks each observation with rules, robust statistics, a published dew-point consistency check, and Isolation Forest. It shows a probable anomaly type, severity, a 0–100 confidence score, the evidence, optional estimated values, and a sensor-health trend. We demo it on reproducible synthetic streams labelled as synthetic — we are not claiming an official IMD live feed.

---

## C. 1-minute explanation

Add: the official problem allows historical, simulated, or streaming data and lists expected outputs — alerts, severity, confidence, classification, dashboard, health, optional correction. Hardware/ESP32 is suggested technology, not our MVP dependency. We combine rule, statistical, physical, joint-multivariate, and Isolation Forest detectors so a missing model file does not kill the demo. Raw data is never overwritten. Confidence is an ensemble score, not a calibrated probability. Evaluation is run on labelled injected anomalies; we report precision, recall, and F1 from that run only.

---

## D. 3-minute demo script

Public URL: https://skyguard-ai-orcin-five.vercel.app (or localhost:5173 / 5174). No SIH text on screen.

1. Overview: three variables, API online, T/P/RH instruments. Isolation Forest footnote if not trained.
2. Live Monitor → **Fetch live weather** (optional): healthy city feed, often no alert.
3. Live Monitor → **Show sample fault**. Point at **Alert raised** (type, severity, score) above the charts. Say: demonstration row, not city weather.
4. Walk the card: reason, detectors, suggested estimate. Raw 55.4°C is not overwritten.
5. Anomaly Explorer: Apply, click the row.
6. One sentence on Isolation Forest + ensemble (rules still run if the model is missing).
7. Close: synthetic / public city API, not official IMD AWS, no ESP32.

**Start replay** if you need frozen / missing / spike variety from the labelled file.

---

## E. 5-minute demo script

Use D, then:

8. Sensor Health: score, missing rate, trend wording.
9. Evaluation: open measured JSON / page — or say “evaluation not run on this machine yet” if empty.
10. Architecture diagram (rule / stats / physical / joint-multivariate / Isolation Forest).
11. Why ESP32 is future work.
12. Q&A.

---

## F. Recommended demo sequence

1. Show healthy city weather (optional) or empty session  
2. Click **Show sample fault** (or Start replay)  
3. Show **Alert raised**  
4. Show T/P/RH 55.4 / 978 / 97  
5. Show confidence and evidence  
6. Show suggested estimate  
7. Show Anomaly Explorer row  
8. Show sensor-health trend  
9. Show evaluation metrics **if measured**  
10. Explain architecture  

If you POST a custom spike, say you are sending a **synthetic** test observation.

---

## G. Technical talking points

### Rules

Missing/garbled values, RH outside 0–100, configurable T/P envelopes, frozen window, jump thresholds. Envelopes are demo sanity bounds, not official IMD limits.

### Statistical

Rolling median + MAD robust z-score on a causal window. Flags local outliers without assuming a Gaussian climate model.

### Isolation Forest

Unsupervised trees that isolate points with few random splits. Rare points isolate faster. We train on clean earlier time, infer later. Source: Liu, Ting, Zhou (2008); we use scikit-learn.

### Ensemble

Weighted sum of layer scores. Default weights are a design choice, **not** proven optimal.

### SHAP

Feature contribution for the Isolation Forest prediction when the library works. Otherwise we rank deviations from the training median. We never invent a story.

### Correction

Interpolate or median. Estimated only.

### Sensor health

Weighted penalty of missing/anomaly/frozen/spike rates. Inspection language only.

---

## H. Common viva questions (accurate answers)

**What is anomaly detection?**  
Finding observations that do not fit an expected pattern. Here: AWS T/P/RH that look faulty or internally inconsistent.

**Why Isolation Forest?**  
Low-dimension tabular unsupervised problem; fast; standard baseline; enough for an explainable MVP. We still keep rules and statistics.

**Why not deep learning?**  
A 3-variable series does not need a deep model for a first system. Deep models are harder to explain, easier to overfit on synthetic data, and heavier to demo. They remain a possible later comparison, not a missing official requirement.

**What is a frozen sensor?**  
The same numeric value repeated for N consecutive steps (configurable). That can indicate a stuck report. We do not assert the physical cause.

**How do you distinguish genuine weather from sensor faults?**  
We cannot do that perfectly. Genuine extremes can look anomalous. Neighbour stations (official example) and forecasts would help; neighbours are future work; forecasts are out of scope. We report evidence, not certainty.

**How did you create labels?**  
The injector writes the type and variable it changed. Labels are for synthetic evaluation, not human-labelled IMD storms.

**What is synthetic anomaly injection?**  
Starting from a smooth generated series and inserting known faults (spike, freeze, dropout, garbled, joint inconsistency) with a seed.

**What is SHAP?**  
A method to attribute a model output to input features. We use it when available. It does not replace rule evidence.

**How is confidence calculated?**  
`100 * clip(weighted combined score, 0, 1)`.

**Is confidence the same as probability?**  
No. Not unless we calibrate and evaluate that calibration (we have not claimed that).

**How do you prevent false alarms?**  
Causal robust statistics, ensemble threshold, priority of specific types, configurable knobs. We still expect false alarms on rare real weather. FAR is reported from evaluation when run.

**How do you evaluate the model?**  
Labelled hold-out synthetic set; precision/recall/F1 first; see DATA_AND_ML.md.

**Can this work in real time?**  
Each observation is processed independently with a short history buffer. We demonstrate that with replay and measured `processing_ms`. We have not connected a live IMD socket (none was provided).

**Can this scale to many stations?**  
The schema and buffers are per `station_id`. MVP is one process. Horizontal scale is future engineering, not magic.

**Why is ESP32 optional?**  
The PS lists Edge AI on ESP32 as suggested technology. The required outcome is software detection, alerts, and a dashboard. We did not block the MVP on hardware we do not have.

**What are limitations?**  
Read ASSUMPTIONS_AND_LIMITATIONS.md aloud if needed: synthetic data, three variables, no hardware, confidence not a probability, no production IMD claim.

**Is this 98% accurate?**  
We do not say that. Quote the evaluation file or say it is not measured on this machine.

**Did you use official IMD data?**  
No file in this repo is official IMD data unless CONTEXT.md and DATA_AND_ML.md are later updated with verified provenance.

**What is the dew-point check?**  
Magnus approximation with Alduchov & Eskridge (1996) coefficients; dew point should not exceed air temperature.

---

## I. Slide outline (suggested)

1. Title: SkyGuard AI — PS 26073  
2. Problem (doctor for sensor data)  
3. Scope / non-scope  
4. Architecture  
5. Detectors  
6. Demo screenshots *only if captured from a real run*  
7. Evaluation *only measured*  
8. Limitations and future work  
9. Team  

---

## J. Honesty checklist before you present

- [ ] Banner says Simulated Real-Time Stream  
- [ ] Sample called synthetic  
- [ ] No invented %  
- [ ] No “hardware confirmed”  
- [ ] ESP32 not implied as built  
- [ ] Suggested values labelled estimated  
