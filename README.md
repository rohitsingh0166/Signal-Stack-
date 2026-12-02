# ⚡ Signal Stack: Company Intelligence & Executive Briefing Engine

**Signal Stack** is an end-to-end corporate intelligence and executive briefing platform built with **Streamlit**, **SQLite**, **Groq (`openai/gpt-oss-120b` / `openai/gpt-oss-20b`) + Gemini (`gemini-3-flash-preview`)**, **feedparser**, **duckduckgo-search**, **BeautifulSoup**, and **APScheduler**.

It transforms a company website and a 10-pillar adaptive founder interview into a tailored 20+ source monitoring perimeter, executes live multi-channel web crawling, separates verified empirical **Evidence** from strategic **Interpretation**, and synthesizes a 10-section **Monday Morning Intelligence Brief** ready for C-suite distribution.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Executive / Founder] --> B[Streamlit Dashboard - app.py]
    B --> C[Tab 1: Company Setup & 10-Pillar Interview<br/>company_researcher.py + adaptive_interview.py]
    B --> D[Tab 2: Signal Stack Explorer<br/>signal_stack.py]
    B --> E[Tab 3: Live Monitoring & Signal Feed<br/>crawler.py]
    B --> F[Tab 4: Monday Morning Executive Brief<br/>brief_generator.py]
    B --> G[Tab 5: Scheduler & Health Audit<br/>scheduler.py]

    C --> H[(SQLite WAL Database<br/>data/signal_stack.db)]
    D --> H
    E --> H
    F --> H
    G --> H

    G -- "Mon 08:00 AM Cron" --> E
    G -- "Monthly Audit Cron" --> D
```

---

## 📁 Project Structure

```
d:\edxso_signal\
├── app.py                      # Main Streamlit entrypoint (initializes SQLite & APScheduler)
├── database.py                 # SQLite WAL schema (7 tables) & CRUD service layer
├── company_researcher.py       # Website scraper (Requests + BS4) & LLM/rule synthesis
├── adaptive_interview.py       # 10-pillar non-repeating adaptive founder interview
├── signal_stack.py             # Dynamic 20+ source discovery, reassessment & internal logs
├── crawler.py                  # Live RSS (feedparser), DDGS, BS4 crawler & BM25/LLM ranker
├── brief_generator.py          # 10-section Monday Brief synthesis + Markdown & PDF export
├── scheduler.py                # Singleton APScheduler (Weekly Mon 08:00 AM & Monthly Audit)
├── seed_data.py                # Multi-industry seeder & live crawl CLI (--crawl-all)
├── llm_client.py               # Unified Groq + Gemini JSON LLM router with TPM guards
├── styles.py                   # Executive light theme CSS + render_html helper
├── schema.sql                  # Exported SQLite schema DDL (7 tables & indices)
├── render.yaml                 # Render.com deployment blueprint
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template (GROQ_API_KEY, GEMINI_API_KEY)
├── .streamlit/config.toml      # Streamlit light theme & minimal toolbar config
├── TECHNICAL_DOCS.md           # Detailed technical architecture, guardrails & free-tier costs
├── TEST_EVIDENCE.md            # Verified minimum targets, screenshots & outputs
├── docs/dashboard_preview.png  # Verified Light Theme UI screenshot
├── sample_reports/             # Pre-generated live-crawled 10-section Markdown reports
│   ├── MeetUniversity_Brief.md
│   ├── Zerodha_Brief.md
│   └── Postman_Brief.md
└── components/
    ├── sidebar.py              # Company switcher, DB telemetry & infrastructure status
    ├── tab_interview.py        # Tab 1 UI
    ├── tab_sources.py          # Tab 2 UI
    ├── tab_signals.py          # Tab 3 UI
    ├── tab_brief.py            # Tab 4 UI
    └── tab_audit.py            # Tab 5 UI
