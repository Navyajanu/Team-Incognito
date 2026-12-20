import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "organ_on_chip.db"


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS telemetry (
            id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
            temperature_c REAL NOT NULL, ph REAL NOT NULL, flow_ml_min REAL,
            dissolved_oxygen_mg_l REAL, pressure_kpa REAL, source TEXT)""")
        c.execute("""CREATE TABLE IF NOT EXISTS controls (
            id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp TEXT NOT NULL,
            action TEXT NOT NULL, duration_seconds INTEGER NOT NULL, mode TEXT NOT NULL)""")
        c.execute("""CREATE TABLE IF NOT EXISTS experiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
            name TEXT NOT NULL, cell_or_tissue_model TEXT, notes TEXT)""")


def save_telemetry(d):
    stamp = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        cur = c.execute(
            """INSERT INTO telemetry
            (timestamp, temperature_c, ph, flow_ml_min, dissolved_oxygen_mg_l, pressure_kpa, source)
            VALUES (?,?,?,?,?,?,?)""",
            (stamp, d["temperature_c"], d["ph"], d.get("flow_ml_min"),
             d.get("dissolved_oxygen_mg_l"), d.get("pressure_kpa"), d.get("source")))
        return {"id": cur.lastrowid, "timestamp": stamp, **d}


def latest_telemetry():
    with connect() as c:
        row = c.execute("SELECT * FROM telemetry ORDER BY id DESC LIMIT 1").fetchone()
        return dict(row) if row else None


def save_control(d):
    stamp = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO controls(timestamp, action, duration_seconds, mode) VALUES(?,?,?,?)",
            (stamp, d["action"], d["duration_seconds"], d["mode"]))
        return {"id": cur.lastrowid, "timestamp": stamp, **d}


def list_controls(limit):
    with connect() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM controls ORDER BY id DESC LIMIT ?", (limit,))]


def create_experiment(d):
    stamp = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        cur = c.execute(
            "INSERT INTO experiments(created_at, name, cell_or_tissue_model, notes) VALUES(?,?,?,?)",
            (stamp, d["name"], d.get("cell_or_tissue_model"), d.get("notes", "")))
        return {"id": cur.lastrowid, "created_at": stamp, **d}


def list_experiments(limit):
    with connect() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM experiments ORDER BY id DESC LIMIT ?", (limit,))]
