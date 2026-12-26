import sqlite3
import random
import string
import time
import pandas as pd

DB = "data/rooms.db"


def _run(sql, params=()):
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    try:
        rows = c.execute(sql, params).fetchall()
        c.commit()
        return rows
    finally:
        c.close()


def init_db():
    c = sqlite3.connect(DB, timeout=10)
    try:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS rooms(code TEXT PRIMARY KEY, host TEXT, created REAL);
        CREATE TABLE IF NOT EXISTS members(code TEXT, name TEXT, joined REAL,
                                           PRIMARY KEY(code, name));
        CREATE TABLE IF NOT EXISTS rquestions(id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT, topic TEXT, question TEXT, reference TEXT, keywords TEXT, author TEXT);
        CREATE TABLE IF NOT EXISTS submissions(id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT, name TEXT, rqid INTEGER, answer TEXT, score REAL, ts REAL,
            UNIQUE(code, name, rqid));
        """)
        c.commit()
    finally:
        c.close()


def room_exists(code):
    return bool(_run("SELECT 1 FROM rooms WHERE code=?", (code.upper().strip(),)))


def create_room(host):
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
        if not room_exists(code):
            break
    _run("INSERT INTO rooms VALUES(?,?,?)", (code, host, time.time()))
    join_room(code, host)
    return code


def join_room(code, name):
    code = code.upper().strip()
    _run("INSERT OR IGNORE INTO members VALUES(?,?,?)", (code, name, time.time()))
    return code


def add_question(code, topic, question, reference, keywords, author):
    dup = _run("SELECT 1 FROM rquestions WHERE code=? AND question=?", (code, question))
    if dup:
        return False
    _run("INSERT INTO rquestions(code,topic,question,reference,keywords,author) "
         "VALUES(?,?,?,?,?,?)", (code, topic, question, reference, keywords, author))
    return True


def get_questions(code):
    return [dict(r) for r in
            _run("SELECT * FROM rquestions WHERE code=? ORDER BY id", (code,))]


def get_submission(code, name, rqid):
    rows = _run("SELECT * FROM submissions WHERE code=? AND name=? AND rqid=?",
                (code, name, rqid))
    return dict(rows[0]) if rows else None


def save_submission(code, name, rqid, answer, score):
    _run("INSERT OR IGNORE INTO submissions(code,name,rqid,answer,score,ts) "
         "VALUES(?,?,?,?,?,?)", (code, name, rqid, answer, score, time.time()))


def answers_for(code, rqid):
    return [dict(r) for r in _run(
        "SELECT name, answer, score FROM submissions WHERE code=? AND rqid=? "
        "ORDER BY score DESC", (code, rqid))]


def leaderboard(code):
    members = [r["name"] for r in _run("SELECT name FROM members WHERE code=?", (code,))]
    subs = pd.DataFrame([dict(r) for r in _run(
        "SELECT name, score FROM submissions WHERE code=?", (code,))])
    rows = []
    for m in members:
        if subs.empty or m not in set(subs["name"]):
            rows.append({"Name": m, "Answered": 0, "Average score": 0.0})
        else:
            s = subs[subs["name"] == m]["score"]
            rows.append({"Name": m, "Answered": int(len(s)),
                         "Average score": round(float(s.mean()), 2)})
    df = pd.DataFrame(rows, columns=["Name", "Answered", "Average score"])
    return df.sort_values(["Average score", "Answered"], ascending=False).reset_index(drop=True)