# Signal Stack — Verification & Test Evidence

This document records verified end-to-end execution results against every EDXSO Assignment 1 requirement.

## 1. Minimum Working Output Checklist

| Requirement | Target | Observed Result | Status |
| :--- | :--- | :--- | :--- |
| Primary Company Configured | MeetUniversity (`https://meetuniversity.com`) | `meetuniversity` (10 Q&As, 22 sources, 21 signals) | ✅ Verified |
| 2 Additional Companies (Different Industries) | 2 distinct industries | `zerodha` (FinTech: 10 Q&As, 19 sources, 20 signals) & `postman` (DevTools: 10 Q&As, 28 sources, 12 signals) | ✅ Verified |
| 10-Question Adaptive Interview | 10 pillars, non-repeating, editable, skippable | 10-pillar engine (`adaptive_interview.py`) with confidential skip & inline answer editing | ✅ Verified |
| 4 Signal Stack Categories | Customers, Competitors, Market, Internal | All 4 categories active across all 3 entities | ✅ Verified |
| Approved Sources for MeetUniversity | >= 20 sources | 22 tailored sources with explicit inclusion reasons | ✅ Verified |
| Competitor Profiles | 5–10 competitors | 7 competitors (LeapScholar, LeverageEdu, IDP Education, ApplyBoard, upGrad Abroad, Yocket, Edwise/KC Overseas) | ✅ Verified |
| Real Collected Signals | >= 30 signals total | **53 real signals** persisted in SQLite (`data/signal_stack.db`) | ✅ Verified |
| Verified Evidence Links | Every external signal traceable | Every external claim links directly to live RSS/Web/News URLs; zero fabricated links | ✅ Verified |
| Monday Morning Executive Briefs | 10-section brief per company | Generated & exported to [`sample_reports/MeetUniversity_Brief.md`](sample_reports/MeetUniversity_Brief.md), [`sample_reports/Zerodha_Brief.md`](sample_reports/Zerodha_Brief.md), [`sample_reports/Postman_Brief.md`](sample_reports/Postman_Brief.md) | ✅ Verified |
| Weekly Scheduler & Monthly Health Audit | Working cron + manual triggers | `APScheduler` (`weekly_monday_brief` Mon 08:00 + `monthly_source_health_audit` 1st 02:00) + UI settings | ✅ Verified |
| Internal Intelligence Uploads | CSV, Excel, PDF, TXT, JSON | All 5 formats + pasted notes supported in Tab 2 | ✅ Verified |

## 2. Visual Dashboard Evidence (Light Theme UI)

![Signal Stack Light Theme Executive Brief](docs/dashboard_preview.png)

## 3. Sample Outputs Generated via Live Crawl (`python seed_data.py --crawl-all`)

- **MeetUniversity (`sample_reports/MeetUniversity_Brief.md`)**: Grounded in live Canadian IRCC intake cap coverage, German AI/STEM surge news, Ambitio/Yocket/IDP competitor shifts, and internal CRM drop-off logs.
- **Zerodha (`sample_reports/Zerodha_Brief.md`)**: Grounded in SEBI regulatory updates, retail F&O churn reporting, Groww/Angel One/Dhan market share tracking, and Kite Connect trader logs.
- **Postman (`sample_reports/Postman_Brief.md`)**: Grounded in API marketplace consolidation, Bruno/Insomnia/SmartBear competitive moves, AI/MCP tool schema demand, and enterprise InfoSec data residency objections.
