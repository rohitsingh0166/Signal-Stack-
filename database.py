"""
Backend Database Layer for Signal Stack: Company Intelligence & Executive Briefing Engine.
Implemented with SQLite and Python standard library (sqlite3).

Schema:
1. companies
2. interview_qa
3. sources
4. signals
5. briefs
"""

import sqlite3
import json
import os
import re
from datetime import datetime
from typing import List, Dict, Optional, Any

# Resolve database file location
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(os.path.dirname(__file__), "data", "signal_stack.db"))


def get_connection() -> sqlite3.Connection:
    """Creates a thread-safe connection to the SQLite database with WAL mode enabled."""
    db_dir = os.path.dirname(DB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)

    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def init_db(seed: bool = True) -> None:
    """Initializes tables, indices, and optional seed data."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. companies table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        website TEXT,
        industry TEXT,
        verified_facts TEXT,
        assumptions TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. interview_qa table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS interview_qa (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT NOT NULL,
        question_number INTEGER NOT NULL,
        question TEXT NOT NULL,
        answer TEXT,
        category TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
        UNIQUE (company_id, question_number)
    );
    """)

    # 3. sources table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sources (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT NOT NULL,
        category TEXT NOT NULL CHECK (category IN ('Customers', 'Competitors', 'Market', 'Internal', 'Internal Intelligence')),
        name TEXT NOT NULL,
        url TEXT NOT NULL,
        source_type TEXT NOT NULL,
        inclusion_reason TEXT,
        health_status TEXT DEFAULT 'Active' CHECK (health_status IN ('Active', 'Degraded', 'Offline')),
        last_checked TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
    );
    """)

    # 4. signals table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS signals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT NOT NULL,
        source_id INTEGER,
        category TEXT NOT NULL,
        title TEXT NOT NULL,
        summary TEXT,
        evidence_quote TEXT,
        evidence_url TEXT,
        business_impact TEXT DEFAULT 'Medium' CHECK (business_impact IN ('High', 'Medium', 'Low')),
        relevance_score REAL DEFAULT 0.85,
        discovered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
        FOREIGN KEY (source_id) REFERENCES sources(id) ON DELETE SET NULL
    );
    """)

    # 5. briefs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS briefs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT NOT NULL,
        brief_data TEXT NOT NULL,
        week_label TEXT NOT NULL,
        generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
    );
    """)

    # 6. source_audit_logs table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS source_audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT NOT NULL,
        source_id INTEGER,
        source_name TEXT,
        health_status TEXT,
        latency_ms INTEGER DEFAULT 0,
        items_fetched INTEGER DEFAULT 0,
        error_message TEXT,
        checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
    );
    """)

    # 7. job_runs table (scheduler execution history)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS job_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_name TEXT NOT NULL,
        company_id TEXT,
        status TEXT NOT NULL,
        details TEXT,
        duration_sec REAL DEFAULT 0.0,
        executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Indices for high-frequency queries
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_interview_company ON interview_qa(company_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_sources_company ON sources(company_id, category);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_signals_company ON signals(company_id, category, business_impact);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_briefs_company ON briefs(company_id, generated_at DESC);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_audit_company ON source_audit_logs(company_id, checked_at DESC);")

    conn.commit()

    if seed:
        _seed_initial_data(conn)

    # Normalize any legacy 0-1 relevance scores to 0.0-10.0 scale
    cursor.execute("UPDATE signals SET relevance_score = ROUND(relevance_score * 10.0, 2) WHERE relevance_score > 0.0 AND relevance_score <= 1.0;")
    conn.commit()
    conn.close()


def _slugify(text: str) -> str:
    """Generates a clean alphanumeric slug for company id."""
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '-', text).strip('-')
    return text or "company"


