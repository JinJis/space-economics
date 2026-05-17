"""
Top-level FastAPI app.

Production:
    cd frontend && npm run build              # writes frontend/dist/
    python3 -m uvicorn backend.app:app --port 8000
        FastAPI serves frontend/dist at / and the API at /api/*.

Development:
    python3 -m uvicorn backend.app:app --reload --port 8000  # API only
    cd frontend && npm run dev                # Vite on :5173 with /api proxy

If frontend/dist does NOT exist, the root path returns a help message
pointing the user at `npm run build` -- nothing else changes about the
API surface.
"""

from __future__ import annotations
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse

from backend import store
from backend.routes.catalog      import router as catalog_router
from backend.routes.simulate     import router as simulate_router
from backend.routes.scenarios    import router as scenarios_router
from backend.routes.custom       import router as custom_router
from backend.routes.db_overrides import router as db_overrides_router

FRONTEND_DIST = (Path(__file__).parent.parent / "frontend" / "dist").resolve()

app = FastAPI(title="Space DC Simulator API",
              version="1.0",
              description="Web API for the orbital LLM data-center "
                          "engineering + economics engine.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # local dev; restrict on deploy
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _init() -> None:
    store.init_db()


app.include_router(catalog_router)
app.include_router(simulate_router)
app.include_router(scenarios_router)
app.include_router(custom_router)
app.include_router(db_overrides_router)


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


# ---- Static frontend ----------------------------------------------------
# Vite emits hashed assets to frontend/dist/assets/* and the entry HTML to
# frontend/dist/index.html.  Mount /assets straight at the assets dir; for
# everything else (including /, deep links, refreshes), fall back to
# index.html so the SPA router can take over.
if (FRONTEND_DIST / "assets").exists():
    app.mount("/assets",
              StaticFiles(directory=FRONTEND_DIST / "assets"),
              name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    # API routes always take precedence (FastAPI evaluates registered
    # routes in declaration order; /api/* routers are included above).
    if full_path.startswith("api/"):
        return JSONResponse({"detail": "Not Found"}, status_code=404)

    index = FRONTEND_DIST / "index.html"
    if index.exists():
        return FileResponse(index)

    return JSONResponse(
        {
            "detail": "Frontend not built.  Run `cd frontend && npm run build`, "
                      "or run the Vite dev server separately with "
                      "`cd frontend && npm run dev`."
        },
        status_code=503,
    )
