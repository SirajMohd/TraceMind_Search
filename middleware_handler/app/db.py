import os
import sqlite3, uuid, json
from datetime import datetime
from typing import Optional

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "middleware.db")

def _conn():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    try:
        conn = _conn()
        cur = conn.cursor()
        cur.executescript("""
        CREATE TABLE IF NOT EXISTS mappings (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          incident_id TEXT NOT NULL UNIQUE,
          issue_key TEXT NOT NULL,
          correlation_id TEXT,
          status TEXT DEFAULT 'created',
          attempts INTEGER DEFAULT 0,
          last_error TEXT,
          elastic_meta TEXT,
          created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
          updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """)
        conn.commit()
    finally:
        if conn:
            conn.close()

def upsert_mapping(incident_id: str, issue_key: str) -> dict:
    conn = _conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute("""
    INSERT INTO mappings (incident_id, issue_key, status, created_at, updated_at)
    VALUES (?, ?, 'created', ?, ?)
    ON CONFLICT(incident_id) DO UPDATE SET
      issue_key = excluded.issue_key,
      updated_at = excluded.updated_at
    """, (incident_id, issue_key, now, now))
    conn.commit()
    cur.execute("SELECT * FROM mappings WHERE incident_id = ?", (incident_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row)

def mark_processing(incident_id: str):
    conn = _conn()
    cur = conn.cursor()
    cur.execute("UPDATE mappings SET status = 'processing' WHERE incident_id = ?", (incident_id,))
    conn.commit()
    conn.close()

def mark_sent(incident_id: str, elastic_meta: dict = None):
    conn = _conn()
    cur = conn.cursor()
    meta_json = json.dumps(elastic_meta or {})
    cur.execute("UPDATE mappings SET status = 'sent', elastic_meta = ? WHERE incident_id = ?", (meta_json, incident_id))
    conn.commit()
    conn.close()

def mark_failed(incident_id: str, error: str):
    conn = _conn()
    cur = conn.cursor()
    cur.execute("UPDATE mappings SET status = 'failed', last_error = ? WHERE incident_id = ?", (error, incident_id))
    conn.commit()
    conn.close()

def mark_no_logs(incident_id: str, info: str = None):
    conn = _conn()
    cur = conn.cursor()
    cur.execute("UPDATE mappings SET status = 'no_logs', last_error = ? WHERE incident_id = ?", (info, incident_id))
    conn.commit()
    conn.close()