def _seed_initial_data(conn: sqlite3.Connection) -> None:
    """Seeds baseline companies, sources, and signals if database is currently empty."""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM companies;")
    if cursor.fetchone()[0] > 0:
        return  # Already seeded

    from mock_data import COMPANIES, INTERVIEW_QUESTIONS, SOURCES_DATA, LIVE_SIGNALS, EXECUTIVE_BRIEF

    # 1. Seed Companies
    for label, info in COMPANIES.items():
        comp_id = _slugify(info["name"])
        # For MeetUniversity, seed initial verified facts & assumptions
        v_facts = []
        assump = []
        if comp_id == "meetuniversity":
            v_facts = list(INTERVIEW_QUESTIONS[0]["facts"]) + list(INTERVIEW_QUESTIONS[1]["facts"]) + list(INTERVIEW_QUESTIONS[2]["facts"])
            assump = list(INTERVIEW_QUESTIONS[0]["assumptions"]) + list(INTERVIEW_QUESTIONS[1]["assumptions"]) + list(INTERVIEW_QUESTIONS[2]["assumptions"])

        cursor.execute("""
            INSERT OR IGNORE INTO companies (id, name, website, industry, verified_facts, assumptions)
            VALUES (?, ?, ?, ?, ?, ?);
        """, (
            comp_id,
            label,  # Use label for clean display switcher (e.g. "MeetUniversity (EdTech/Study Abroad)")
            info.get("website", ""),
            info.get("industry", ""),
            json.dumps(v_facts),
            json.dumps(assump)
        ))

    # 2. Seed Interview Q&A for MeetUniversity (first 3 questions answered)
    meet_id = "meetuniversity"
    for q in INTERVIEW_QUESTIONS[:3]:
        cursor.execute("""
            INSERT OR IGNORE INTO interview_qa (company_id, question_number, question, answer, category)
            VALUES (?, ?, ?, ?, ?);
        """, (
            meet_id,
            q["id"],
            q["question"],
            q["sample_answer"],
            q["category"]
        ))

    # 3. Seed Sources for MeetUniversity (24 sources)
    for src in SOURCES_DATA:
        # Normalize category
        cat = src["category"]
        cursor.execute("""
            INSERT INTO sources (company_id, category, name, url, source_type, inclusion_reason, health_status)
            VALUES (?, ?, ?, ?, ?, ?, ?);
        """, (
            meet_id,
            cat,
            src["name"],
            src["url"],
            src.get("type", "Web"),
            src.get("reason", "Strategic signal source"),
            src.get("status", "Active")
        ))

    # 4. Seed Live Signals for MeetUniversity
    for sig in LIVE_SIGNALS:
        cursor.execute("""
            INSERT INTO signals (company_id, source_id, category, title, summary, evidence_quote, evidence_url, business_impact, relevance_score)
            VALUES (?, NULL, ?, ?, ?, ?, ?, ?, ?);
        """, (
            meet_id,
            sig["category"],
            sig["title"],
            sig.get("recommended_action", ""),
            sig.get("evidence_quote", ""),
            sig.get("source_url", ""),
            sig.get("business_impact", "Medium"),
            9.2 if sig.get("business_impact") == "High" else 7.8
        ))

    # 5. Seed Latest Brief for MeetUniversity
    cursor.execute("""
        INSERT INTO briefs (company_id, brief_data, week_label)
        VALUES (?, ?, ?);
    """, (
        meet_id,
        json.dumps(EXECUTIVE_BRIEF),
        "Week 23, 2026"
    ))

    conn.commit()


# ==============================================================================
# CRUD & SERVICE FUNCTIONS
# ==============================================================================

def save_company(
    name: str,
    website: str,
    industry: str,
    verified_facts: Optional[List[str]] = None,
    assumptions: Optional[List[str]] = None,
    company_id: Optional[str] = None
) -> str:
    """Creates or updates a company entity in SQLite."""
    conn = get_connection()
    cursor = conn.cursor()

    if not company_id:
        company_id = _slugify(name.split("(")[0].strip())

    v_json = json.dumps(verified_facts if verified_facts is not None else [])
    a_json = json.dumps(assumptions if assumptions is not None else [])

    cursor.execute("""
        INSERT INTO companies (id, name, website, industry, verified_facts, assumptions)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            name = excluded.name,
            website = excluded.website,
            industry = excluded.industry,
            verified_facts = excluded.verified_facts,
            assumptions = excluded.assumptions;
    """, (company_id, name, website, industry, v_json, a_json))

    conn.commit()
    conn.close()
    return company_id


