import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "jobs.db")


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS jobs (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            title           TEXT,
            company         TEXT,
            location        TEXT,
            url             TEXT UNIQUE,
            source          TEXT,
            description     TEXT,
            match_score     REAL,
            score_aiml      REAL,
            score_da        REAL,
            resume_version  TEXT,
            h1b_confirmed   INTEGER DEFAULT 0,
            emailed         INTEGER DEFAULT 0,
            found_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS contacts (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id      INTEGER REFERENCES jobs(id),
            name        TEXT,
            title       TEXT,
            email       TEXT,
            linkedin    TEXT,
            source      TEXT
        );

        CREATE TABLE IF NOT EXISTS email_log (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            sent_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            job_count   INTEGER,
            status      TEXT
        );
    """)
    conn.commit()
    conn.close()
    print("[DB] Initialized.")


def insert_job(title, company, location, url, source, description, match_score, h1b,
               resume_version="", score_aiml=0.0, score_da=0.0):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT OR IGNORE INTO jobs (title, company, location, url, source, description,
                match_score, score_aiml, score_da, h1b_confirmed, resume_version)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (title, company, location, url, source, description,
              match_score, score_aiml, score_da, int(h1b), resume_version))
        conn.commit()
        return c.lastrowid
    except Exception as e:
        print(f"[DB] insert_job error: {e}")
        return None
    finally:
        conn.close()


def insert_contact(job_id, name, title, email, linkedin, source):
    conn = get_conn()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO contacts (job_id, name, title, email, linkedin, source)
            VALUES (?,?,?,?,?,?)
        """, (job_id, name, title, email, linkedin, source))
        conn.commit()
    except Exception as e:
        print(f"[DB] insert_contact error: {e}")
    finally:
        conn.close()


def get_unnotified_jobs(limit=50):
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT id, title, company, location, url, match_score, h1b_confirmed,
               resume_version, source, score_aiml, score_da
        FROM jobs WHERE emailed = 0
        ORDER BY match_score DESC LIMIT ?
    """, (limit,))
    rows = c.fetchall()
    conn.close()
    return rows


def get_contacts_for_job(job_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT name, title, email, linkedin FROM contacts WHERE job_id=?", (job_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def mark_emailed(job_ids):
    conn = get_conn()
    c = conn.cursor()
    c.executemany("UPDATE jobs SET emailed=1 WHERE id=?", [(jid,) for jid in job_ids])
    conn.commit()
    conn.close()
