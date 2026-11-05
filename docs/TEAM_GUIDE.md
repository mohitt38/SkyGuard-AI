# SkyGuard AI — Team Guide

Team: **Mohit**, **Vandita**, **Sakina**

Keep this light. No Jira-style process.

**Public site:** https://skyguardai-live.vercel.app  
**Handbook PDF:** `docs/SkyGuard_AI_Team_Handbook.pdf` (regenerate with `python scripts/_build_team_handbook_pdf.py`)  
**Source of truth:** `docs/CONTEXT.md`

Showcase an alert with **Show sample fault**, not Get city weather. Phone and desktop both work; hard-refresh after a deploy.

---

## 1. Responsibilities

### Mohit — AI/ML and backend

- Isolation Forest train/infer, features, ensemble, confidence, severity
- Rule / statistical / physical / joint-multivariate detectors
- SHAP or fallback explanations
- Correction estimates
- FastAPI routes, WebSocket, SQLAlchemy
- Must be able to explain Isolation Forest and why we did **not** start with deep learning

**Primary folders:** `backend/app/ml`, `backend/app/services`, `backend/app/api`, `backend/app/db`

### Vandita — frontend

- Home, Live, Alerts, Health, Scores, How it works
- Charts with anomaly markers
- Anomaly cards (format in PRD)
- WebSocket hook
- Must be able to explain how the UI maps to API fields and why raw vs suggested values are both shown

**Primary folder:** `frontend/`

### Sakina — data, eval, tests, docs

- Synthetic generator and injector
- Evaluation CLI and metric definitions
- pytest coverage of pipeline
- Documentation consistency with CONTEXT.md
- Must be able to explain how labels were created and why data is synthetic

**Primary folders:** `scripts/`, `data/`, `backend/tests/`, `docs/`

All three run the full demo before any presentation.

---

## 2. How modules connect

```text
Sakina's CSV  --ingest-->  Mohit's detect()  --JSON-->  Vandita's pages
                 \                                 \
                  \--> SQLite                       \--> WebSocket
```

One detect function serves API, replay, and evaluation. Do not copy detection logic into the frontend.

---

## 3. Development workflow

1. Pull / sync the branch.
2. Read CONTEXT.md if you change scope.
3. Change code + tests + docs together.
4. Run `pytest backend/tests -q` (and frontend tests if you touched UI).
5. If you change thresholds, change `config/skyguard.yaml` only.
6. If you change behaviour, update the matching doc in the same change.

---

## 4. Branch strategy (simple)

| Branch | Use |
| --- | --- |
| `main` | Demo-ready |
| `feat/<short-name>` | One focused change |

Do not put secrets on any branch.

**Pull requests:** only when the team asks to use GitHub PRs. Until then, small commits on agreed branches are enough.

When a PR is used:

- Title says why
- Tests run locally first
- No generated dumps (`artifacts/`, caches)
- Do not claim metrics you did not measure

---

## 5. Tests before you share work

```bat
.venv\Scripts\activate
pytest backend/tests -q
cd frontend && npm test
```

Sakina owns keeping the test command green; Mohit/Vandita must not merge knowingly red tests.

---

## 6. Coding conventions

- Python: type hints, small functions, Ruff
- Thresholds: config only
- API: Pydantic models, snake_case
- Frontend: TypeScript, no unused UI kits
- No `TODO: implement later` on required MVP features
- No LLM-generated fake explanations
- Comments explain *why* when the rule is subtle (e.g. causal windows)

---

## 7. How to update documentation

1. Change CONTEXT.md if the decision is global.
2. Align PRD / ARCHITECTURE / DATA_AND_ML / API / SETUP.
3. Mark new items as PROJECT DESIGN DECISION / MVP / FUTURE / ASSUMPTION / LIMITATION.
4. Never paste invented scores into docs.

---

## 8. How to reproduce experiments

```bat
python scripts/generate_synthetic_data.py
python scripts/inject_anomalies.py
python scripts/train_model.py
python scripts/evaluate.py
```

Record seed, config, model version, and the timestamped JSON path. Keep old evaluation files.

---

## 9. What each member should explain in viva

**Mohit**

- Four-layer pipeline and ensemble weights (not “optimal”)
- Isolation Forest idea (random partitions, isolation of rare points)
- Why SHAP / fallback
- Confidence ≠ probability
- Leakage: temporal split

**Vandita**

- Page map (Home / Live / Alerts / Health / Scores / How it works), Alert raised banner, and alert anatomy
- Simulated vs city weather vs sample fault labelling
- How filters hit query params
- Empty states when model/eval missing

**Sakina**

- How clean series and labels are generated
- Metric definitions and class imbalance
- Test strategy (unit / integration / e2e spike)
- What is not in the dataset (no IMD dump)

**Shared (all three)**

- PS 26073 in one minute
- Limitations list
- “We do not claim hardware root cause”

---

## 10. Communication rule

If something is unknown, write “Not provided in the supplied SIH problem statement” or “Not yet measured.” Do not fill the gap with a confident guess.
