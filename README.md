# Virtual Organ-on-Chip (Smart Liver-on-a-Chip)

Prototype full-stack project: a FastAPI backend that stores simulated chip
telemetry, runs a transparent rule-based analysis of each reading, keeps a pump
command log and an experiment register, plus a React (Vite) dashboard for
entering readings and sending simulated pump commands.

**All readings and outcomes are simulated.** This is an illustrative model, not
a validated physical-chip, CFD or clinical simulation.

## Repository layout

- `backend/` — FastAPI service (`main.py`), Pydantic schemas, SQLite storage
  (`database.py`) and the analysis/recommendations/device services under
  `backend/services/`.
- `src/` — React dashboard served by Vite (`index.html` is the entry point).
- `Virtual Organ-on-chip.html` — the original self-contained single-file demo
  (HTML + CSS + JS + Three.js scene). Open it directly in a browser.

## Run the backend

```bash
python -m pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

The API is served on `http://127.0.0.1:8000`, with interactive docs at
`/docs`. SQLite data is written to `organ_on_chip.db` in the repository root
(ignored by git).

## Run the frontend

```bash
npm install
npm run dev
```

The dashboard polls `http://127.0.0.1:8000/api/dashboard`; start the backend
first. To point it at another API instance, set `VITE_API_BASE` in `.env.local`.

`.env.local` also carries the Supabase project URL and publishable key used by
the frontend template (`VITE_SUPABASE_URL`, `VITE_SUPABASE_PUBLISHABLE_KEY`).
The publishable key is a client-side key; never put a service-role key in this
file.

## API summary

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Liveness probe |
| GET | `/api/device/status` | Simulated device/pump state |
| POST | `/api/telemetry` | Store a reading and return its analysis |
| GET | `/api/telemetry/latest` | Most recent stored reading |
| GET | `/api/dashboard` | Latest reading + analysis + recommendations |
| POST | `/api/ai/analyze` | Rule-based analysis without storing |
| POST | `/api/control/pump` | Log a simulated pump ON/OFF command |
| GET | `/api/control/history` | Recent pump commands |
| POST/GET | `/api/experiments` | Create/list experiment records |

## Safety note

The pump control endpoint only updates an in-memory simulated state and rows
in SQLite. No GPIO or hardware output is activated anywhere in this codebase.
