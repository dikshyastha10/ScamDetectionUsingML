import os
import sqlite3
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scans.db")
SCHEMA = """CREATE TABLE IF NOT EXISTS scans (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL,
  input_type TEXT NOT NULL,
  input_text TEXT NOT NULL,
  sender TEXT,
  label TEXT NOT NULL,
  risk_score INTEGER NOT NULL,
  ml_prob REAL,
  reasons TEXT,
  category TEXT NOT NULL DEFAULT 'Unclassified',
  language TEXT NOT NULL DEFAULT 'Unknown',
  components TEXT NOT NULL DEFAULT '{}',
  overrides TEXT NOT NULL DEFAULT '[]'
)"""
NEW_COLUMNS = {
    "category": "TEXT NOT NULL DEFAULT 'Unclassified'",
    "language": "TEXT NOT NULL DEFAULT 'Unknown'",
    "components": "TEXT NOT NULL DEFAULT '{}'",
    "overrides": "TEXT NOT NULL DEFAULT '[]'",
    "coverage_note": "TEXT NOT NULL DEFAULT ''",
}


def conn(path=None):
    connection = sqlite3.connect(path or DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(path=None):
    with conn(path) as connection:
        connection.execute(SCHEMA)
        existing = {row[1] for row in connection.execute("PRAGMA table_info(scans)")}
        for name, definition in NEW_COLUMNS.items():
            if name not in existing:
                connection.execute(f"ALTER TABLE scans ADD COLUMN {name} {definition}")


def save_scan(result, input_type, text, sender, path=None):
    with conn(path) as connection:
        cursor = connection.execute(
            """INSERT INTO scans
            (created_at,input_type,input_text,sender,label,risk_score,ml_prob,reasons,category,language,components,overrides,coverage_note)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), input_type, text, sender,
             result["label"], result["risk_score"], result.get("ml_prob"),
             json.dumps(result.get("reasons", []), ensure_ascii=False),
             result.get("category", "Unclassified"), result.get("language", "Unknown"),
             json.dumps(result.get("components", {})), json.dumps(result.get("overrides", [])),
             result.get("coverage_note") or "")
        )
        return cursor.lastrowid


def get_scan(scan_id, path=None):
    with conn(path) as connection:
        return connection.execute("SELECT * FROM scans WHERE id=?", (scan_id,)).fetchone()


def list_scans(label=None, input_type=None, search=None, limit=200, path=None):
    clauses, params = [], []
    if label in ("Safe", "Suspicious", "High-Risk", "Needs Review"):
        clauses.append("label=?"); params.append(label)
    if input_type in ("sms", "email", "url"):
        clauses.append("input_type=?"); params.append(input_type)
    if search:
        clauses.append("input_text LIKE ?"); params.append(f"%{search[:100]}%")
    query = "SELECT * FROM scans"
    if clauses:
        query += " WHERE " + " AND ".join(clauses)
    query += " ORDER BY id DESC LIMIT ?"
    params.append(max(1, min(int(limit), 1000)))
    with conn(path) as connection:
        return connection.execute(query, tuple(params)).fetchall()


def stats(path=None):
    with conn(path) as connection:
        rows = connection.execute("SELECT label, COUNT(*) n FROM scans GROUP BY label").fetchall()
        recent = connection.execute("SELECT * FROM scans ORDER BY id DESC LIMIT 6").fetchall()
        daily_rows = connection.execute(
            """SELECT substr(created_at,1,10) day, COUNT(*) total
               FROM scans GROUP BY substr(created_at,1,10)
               ORDER BY day DESC LIMIT 7"""
        ).fetchall()
        avg = connection.execute("SELECT AVG(risk_score) FROM scans").fetchone()[0]
    labels = ("Safe", "Suspicious", "High-Risk", "Needs Review")
    counts = {row["label"]: row["n"] for row in rows}
    total = sum(counts.values())
    daily = list(reversed([{"day": row["day"], "total": row["total"]} for row in daily_rows]))
    return {
        "total": total,
        "counts": {key: counts.get(key, 0) for key in labels},
        "high_share": round(100 * counts.get("High-Risk", 0) / total, 1) if total else 0,
        "average_risk": round(avg or 0, 1),
        "daily": daily,
        "recent": recent,
    }