```

---

## 🚀 Exact Local Setup Steps

### 1. Clone / Navigate to Project Directory
```bash
cd d:\edxso_signal
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables (Optional for LLM Mode)
Copy `.env.example` to `.env` and add your free Groq API key (if omitted, all modules automatically run using deterministic rule-based and BM25 fallbacks):
```bash
copy .env.example .env
```
Inside `.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
SQLITE_DB_PATH=./data/signal_stack.db
```

### 4. Seed Multi-Industry Data & Run Live Crawl (Recommended)
Seed all 3 companies (*MeetUniversity*, *Zerodha*, *Postman*) into SQLite:
```bash
python seed_data.py
```
Or run live web crawls across all 3 industries and export complete Markdown briefs to `sample_reports/`:
```bash
python seed_data.py --crawl-all
```

### 5. Launch the Dashboard
```bash
streamlit run app.py
```
*(Or `python -m streamlit run app.py`)*

Open **`http://localhost:8501`** in your browser.

---

## ✅ Test Evidence Summary

- **Multi-Industry Seed & Live Crawl (`python seed_data.py --crawl-all`)**:
  - **MeetUniversity (EdTech/Study Abroad)**: `10` Q&As, `22` tailored sources, `3` internal logs → crawled `18` live items → `21` total signals in SQLite → exported [`sample_reports/MeetUniversity_Brief.md`](sample_reports/MeetUniversity_Brief.md).
  - **Zerodha (FinTech)**: `10` Q&As, `19` tailored sources, `3` internal logs → crawled `17` live items → `20` total signals in SQLite → exported [`sample_reports/Zerodha_Brief.md`](sample_reports/Zerodha_Brief.md).
  - **Postman (DevTools)**: `10` Q&As, `28` tailored sources, `3` internal logs → crawled `9` live items → `12` total signals in SQLite → exported [`sample_reports/Postman_Brief.md`](sample_reports/Postman_Brief.md).
  - **Total verified signals persisted across 3 industries**: `53` (see [`TEST_EVIDENCE.md`](TEST_EVIDENCE.md) for screenshot & full matrix).
- **Compliance & Guardrails**: `robots.txt` checking via `RobotFileParser`, zero fabricated URLs (URL sanitization against SQLite evidence), and interactive action tracking + briefing schedule settings.
- **Database, PDF & Scheduler Checks**: Verified SQLite CRUD across all 7 tables, `fpdf2` PDF generation, `APScheduler` weekly (`mon 08:00`) + monthly (`day 1 02:00`) job registration, and Light Theme Streamlit UI (`0` errors).

---

## 📋 Demo Walkthrough Checklist

1. **Sidebar Switcher**: Switch between **MeetUniversity (EdTech/Study Abroad)**, **Zerodha (FinTech)**, and **Postman (DevTools)** — verify completely distinct sources, signals, and briefs load per entity.
2. **Tab 1 — Company Setup & Adaptive Interview**: Enter a company name & URL, click **⚡ Start Company Setup** to scrape metadata and view *Verified Facts vs Inferred Hypotheses*, then answer or skip confidential interview probes.
3. **Tab 2 — Signal Stack Explorer**: Inspect the 4 category sub-tabs (*Customers*, *Competitors*, *Market*, *Internal Intelligence*), paste/upload internal CRM notes, or enter a business pivot in **🔄 Update Business Context & Reassess Stack** to observe automatic pruning & additions.
4. **Tab 3 — Live Monitoring & Signal Feed**: Click **🚀 Run Live Crawl Now** to watch the real-time progress bar scrape live RSS/Search/Web endpoints and render ranked signals with **Verified Evidence** vs **Strategic Interpretation**.
5. **Tab 4 — Monday Morning Executive Brief**: Review all 10 C-suite sections, inspect the clickable **Verified Source Appendix**, compare archived briefs via the dropdown, and download **`.md`** or **`.pdf`**.
6. **Tab 5 — Scheduler & Health Audit**: Inspect live `APScheduler` job schedules, click **🛡️ Run Source Health Audit Now** or **🚀 Run Weekly Pipeline Now**, and view real endpoint diagnostics and `job_runs` history.
