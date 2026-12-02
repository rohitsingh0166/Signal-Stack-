# Signal Stack — Technical Architecture & Engineering Documentation

## 1. System Architecture

**Signal Stack** is a modular, SQLite-backed corporate intelligence engine built in Python and Streamlit. It transforms company onboarding and a 10-pillar adaptive founder interview into a tailored multi-channel signal perimeter, executes live web crawling, separates empirical evidence from strategic interpretation, and compiles a 10-section C-Suite Monday Morning Executive Brief on an automated weekly schedule.

```mermaid
flowchart LR
    U[Founder / Executive] --> UI[Streamlit Dashboard<br/>app.py & components/]
    UI --> CR[company_researcher.py<br/>Requests + BS4 + LLM]
    UI --> AI[adaptive_interview.py<br/>10-Pillar Engine]
    CR --> DB[(SQLite WAL DB<br/>data/signal_stack.db)]
    AI --> DB
    DB --> SS[signal_stack.py<br/>Source Discovery & Reassessment]
    SS --> DB
    DB --> CW[crawler.py<br/>feedparser + DDGS + BS4]
    CW --> RK[Signal Ranker<br/>Groq LLM / BM25 Fallback]
    RK --> DB
    DB --> BG[brief_generator.py<br/>10-Section Synthesis + MD/PDF]
    SC[scheduler.py<br/>APScheduler Mon 08:00 & Monthly Audit] --> CW
    SC --> BG
    SC --> DB
```

---

## 2. Intelligent Source Discovery & Context Reassessment

- **Dynamic Domain Synthesis (`signal_stack.py`)**: Rather than sharing static source lists across companies, `build_signal_stack()` combines website research (`verified_facts`, `assumptions`, `industry`) with the 10-question interview profile to construct **20–24 tailored sources** across four mandatory pillars:
  1. **Customers**: Community forums, Q&A hubs, and review channels (`Reddit`, `Shiksha`, `Yocket`, `TradingQnA`, `Hacker News`, `G2`).
  2. **Competitors**: 5–8 domain-specific direct rivals and substitutes tracked via news RSS and product pages (e.g., *LeapScholar/LeverageEdu/IDP* for EdTech vs *Groww/Angel One/Dhan* for FinTech vs *Bruno/Insomnia/SwaggerHub* for DevTools).
  3. **Market**: Statutory and regulatory feeds (e.g., *UK Home Office/IRCC/DAAD* vs *SEBI/RBI/NSE* vs *OWASP/OpenAPI/CNCF*).
  4. **Internal Intelligence**: Structured `Internal_Log` pipelines ingesting CRM lost-deal logs, sales call objections, and support escalations via CSV/JSON upload or text paste.
- **Pivot Reassessment (`reassess_signal_stack`)**: When leadership updates business priorities, the engine evaluates existing sources against the updated strategic directive, prunes misaligned sources from SQLite (preserving internal logs), adds targeted RSS/Search feeds for the new focus, and outputs a transparent diff with justification.

---

## 3. Crawling & Access Respect (`crawler.py`)

`crawl_sources()` executes polite, fault-tolerant live ingestion across all active sources in SQLite:
- **RSS / Atom (`feedparser`)**: Fetches Google News RSS (`news.google.com/rss/search?q=...`) and publisher feeds via `requests.get(..., timeout=8)` with an explicit `SignalStackBot/2.0` User-Agent header before parsing.
- **Search (`duckduckgo-search`)**: Executes `DDGS().news()` and `DDGS().text()` for community discussions and competitor news, automatically falling back to Google News RSS if DuckDuckGo returns rate-limit errors or zero results.
- **Direct Web (`requests` + `BeautifulSoup`)**: Extracts `<title>`, `<meta name="description">`, `<h1>`/`<h2>` headings, and visible `<p>` excerpts.
- **Access & Health Auditing**: HTTP `403`/`429` or timeouts are never bypassed; sources are flagged as `Degraded` or `Offline` in the `sources` table, and latency/yield diagnostics are recorded in `source_audit_logs`.

---

