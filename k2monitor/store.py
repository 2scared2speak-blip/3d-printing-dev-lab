"""Everything that is remembered between runs lives in one SQLite file."""
import csv
import math
import sqlite3
import time

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS reading(
  time REAL, online INT, state TEXT, file TEXT, progress REAL, nozzle REAL, bed REAL,
  chamber REAL, error TEXT);
CREATE TABLE IF NOT EXISTS event(time REAL, kind TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS job(
  job_id TEXT PRIMARY KEY, file TEXT, status TEXT, started REAL, ended REAL,
  print_s REAL, filament_mm REAL, project TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS spool(
  id INTEGER PRIMARY KEY, maker TEXT, material TEXT, color TEXT, net_g REAL, price REAL,
  slot TEXT DEFAULT '', added REAL);
CREATE TABLE IF NOT EXISTS usage(
  time REAL, spool_id INT REFERENCES spool(id), grams REAL, source TEXT, note TEXT);
"""
# Typical solid densities in g/cm3. Check the maker's data sheet for exact work.
DENSITY = {"PLA": 1.24, "PETG": 1.27, "ABS": 1.04, "ASA": 1.07, "TPU": 1.21, "PA": 1.14}


def connect(path=None):
    path = path or config.DATABASE
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def grams(mm, material="PLA", diameter=1.75):
    """Weight of a length of filament: volume of a thin cylinder times density."""
    return math.pi * (diameter / 2) ** 2 * mm / 1000 * DENSITY.get(material.upper(), 1.24)


# ------------------------------------------------------------ health history
def log_reading(db, s):
    db.execute("INSERT INTO reading VALUES(?,?,?,?,?,?,?,?,?)",
               (s["time"], s["online"], s["state"], s["file"], s["progress"], s["nozzle"],
                s["bed"], s["chamber"], s["error"]))
    db.commit()


def log_event(db, kind, detail=""):
    db.execute("INSERT INTO event VALUES(?,?,?)", (time.time(), kind, detail))
    db.commit()


# ----------------------------------------------------------------- inventory
def add_spool(db, maker, material, color, net_g=1000, price=0.0, slot=""):
    cur = db.execute("INSERT INTO spool(maker,material,color,net_g,price,slot,added) "
                     "VALUES(?,?,?,?,?,?,?)",
                     (maker, material.upper(), color, net_g, price, slot.upper(), time.time()))
    db.commit()
    return cur.lastrowid


def use(db, spool_id, amount_g, source="estimated", note=""):
    """source: 'measured' (you weighed the spool) or 'estimated' (slicer or length based)."""
    if source not in ("measured", "estimated"):
        raise ValueError("source must be measured or estimated")
    if not db.execute("SELECT 1 FROM spool WHERE id=?", (spool_id,)).fetchone():
        raise ValueError(f"there is no spool {spool_id}")
    db.execute("INSERT INTO usage VALUES(?,?,?,?,?)", (time.time(), spool_id, amount_g, source, note))
    db.commit()


def weigh(db, spool_id, left_g):
    """Correct a spool to a weighed amount (scale reading minus the empty spool)."""
    row = [r for r in spools(db) if r["id"] == spool_id]
    if not row:
        raise ValueError(f"there is no spool {spool_id}")
    use(db, spool_id, row[0]["left_g"] - left_g, "measured", "weighed")


def spools(db):
    return db.execute("""SELECT s.*, s.net_g - COALESCE(SUM(u.grams), 0) AS left_g,
        CASE WHEN SUM(u.source = 'estimated') > 0 THEN 'includes estimates' ELSE 'measured' END
        AS quality FROM spool s LEFT JOIN usage u ON u.spool_id = s.id
        GROUP BY s.id ORDER BY s.id""").fetchall()


# ------------------------------------------------------------------- reports
def import_history(db, jobs):
    """Copy Moonraker's job records. Running it twice does not create duplicates."""
    before = db.total_changes
    for j in jobs:
        db.execute("""INSERT INTO job(job_id,file,status,started,ended,print_s,filament_mm)
            VALUES(?,?,?,?,?,?,?) ON CONFLICT(job_id) DO UPDATE SET status=excluded.status,
            ended=excluded.ended, print_s=excluded.print_s, filament_mm=excluded.filament_mm""",
                   (str(j.get("job_id")), j.get("filename"), j.get("status"), j.get("start_time"),
                    j.get("end_time"), j.get("print_duration"), j.get("filament_used")))
    db.commit()
    return db.total_changes - before


def report(db, price_per_kg=20.0, material="PLA", days=None):
    since = time.time() - days * 86400 if days else 0
    jobs = db.execute("SELECT * FROM job WHERE started >= ? ORDER BY started", (since,)).fetchall()
    ended = [j for j in jobs if j["ended"]]
    hours = sum(j["print_s"] or 0 for j in jobs) / 3600
    weight = sum(grams(j["filament_mm"] or 0, material) for j in jobs)
    span = (max(j["ended"] for j in ended) - min(j["started"] for j in ended)) / 3600 if ended else 0
    counts = {}
    for j in jobs:
        counts[j["status"]] = counts.get(j["status"], 0) + 1
    return {"jobs": len(jobs), "by_status": counts, "print_hours": round(hours, 1),
            "filament_g_estimate": round(weight), "cost_estimate": round(weight / 1000 * price_per_kg, 2),
            "utilisation_percent": round(100 * hours / span, 1) if span else None}


def export_csv(db, table, path):
    if table not in ("reading", "event", "job", "spool", "usage"):
        raise ValueError("unknown table")
    rows = db.execute(f"SELECT * FROM {table}").fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([c[1] for c in db.execute(f"PRAGMA table_info({table})")])
        w.writerows(rows)
    return len(rows)