def get_company(company_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves a single company record by ID with JSON fields deserialized."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM companies WHERE id = ?;", (company_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    data = dict(row)
    data["verified_facts"] = json.loads(data["verified_facts"]) if data.get("verified_facts") else []
    data["assumptions"] = json.loads(data["assumptions"]) if data.get("assumptions") else []
    return data


def list_all_companies() -> List[Dict[str, Any]]:
    """Returns a list of all onboarded companies."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM companies ORDER BY created_at ASC;")
    rows = cursor.fetchall()
    conn.close()

    results = []
    for r in rows:
        d = dict(r)
        d["verified_facts"] = json.loads(d["verified_facts"]) if d.get("verified_facts") else []
        d["assumptions"] = json.loads(d["assumptions"]) if d.get("assumptions") else []
        results.append(d)
    return results


def save_interview_answer(
    company_id: str,
    q_num: int,
    question: str,
    answer: str,
    category: str
) -> None:
    """Inserts or updates a question-answer pair for an adaptive interview."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO interview_qa (company_id, question_number, question, answer, category)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(company_id, question_number) DO UPDATE SET
            question = excluded.question,
            answer = excluded.answer,
            category = excluded.category,
            created_at = CURRENT_TIMESTAMP;
    """, (company_id, q_num, question, answer, category))
    conn.commit()
    conn.close()


def get_interview_history(company_id: str) -> List[Dict[str, Any]]:
    """Retrieves all answered interview questions for a company ordered by question number."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM interview_qa
        WHERE company_id = ?
        ORDER BY question_number ASC;
    """, (company_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_source(
    company_id: str,
    category: str,
    name: str,
    url: str,
    source_type: str,
    inclusion_reason: str,
    health_status: str = "Active"
) -> int:
    """Adds a new intelligence source to the company's signal stack."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sources (company_id, category, name, url, source_type, inclusion_reason, health_status)
        VALUES (?, ?, ?, ?, ?, ?, ?);
    """, (company_id, category, name, url, source_type, inclusion_reason, health_status))
    source_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return source_id


def get_sources_by_company(
    company_id: str,
    category: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieves all sources registered for a company, optionally filtered by category."""
    conn = get_connection()
    cursor = conn.cursor()
    if category and category != "All Categories":
        if category in ("Internal", "Internal Intelligence"):
            cursor.execute("""
                SELECT * FROM sources
                WHERE company_id = ? AND category IN ('Internal', 'Internal Intelligence')
                ORDER BY id DESC;
            """, (company_id,))
        else:
            cursor.execute("""
                SELECT * FROM sources
                WHERE company_id = ? AND category = ?
                ORDER BY id DESC;
            """, (company_id, category))
    else:
        cursor.execute("""
            SELECT * FROM sources
            WHERE company_id = ?
            ORDER BY id ASC;
        """, (company_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def delete_source(source_id: int) -> bool:
    """Deletes a single intelligence source by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sources WHERE id = ?;", (source_id,))
    deleted = cursor.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def delete_sources_by_company(company_id: str) -> int:
    """Deletes all sources for a company (used when rebuilding a signal stack)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sources WHERE company_id = ?;", (company_id,))
    count = cursor.rowcount
    conn.commit()
    conn.close()
    return count


def update_source_health(source_id: int, health_status: str) -> None:
    """Updates a source's health_status and last_checked timestamp."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE sources
        SET health_status = ?, last_checked = CURRENT_TIMESTAMP
        WHERE id = ?;
    """, (health_status, source_id))
    conn.commit()
    conn.close()


def log_source_audit(
    company_id: str,
    source_id: Optional[int],
    source_name: str,
    health_status: str,
    latency_ms: int = 0,
    items_fetched: int = 0,
    error_message: str = ""
) -> int:
    """Logs a crawl diagnostic record into source_audit_logs."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO source_audit_logs (company_id, source_id, source_name, health_status, latency_ms, items_fetched, error_message)
        VALUES (?, ?, ?, ?, ?, ?, ?);
    """, (company_id, source_id, source_name, health_status, latency_ms, items_fetched, error_message))
    log_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return log_id


def get_source_audit_logs(company_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Retrieves recent source audit logs for a company."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM source_audit_logs
        WHERE company_id = ?
        ORDER BY checked_at DESC, id DESC
        LIMIT ?;
    """, (company_id, limit))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def signal_exists(company_id: str, evidence_url: str, title: str) -> bool:
    """Checks whether a signal with the same URL or title already exists for deduplication."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 1 FROM signals
        WHERE company_id = ? AND (
            (evidence_url != '' AND evidence_url = ?)
            OR LOWER(title) = LOWER(?)
        )
        LIMIT 1;
    """, (company_id, evidence_url or "", title or ""))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def save_signal(
    company_id: str,
    source_id: Optional[int],
    category: str,
    title: str,
    summary: str,
    evidence_quote: str,
    evidence_url: str,
    business_impact: str = "Medium",
    relevance_score: float = 7.5
) -> int:
    """Persists a new discovered intelligence signal."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO signals (company_id, source_id, category, title, summary, evidence_quote, evidence_url, business_impact, relevance_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, (company_id, source_id, category, title, summary, evidence_quote, evidence_url, business_impact, relevance_score))
    sig_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return sig_id


def get_signals_by_company(
    company_id: str,
    category: Optional[str] = None,
    min_impact: Optional[str] = None,
    sort_by: str = "relevance"
) -> List[Dict[str, Any]]:
    """Retrieves signals for a company ordered by relevance/impact or discovery timestamp."""
    conn = get_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM signals WHERE company_id = ?"
    params: List[Any] = [company_id]

    if category and category != "All Categories":
        if category in ("Internal", "Internal Intelligence"):
            query += " AND category IN ('Internal', 'Internal Intelligence')"
        else:
            query += " AND category = ?"
            params.append(category)

    if min_impact and min_impact != "All Impacts":
        query += " AND business_impact = ?"
        params.append(min_impact)

    if sort_by == "relevance":
        query += """
            ORDER BY
                CASE business_impact WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END ASC,
                relevance_score DESC,
                discovered_at DESC,
                id DESC;
        """
    else:
        query += " ORDER BY discovered_at DESC, id DESC;"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_brief(
    company_id: str,
    brief_data: Dict[str, Any],
    week_label: str
) -> int:
    """Serializes and saves a Monday morning executive brief."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO briefs (company_id, brief_data, week_label)
        VALUES (?, ?, ?);
    """, (company_id, json.dumps(brief_data), week_label))
    brief_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return brief_id


def update_brief_data(brief_id: int, brief_data: Dict[str, Any]) -> None:
    """Updates an existing saved brief JSON in SQLite (e.g., for action tracking status)."""
    conn = get_connection()
    conn.execute("UPDATE briefs SET brief_data = ? WHERE id = ?;", (json.dumps(brief_data), brief_id))
    conn.commit()
    conn.close()


def get_latest_brief(company_id: str) -> Optional[Dict[str, Any]]:
    """Retrieves and deserializes the latest executive brief for the company."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM briefs
        WHERE company_id = ?
        ORDER BY generated_at DESC, id DESC
        LIMIT 1;
    """, (company_id,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    res = dict(row)
    res["brief_data"] = json.loads(res["brief_data"]) if res.get("brief_data") else {}
    return res


def get_briefs_by_company(company_id: str) -> List[Dict[str, Any]]:
    """Returns all historical briefs for a company ordered newest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, company_id, week_label, generated_at, brief_data FROM briefs
        WHERE company_id = ?
        ORDER BY generated_at DESC, id DESC;
    """, (company_id,))
    rows = cursor.fetchall()
    conn.close()

    results = []
    for r in rows:
        d = dict(r)
        d["brief_data"] = json.loads(d["brief_data"]) if d.get("brief_data") else {}
        results.append(d)
    return results


def get_brief_by_id(brief_id: int) -> Optional[Dict[str, Any]]:
    """Retrieves a specific brief record by primary key ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM briefs WHERE id = ?;", (brief_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["brief_data"] = json.loads(d["brief_data"]) if d.get("brief_data") else {}
    return d


def log_job_run(
    job_name: str,
    status: str,
    details: str = "",
    duration_sec: float = 0.0,
    company_id: Optional[str] = None
) -> int:
    """Logs a scheduler execution run (weekly brief or monthly health audit)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO job_runs (job_name, company_id, status, details, duration_sec)
        VALUES (?, ?, ?, ?, ?);
    """, (job_name, company_id, status, details, duration_sec))
    run_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return run_id


def get_job_runs(limit: int = 20) -> List[Dict[str, Any]]:
    """Returns recent scheduler job execution runs."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM job_runs
        ORDER BY executed_at DESC, id DESC
        LIMIT ?;
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]
