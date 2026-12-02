-- Signal Stack SQLite Schema

CREATE TABLE briefs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company_id TEXT NOT NULL,
        brief_data TEXT NOT NULL,
        week_label TEXT NOT NULL,
        generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE
    );

CREATE TABLE companies (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        website TEXT,
        industry TEXT,
        verified_facts TEXT,
        assumptions TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

CREATE TABLE interview_qa (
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

CREATE TABLE job_runs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        job_name TEXT NOT NULL,
        company_id TEXT,
        status TEXT NOT NULL,
        details TEXT,
        duration_sec REAL DEFAULT 0.0,
        executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

CREATE TABLE signals (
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

CREATE TABLE source_audit_logs (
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

CREATE TABLE sources (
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

CREATE INDEX idx_audit_company ON source_audit_logs(company_id, checked_at DESC);

CREATE INDEX idx_briefs_company ON briefs(company_id, generated_at DESC);

CREATE INDEX idx_interview_company ON interview_qa(company_id);

CREATE INDEX idx_signals_company ON signals(company_id, category, business_impact);

CREATE INDEX idx_sources_company ON sources(company_id, category);
