# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository overview

Space DC Simulator — a modular orbital LLM data-center engineering + economics
simulator. Python FastAPI backend wraps a pure-library simulation engine; a
Vite/React/TS SPA drives it via `/api/*`. There is no test suite; verification
is by running the engine end-to-end (CLI dashboard or a smoke `/api/simulate`).

## Commands

A `.venv` exists at the repo root (Python 3.11) but only the interpreter is
installed there — backend deps are installed system-wide via `pip3 --user`
(see README).

```bash
# Backend (production: FastAPI serves the built SPA + the API on one port)
python3 -m uvicorn backend.app:app --port 8000

# Backend (dev, API only, hot reload)
python3 -m uvicorn backend.app:app --port 8000 --reload

# Frontend dev server (HMR + /api proxy → :8000)
cd frontend && npm run dev          # http://localhost:5173

# Frontend build (writes frontend/dist; FastAPI mounts it on /)
cd frontend && npm run build
cd frontend && npm run typecheck    # tsc -b --noEmit, no emit

# Smoke a simulation against a running backend
curl -s -X POST -H 'Content-Type: application/json' \
  -d '{"scenario_name":"smoke","target_tps":50000,"target_tbps":10,"mc_trials":80,"apply_tech_curves":false}' \
  http://127.0.0.1:8000/api/simulate
```

The CLI dashboard renderer lives at `backend/cli/dashboard.py`. The README
references a top-level `run_simulation.py` driver, but that file is not
present in the tree — the same engine is reachable via `backend.space_dc.scenarios.run_all_scenarios()`
or the API.

There are no Python tests, no linter config, and no formatter config.

## Architecture

### Pipeline shape — `simulate()` is the only public engine entry point

`backend/space_dc/simulator.py` chains seven stages from `pipeline/`:

1. `working_db` — clone `DB`, apply tech curves for `start_year`, merge user
   `db_overrides`, build the synergy roster.
2. `sizing` — instantiate every `Factor` subclass and any user-defined extra
   factors; each returns a `SubsystemReport(mass_kg, power_w, cost_usd, detail)`.
3. `structure` — mass roll-up, structure, propulsion, drag.
4. `reliability_ops` — RBD availability, PUE, latency, gateway.
5. `static_costs` — deterministic capex / opex / NRE / synergy capex.
6. `mc` — Monte Carlo + per-trial cashflow + terrestrial benchmark.
7. `summary` — flatten into the dict returned to the API.

The return shape of `simulate()` is a public contract — `routes/simulate.py`
+ `charting.py` consume it directly. Don't reorder or rename top-level keys.

### Three composable factor families — same pattern, different ABC

Anything physical, stochastic, or revenue-side is a class in one of these
packages, one class per file (see "Modularity" below):

- `factors/` — `Factor.compute(**kwargs) -> SubsystemReport`. Engineering
  subsystems (compute, comm, cooling, power, shielding, ADCS/avionics,
  structure, propulsion, thermal cycling, atomic oxygen, deployables).
- `risks/` — `RiskFactor.sample(rng, ctx) -> RiskOutcome`. Per-trial Monte
  Carlo events (downtime, asset loss, extra cost, revenue multiplier).
- `synergies/` — `SynergyFactor` exposes `capex_delta / opex_delta_yr /
  mass_delta_kg / power_delta_kw / revenue_yr / risk_modifier`. Each
  describes a cross-industry partnership (D2C, EO, hosted payload, etc.).

To add a new built-in: create one file under the appropriate package, register
it in that package's `__init__.py`, and (for synergies/risks) ensure any DB
parameters live under `space_dc/db/` with a key the class reads from
`self.params`.

### User-defined factors — mirror of the built-in trio at runtime

`backend/custom_runtime.py` lets users persist formulas (asteval strings) for
`factor`, `risk`, and `synergy`. At simulate time, `build_custom_runtime()`
materializes `_CustomFactorClass` / `_CustomRiskClass` / `_CustomSynergyClass`
that evaluate those strings against a whitelisted context (`CONTEXT_VARS`).
The set of allowed variable names is the user-facing contract — when you
expose a new engine value to formulas, add it to `CONTEXT_VARS` AND make sure
the simulator pipeline actually sets it in the per-call ctx dict, otherwise
the UI's catalog will list a name that evaluates to default.

### DB is a single nested dict

`backend/space_dc/db/__init__.py` composes per-domain modules into one flat
`DB` dict. `tech_curves.py` interpolates time-indexed leaves and merges user
DB overrides on top. The `db_overrides` SQLite row (`backend/store.py`)
persists a sparse override tree the UI can edit.

### One process, two runtimes

`backend/app.py` mounts `frontend/dist/assets` and falls back to `index.html`
for any non-`/api/*` path so SPA deep links work after `npm run build`. The
Vite dev server (`frontend/vite.config.ts`) proxies `/api/*` to :8000 in dev,
so the same `api.ts` works in both modes.

## Conventions

- **Modularity:** one class per file under the relevant package, not one big
  script. Import the class in the package's `__init__.py` to expose it.
- **Engine code is pure-library**: `space_dc/*` performs no I/O and has no
  FastAPI imports. Persistence and HTTP live in `backend/store.py`,
  `backend/routes/*`, `backend/app.py`. Keep that separation.
- **Pydantic schemas** for every request/response live in `backend/schemas.py`.
- **Charts** are built server-side in `backend/charting.py` (Plotly JSON
  payloads) and rendered in `ResultsPane.tsx` via `plotly.js-dist-min`.
- Numbers in the DB are order-of-magnitude defensible (datasheets, NASA flux
  models, public disclosures, EIA LCOE). For trade-space exploration, not
  flight design — keep that framing in any engineering text added to the UI.
