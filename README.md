# Space DC Simulator

Modular orbital LLM data-center engineering + economics simulator with
a web UI for live scenario exploration.

## Architecture

```
backend/
  app.py                  FastAPI app (serves API + built frontend)
  charting.py             Plotly figure builders
  custom_runtime.py       asteval sandbox for user-typed factors / risks / synergies
  routes/                 /api/* endpoint handlers
  schemas.py              Pydantic request/response shapes
  store.py                SQLite persistence (scenarios, custom factors, DB overrides)
  data/                   runtime SQLite database lives here
  cli/
    dashboard.py          legacy 18-panel matplotlib dashboard (CLI-only renderer)
  space_dc/               core simulation engine (library code, no I/O)
    physics, db, factors, risks, synergies, ops, reliability,
    finance, cashflow, monte_carlo, benchmark,
    pipeline/             per-stage helpers used by simulate()
      working_db, sizing, structure, reliability_ops,
      static_costs, mc, summary
    simulator.py          end-to-end simulate() orchestration
    sensitivity.py        tornado + 2-D break-even sweeps
    trajectory.py         multi-year tech-curve sweep
    scenarios.py          preset scenario suite

frontend/                 Vite + React + TypeScript + Tailwind v4 SPA
  src/
    main.tsx, App.tsx, api.ts, types.ts, util.ts
    components/*.tsx      ScenarioForm, SynergyToggles, DBEditor,
                          CustomFactorBuilder, ResultsPane, ScenarioLibrary
  vite.config.ts          dev proxy /api -> :8000, prod build to dist/
  index.html              SPA entry

run_simulation.py         CLI driver -- runs every scenario, prints tables,
                          and writes space_dc_dashboard.png
```

## Run with Docker (recommended)

A single `compose.yaml` exposes three deployment modes via compose
profiles.  SQLite state (saved scenarios, custom factors, DB overrides)
persists across rebuilds on the `backend-data` named volume.

```bash
# local -- backend (--reload) + Vite (HMR), source bind-mounted both sides
docker compose --profile local up --build
# open http://localhost:5173   (the Vite proxy forwards /api to the backend)

# dev -- single container, FastAPI serves /api and the built SPA on :8000
docker compose --profile dev up --build
# open http://localhost:8000

# prod -- single container, multi-worker uvicorn, restart=unless-stopped
docker compose --profile prod up --build -d
# open http://localhost:8000
```

Useful overrides:

| Env var            | Default | Effect                                      |
|--------------------|---------|---------------------------------------------|
| `BACKEND_PORT`     | `8000`  | Host port for the API (all profiles)        |
| `FRONTEND_PORT`    | `5173`  | Host port for the Vite dev server (`local`) |
| `UVICORN_WORKERS`  | `4`     | Worker count in the `prod` profile          |

```bash
docker compose --profile local down          # stop local dev containers
docker compose --profile prod logs -f        # tail prod logs
docker volume rm space-dc_backend-data       # wipe persisted SQLite
```

`/api/*` is the API surface, `/` is the SPA, and `/docs` is the
interactive Swagger UI.

## Run without Docker (bare metal)

```bash
# one-time backend install (or `pip install -r backend/requirements.txt`)
pip3 install --user --break-system-packages \
    fastapi 'uvicorn[standard]' asteval 'pydantic>=2' numpy pandas matplotlib

# one-time frontend build
cd frontend
npm install                 # creates node_modules + lock
npm run build               # writes frontend/dist
cd ..

# run -- FastAPI serves both the API and the built SPA on :8000
python3 -m uvicorn backend.app:app --port 8000

# open
xdg-open http://localhost:8000
```

### Hot module reload (bare metal)

Run two processes:

```bash
# terminal 1 -- backend, API only
python3 -m uvicorn backend.app:app --port 8000 --reload

# terminal 2 -- Vite dev server with HMR + /api proxy to :8000
cd frontend
npm run dev
# open http://localhost:5173
```

Vite's dev server proxies every `/api/*` request to the FastAPI port
(see `frontend/vite.config.ts`).  In Docker local mode the same proxy
points at the `backend-local` service via `VITE_API_PROXY_TARGET`.

## CLI dashboard

```bash
python3 run_simulation.py
# writes space_dc_dashboard.png next to this README
```

This is independent of the web app: it imports the same engine
(`backend.space_dc.*`) and renders the legacy 18-panel matplotlib
dashboard via `backend.cli.dashboard`.

## Custom factors

User-typed formulas are evaluated server-side via `asteval` against a
whitelisted context (see `backend/custom_runtime.py`).  Persisted to
SQLite.  Three kinds:

- `factor`  -- engineering subsystem (mass + cost + power)
- `risk`    -- Monte Carlo event (poisson rate + per-event impact)
- `synergy` -- industry partnership (capex / opex / mass / power / revenue)

The available formula variables are advertised through `/api/catalog`
and shown in the Custom Factors panel of the UI.

## API

| Route                          | Method     | Purpose |
|--------------------------------|------------|---------|
| `/api/health`                  | GET        | liveness |
| `/api/catalog`                 | GET        | DB tree, model/orbit/launcher enums, synergy classes, formula context |
| `/api/simulate`                | POST       | run engine, return summary + Plotly figures |
| `/api/scenarios`               | GET / POST | list / save scenarios |
| `/api/scenarios/{id}`          | GET / DELETE | fetch / delete |
| `/api/custom_factors`          | GET / POST | list / save custom factors |
| `/api/custom_factors/{id}`     | DELETE     | remove |
| `/api/custom_factors/validate` | POST       | check a formula compiles |
| `/api/db_overrides`            | GET / PUT  | persist parameter overrides |

Open `/docs` for interactive Swagger UI.

## Disclaimer

Numbers are order-of-magnitude defensible (commercial datasheets, NASA
debris flux models, public SpaceX/Maxar disclosures, EIA LCOE reports).
Intended for trade-space exploration, not flight design.
