"""SQLite persistence for saved scenarios + custom factors + DB overrides."""

from __future__ import annotations
import json
import sqlite3
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "store.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    config TEXT NOT NULL,                 -- JSON blob
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS custom_factors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL CHECK(kind IN ('factor','risk','synergy')),
    spec TEXT NOT NULL,                   -- JSON blob describing formulas
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS db_overrides (
    -- single-row table holding the user's current DB override tree
    id INTEGER PRIMARY KEY CHECK(id = 1),
    overrides TEXT NOT NULL,
    updated_at REAL NOT NULL
);
"""


def _conn() -> sqlite3.Connection:
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db() -> None:
    with _conn() as c:
        c.executescript(SCHEMA)
        # Seed empty overrides row
        cur = c.execute("SELECT 1 FROM db_overrides WHERE id = 1")
        if cur.fetchone() is None:
            c.execute(
                "INSERT INTO db_overrides (id, overrides, updated_at) "
                "VALUES (1, ?, ?)",
                (json.dumps({}), time.time()),
            )


# ---- Scenarios ----------------------------------------------------------
def list_scenarios() -> List[Dict[str, Any]]:
    with _conn() as c:
        rows = c.execute(
            "SELECT id, name, config, created_at, updated_at "
            "FROM scenarios ORDER BY updated_at DESC"
        ).fetchall()
    return [
        {"id": r["id"], "name": r["name"], "config": json.loads(r["config"]),
         "created_at": r["created_at"], "updated_at": r["updated_at"]}
        for r in rows
    ]


def get_scenario(scenario_id: int) -> Optional[Dict[str, Any]]:
    with _conn() as c:
        row = c.execute(
            "SELECT id, name, config FROM scenarios WHERE id = ?",
            (scenario_id,),
        ).fetchone()
    if row is None:
        return None
    return {"id": row["id"], "name": row["name"],
            "config": json.loads(row["config"])}


def save_scenario(name: str, config: Dict[str, Any]) -> Dict[str, Any]:
    now = time.time()
    payload = json.dumps(config)
    with _conn() as c:
        try:
            cur = c.execute(
                "INSERT INTO scenarios (name, config, created_at, updated_at) "
                "VALUES (?, ?, ?, ?)",
                (name, payload, now, now),
            )
            sid = cur.lastrowid
        except sqlite3.IntegrityError:
            c.execute(
                "UPDATE scenarios SET config = ?, updated_at = ? WHERE name = ?",
                (payload, now, name),
            )
            sid = c.execute(
                "SELECT id FROM scenarios WHERE name = ?", (name,)
            ).fetchone()["id"]
    return {"id": sid, "name": name, "config": config}


def delete_scenario(scenario_id: int) -> bool:
    with _conn() as c:
        cur = c.execute("DELETE FROM scenarios WHERE id = ?", (scenario_id,))
    return cur.rowcount > 0


# ---- Custom factors -----------------------------------------------------
def list_custom_factors() -> List[Dict[str, Any]]:
    with _conn() as c:
        rows = c.execute(
            "SELECT id, name, kind, spec, created_at FROM custom_factors "
            "ORDER BY created_at DESC"
        ).fetchall()
    return [
        {"id": r["id"], "name": r["name"], "kind": r["kind"],
         "spec": json.loads(r["spec"]), "created_at": r["created_at"]}
        for r in rows
    ]


def save_custom_factor(name: str, kind: str,
                       spec: Dict[str, Any]) -> Dict[str, Any]:
    now = time.time()
    payload = json.dumps(spec)
    with _conn() as c:
        try:
            cur = c.execute(
                "INSERT INTO custom_factors (name, kind, spec, created_at) "
                "VALUES (?, ?, ?, ?)",
                (name, kind, payload, now),
            )
            fid = cur.lastrowid
        except sqlite3.IntegrityError:
            c.execute(
                "UPDATE custom_factors SET kind = ?, spec = ? WHERE name = ?",
                (kind, payload, name),
            )
            fid = c.execute(
                "SELECT id FROM custom_factors WHERE name = ?", (name,)
            ).fetchone()["id"]
    return {"id": fid, "name": name, "kind": kind, "spec": spec}


def delete_custom_factor(factor_id: int) -> bool:
    with _conn() as c:
        cur = c.execute(
            "DELETE FROM custom_factors WHERE id = ?", (factor_id,)
        )
    return cur.rowcount > 0


# ---- DB overrides -------------------------------------------------------
def get_overrides() -> Dict[str, Any]:
    with _conn() as c:
        row = c.execute(
            "SELECT overrides FROM db_overrides WHERE id = 1"
        ).fetchone()
    return json.loads(row["overrides"]) if row else {}


def set_overrides(overrides: Dict[str, Any]) -> Dict[str, Any]:
    with _conn() as c:
        c.execute(
            "UPDATE db_overrides SET overrides = ?, updated_at = ? WHERE id = 1",
            (json.dumps(overrides), time.time()),
        )
    return overrides
