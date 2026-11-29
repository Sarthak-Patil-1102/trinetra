"""Scan history — every Studio scan is saved to a small SQLite database.

Lets Studio show how a project's safety score changes over time
(e.g. 0/100 before fixes -> 90/100 after).
"""
import json
import os
import sqlite3
import time

from trinetra.studio.paths import STATE_DIR

DB_PATH = os.path.join(STATE_DIR, "history.db")


def _conn():
    os.makedirs(STATE_DIR, exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.execute(
        """CREATE TABLE IF NOT EXISTS scans(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               ts REAL, target TEXT, kind TEXT, score INTEGER,
               proven INTEGER, astras_run INTEGER, counts TEXT)"""
    )
    return c


def save_scan(target, kind, score, findings, astras_run):
    counts = {}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    with _conn() as c:  # commits on success
        c.execute(
            "INSERT INTO scans(ts, target, kind, score, proven, astras_run, counts) VALUES(?,?,?,?,?,?,?)",
            (time.time(), target, kind, score, len(findings), astras_run, json.dumps(counts)),
        )


def all_scans(limit=200):
    with _conn() as c:
        rows = c.execute(
            "SELECT id, ts, target, kind, score, proven, astras_run, counts FROM scans ORDER BY ts DESC LIMIT ?",
            (limit,),
        ).fetchall()
    keys = ("id", "ts", "target", "kind", "score", "proven", "astras_run", "counts")
    out = []
    for r in rows:
        d = dict(zip(keys, r))
        d["counts"] = json.loads(d["counts"] or "{}")
        out.append(d)
    return out


def clear():
    with _conn() as c:
        c.execute("DELETE FROM scans")
