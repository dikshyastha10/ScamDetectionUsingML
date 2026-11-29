import sqlite3

from app import db


def test_old_database_schema_migrates_and_preserves_records(tmp_path):
    database = tmp_path / "old_scans.db"
    with sqlite3.connect(database) as connection:
        connection.execute("""CREATE TABLE scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL,
            input_type TEXT NOT NULL, input_text TEXT NOT NULL, sender TEXT,
            label TEXT NOT NULL, risk_score INTEGER NOT NULL, ml_prob REAL, reasons TEXT
        )""")
        connection.execute("""INSERT INTO scans
            (created_at,input_type,input_text,sender,label,risk_score,ml_prob,reasons)
            VALUES ('2026-01-01 10:00:00','sms','old message','', 'Safe', 2, 0.02, '[]')""")

    db.init_db(str(database))
    result = {
        "label": "Needs Review", "risk_score": 12, "ml_prob": 0.1,
        "reasons": ["Coverage note"], "category": "General",
        "language": "Nepali (Devanagari)", "components": {"ml": 0.1},
        "overrides": [], "coverage_note": "Review manually"
    }
    new_id = db.save_scan(result, "sms", "नेपाली सन्देश", "", str(database))

    old_row = db.get_scan(1, str(database))
    new_row = db.get_scan(new_id, str(database))
    assert old_row["input_text"] == "old message"
    assert old_row["language"] == "Unknown"
    assert new_row["label"] == "Needs Review"
    assert new_row["coverage_note"] == "Review manually"
    assert db.stats(str(database))["counts"]["Needs Review"] == 1