## 4. Signal Ranking & Evidence Separation

`analyze_and_rank_signals()` processes raw crawled items through two stages:
1. **Deduplication**: Checks both batch-level uniqueness and SQLite `signal_exists()` against `evidence_url` and normalized `title`.
2. **Evidence vs. Interpretation Scoring**:
   - **Evidence (`evidence_quote` + `evidence_url`)**: Strictly preserves the verbatim excerpt and verified URL extracted from the fetched page/feed.
   - **Interpretation (`summary`)**: Explains strategic relevance to the company's interview priorities.
   - **Scoring**: Uses `llm_client.py` (Groq `openai/gpt-oss-120b`/`20b` or Gemini `gemini-3-flash-preview`) when API keys are configured, or a deterministic BM25 + urgency-keyword scorer (`_bm25_keyword_score`) when offline/rate-limited, assigning `business_impact` (`High`, `Medium`, `Low`) and `relevance_score` (`0.0`–`10.0`).

---

## 5. AI Analysis & Hallucination Guardrails

- **Strict Grounding Policy**: Every LLM synthesis step (`research_company`, `generate_next_question`, `analyze_and_rank_signals`, `generate_monday_brief`) receives structured JSON context strictly sourced from scraped metadata or SQLite records.
- **URL Sanitization Guardrail**: `brief_generator.py` constructs an `allowed_urls` set from actual SQLite signals before invoking Groq. Any URL returned by the LLM that is not present in `allowed_urls` is stripped/replaced, ensuring zero fabricated citations.
- **Section 10 Source Appendix Integrity**: `_build_source_appendix()` builds the citation table directly from SQLite `signals` and `sources` rows—never from LLM memory.
- **Deterministic Offline Resilience**: Every AI-assisted module includes a deterministic rule-based or BM25 fallback so the platform remains 100% functional without external LLM connectivity.

---

## 6. Weekly Scheduling & Source-Health Audits (`scheduler.py`)

- **Singleton Thread Safety**: `APScheduler` (`BackgroundScheduler`, timezone `Asia/Kolkata`) is wrapped in Streamlit's `@st.cache_resource` so script reruns never spawn duplicate background threads.
- **Weekly Automated Brief Job (`0 8 * * 1` — Mondays 08:00 AM)**: Chains `crawl_sources()` → `analyze_and_rank_signals()` → `generate_monday_brief()` across configured entities and logs execution metrics to `job_runs`.
- **Monthly Source-Health Audit Job (`0 2 1 * *` — 1st of Month 02:00 AM)**: Verifies HTTP status codes, response latency, and signal yield across every source, updating `sources.health_status` and `source_audit_logs`.
- **On-Demand Triggers**: Both jobs can be triggered immediately from Tab 5 for live testing and demonstration.

---

## 7. Free-Tier Cost & Resource Statement

Signal Stack is engineered to run at **$0.00 / month infrastructure cost** using 100% free and open-source software and zero-cost API tiers:

| Component | Tool / Service | Cost | Free-Tier Constraints & Mitigations |
| :--- | :--- | :--- | :--- |
| **Frontend & UI** | Streamlit (Open Source) | \$0 | Local or Streamlit Community Cloud hosting. |
| **Database** | Python `sqlite3` (WAL Mode) | \$0 | Embedded local storage (`data/signal_stack.db`); zero DB hosting fees. |
| **Search & RSS** | `feedparser` + `duckduckgo-search` + `BeautifulSoup` | \$0 | Subject to DDGS/site rate limits; mitigated via polite timeouts, `max_per_source` caps, and Google News RSS fallback. |
| **LLM Inference** | Groq Free Tier (`gpt-oss-120b`/`20b`) + Gemini Free Tier | \$0 | Free tier enforces TPM/OTPM ceilings (~8,000 TPM on `gpt-oss-120b`). Mitigated via `llm_client.py` token-budget routing, Gemini fallback, and deterministic BM25/rule-based fallback. |
| **Scheduling & PDF** | `APScheduler` + `fpdf2` | \$0 | In-process cron execution & local PDF rendering without external SaaS workers. |
