"""
Multi-Industry Seed & Live Demonstration Script for Signal Stack.
Populates SQLite with 3 distinct companies from completely different verticals:
1. MeetUniversity (EdTech / Study Abroad)
2. Zerodha (FinTech / Retail Brokerage)
3. Postman (Developer Tools / API Platform)

CLI Usage:
    python seed_data.py               # Seeds 3 companies, 10-Q interviews, 20+ sources each, and internal logs
    python seed_data.py --crawl-all   # Also runs live crawls across all 3 companies & exports sample_reports/*.md
"""

import os
import sys
import argparse
from typing import Dict, List, Any
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

import database
import signal_stack
import adaptive_interview
import crawler
import brief_generator
from adaptive_interview import BASELINE_INTERVIEW_QA as INTERVIEW_QUESTIONS


ZERODHA_QA = [
    (1, "Primary Business Lines & Revenue Models", "What are your primary revenue streams today?", "Flat Rs 20 per executed order for F&O and intraday equities, zero brokerage on equity delivery, plus float interest on client margins and Rainmatter investments."),
    (2, "Highest-Value Customer Segments", "Which specific customer demographic generates 80% of your lifetime value?", "Active Indian retail options & intraday traders (24-40 yrs) in Tier-1/2 cities and algorithmic/API traders using Kite Connect."),
    (3, "Unmet Customer Needs & Objections", "What is the #1 recurring objection or unmet need among active traders?", "Zero-downtime execution during expiry volatility spikes, seamless margin pledging, and clear tax/P&L reporting via Console."),
    (4, "Value Proposition vs Substitutes", "Why do traders choose Zerodha over legacy bank brokers or newer mobile apps?", "Ultra-clean no-spam UX (Kite), zero forced advisory calls, institutional-grade reliability, and educational trust built via Varsity."),
    (5, "Direct & Indirect Competitors", "Who are the top competitors bidding aggressively for your market share?", "Groww (leading in total active clients via mutual fund funnel), Angel One (aggressive MTF & super-app), Dhan (power F&O features), and Upstox."),
    (6, "Regulatory & Policy Exposure", "What is your direct revenue vulnerability to regulatory directives?", "High sensitivity to SEBI weekly index option expiry curbs, increased lot sizes, true-to-label exchange fee pass-through mandates, and STT hikes."),
    (7, "Material Business Threats", "What existential macro risk could impact your unit economics?", "A severe SEBI restriction on retail F&O participation or prolonged retail bear market reducing daily turnover by 40%+."),
    (8, "6-12 Month Strategic Growth Priorities", "What are your top 2 strategic growth initiatives over the next 6-12 months?", "Scaling Zerodha Fund House passive index ETFs/mutual funds and expanding Margin Trading Facility (MTF) & LAS credit offerings."),
    (9, "Internal Conversion & Funnel Friction", "Where does friction occur inside onboarding or trader retention?", "Dormant demat accounts opened during bull runs that never fund accounts, plus support spikes on expiry days when exchange/clearing latencies occur."),
    (10, "Core Executive Decisions & Briefing Needs", "What weekly decisions must your Monday briefing directly inform?", "SEBI circular compliance readiness, competitor MTF pricing parity, Kite latency alerts, and passive AMC inflow momentum."),
]

POSTMAN_QA = [
    (1, "Primary Business Lines & Revenue Models", "What are your primary revenue streams today?", "PLG self-serve SaaS seat subscriptions (Basic/Professional) and high-ACV Enterprise workspace governance contracts."),
    (2, "Highest-Value Customer Segments", "Which specific customer demographic generates 80% of your lifetime value?", "Mid-market and Fortune 500 platform engineering, API security, and enterprise developer teams standardizing API lifecycles."),
    (3, "Unmet Customer Needs & Objections", "What is the #1 recurring objection or enterprise buyer friction?", "Developer pushback against mandatory cloud workspace sign-ins for local collections, and CFO scrutiny on per-seat SaaS expansion."),
    (4, "Value Proposition vs Substitutes", "Why do engineering teams choose Postman over lightweight IDE tools?", "Unified end-to-end API collaboration, automated mock servers, CI/CD Newman runners, enterprise RBAC, and the 100k+ Public API Network."),
    (5, "Direct & Indirect Competitors", "Who are the top direct and indirect competitors?", "Bruno (Git-first offline open-source client), Kong Insomnia, Hoppscotch, SmartBear SwaggerHub, Apidog, and VS Code Thunder Client."),
    (6, "Regulatory & Policy Exposure", "What compliance or data sovereignty trends impact enterprise deals?", "SOC2, HIPAA, GDPR data residency requirements, and OWASP API Security Top 10 audit compliance."),
    (7, "Material Business Threats", "What macro shift could erode per-seat developer licensing?", "Mass enterprise migration to local/Git-stored open-source API clients (like Bruno) or AI coding agents calling APIs directly without human GUI clients."),
    (8, "6-12 Month Strategic Growth Priorities", "What are your top 2 strategic growth priorities over the next year?", "Becoming the standard registry & testing hub for AI Agent Tool/MCP schemas and accelerating Enterprise API Governance adoption."),
    (9, "Internal Conversion & Funnel Friction", "Where does friction occur inside PLG-to-Enterprise conversion?", "Shadow-IT free teams exceeding workspace collaboration limits without clear procurement pathways to Enterprise security features."),
    (10, "Core Executive Decisions & Briefing Needs", "What weekly decisions must your Monday briefing directly inform?", "Open-source competitor feature velocity, Hacker News developer sentiment shifts, AI/MCP API standard adoption, and enterprise security buyer triggers."),
]

COMPANIES_SEED: List[Dict[str, Any]] = [
    {
        "id": "meetuniversity",
        "name": "MeetUniversity (EdTech/Study Abroad)",
        "website": "https://meetuniversity.com",
        "industry": "EdTech / Global Study Abroad AI Advisory",
        "verified_facts": [
            "Digital study-abroad advisory connecting Tier-2/3 Indian students with 320+ partner universities.",
            "Core destinations: USA (42%), UK (28%), Germany (18%), Canada/Australia (12%).",
            "Revenue mix: University commission payouts (62%) + high-margin education loan/forex ancillaries (28%).",
            "Campus ambassador presence across 85 Indian engineering colleges driving 45% of enrollments."
        ],
        "assumptions": [
            "Assumes UK Graduate Route and US STEM OPT post-study work visas remain intact.",
            "Assumes German zero-tuition STEM Masters demand continues offsetting Canadian IRCC cap declines.",
            "Assumes instant NBFC loan pre-approval APIs will recover 42% post-offer drop-offs."
        ],
        "qa": [(q["id"], q["category"], q["question"], q["sample_answer"]) for q in INTERVIEW_QUESTIONS],
        "internal_notes": [
            {
                "title": "CRM Lost Deals: 42% Funnel Drop Between Offer Letter & Visa Filing",
                "text": "78 counselor calls this week show Tier-2 parents refusing collateralized loans above INR 40L at 11.5% floating rates; 31 families paused US F-1 visa prep awaiting unsecured NBFC sanctions.",
                "impact": "High"
            },
            {
                "title": "Counseling Desk Spike: Canada Inquiry Churn -> Germany STEM Pivot",
                "text": "Inquiries for Canadian diploma colleges fell 30% following PAL cap enforcement, while German public university APS counseling requests surged 75% QoQ.",
                "impact": "High"
            },
            {
                "title": "Zendesk Support Escalations: Bank Forex Card Dispatch Delays",
                "text": "24 outbound UK/US students reported 10-day physical forex card dispatch delays, creating urgency for same-day virtual digital cards.",
                "impact": "Medium"
            }
        ]
    },
    {
        "id": "zerodha",
        "name": "Zerodha (FinTech)",
        "website": "https://zerodha.com",
        "industry": "FinTech / Retail Discount Brokerage & WealthTech",
        "verified_facts": [
            "India's pioneer discount broking platform (Kite) and direct mutual funds platform (Coin).",
            "Flat Rs 20/order pricing for F&O and intraday; zero brokerage on equity delivery investments.",
            "Bootstrapped, profitable business model powered by proprietary tech and Varsity investor education.",
            "Expanding Zerodha Fund House passive index ETFs and Margin Trading Facility (MTF)."
        ],
        "assumptions": [
            "Assumes active F&O retail turnover absorbs SEBI weekly expiry consolidation rules.",
            "Assumes zero-spam organic trust outperforms Groww and Angel One's heavy ad acquisition.",
            "Assumes Kite stability during peak expiry volume prevents trader churn to Dhan."
        ],
        "qa": ZERODHA_QA,
        "internal_notes": [
            {
                "title": "Kite Connect API Desk: Prop Traders Requesting Sub-50ms WebSocket Orders",
                "text": "Power options traders on TradingQnA and support tickets requested faster basket order execution and multi-leg margin previews on expiry days.",
                "impact": "High"
            },
            {
                "title": "Support Telemetry: SEBI True-to-Label Fee Queries",
                "text": "Increase in retail customer tickets asking for breakdown of exchange transaction charges following SEBI's uniform fee circular.",
                "impact": "Medium"
            },
            {
                "title": "Coin Mutual Fund Desk: Strong Passive Nifty Index SIP Retention",
                "text": "Long-term SIP cohorts on Coin show 18% lower churn compared to single-stock delivery accounts during mid-cap volatility.",
                "impact": "Medium"
            }
        ]
    },
    {
        "id": "postman",
        "name": "Postman (DevTools)",
        "website": "https://postman.com",
        "industry": "DevTools / API Collaboration & Governance Platform",
        "verified_facts": [
            "API lifecycle platform used by 30M+ developers across design, mocking, testing, and documentation.",
            "Monetizes through self-serve PLG tiers and Enterprise Workspace Governance & RBAC plans.",
            "Operates the Public API Network hosting 100,000+ partner collections and schemas.",
            "Expanding support for OpenAPI 3.1, GraphQL, gRPC, and AI-agent API tooling."
        ],
        "assumptions": [
            "Assumes enterprise security & governance budgets outpace open-source local-first client churn (Bruno).",
            "Assumes AI coding agents and MCP servers increase demand for centralized API schema registries.",
            "Assumes CIO software consolidation favors unified API platforms over point testing utilities."
        ],
        "qa": POSTMAN_QA,
        "internal_notes": [
            {
                "title": "Enterprise Lost-Deal Log: Data Residency & Offline Collection Objections",
                "text": "4 mid-market fintech engineering teams cited mandatory cloud sync policies during InfoSec review and evaluated Git-stored alternatives like Bruno.",
                "impact": "High"
            },
            {
                "title": "PLG Sales Assist: Shadow-IT Workspaces Requesting SSO & Audit Logs",
                "text": "27 enterprise domains crossed 50+ active free/basic users this month, signaling immediate upsell readiness for Enterprise Governance.",
                "impact": "High"
            },
            {
                "title": "Product Feedback: Native AI / MCP Schema Discovery Requests",
                "text": "Platform architects requested one-click export of Postman collections into MCP tool definitions for internal LLM agents.",
                "impact": "Medium"
            }
        ]
    }
]


def seed_all_companies(clean_reset: bool = True) -> List[str]:
    """Seeds all 3 benchmark companies, 10-Q interviews, 20+ sources each, internal notes, and briefs."""
    database.init_db(seed=False)

    seeded_ids = []
    for comp in COMPANIES_SEED:
        cid = comp["id"]
        if clean_reset:
            conn = database.get_connection()
            conn.execute("DELETE FROM companies WHERE id = ?;", (cid,))
            conn.commit()
            conn.close()

        # 1. Save Company Profile
        database.save_company(
            name=comp["name"],
            website=comp["website"],
            industry=comp["industry"],
            verified_facts=comp["verified_facts"],
            assumptions=comp["assumptions"],
            company_id=cid
        )

        # 2. Save all 10 Interview Q&As
        for q_num, cat, q_text, ans_text in comp["qa"]:
            database.save_interview_answer(cid, q_num, q_text, ans_text, cat)

        # 3. Build Tailored 20+ Source Signal Stack
        profile = adaptive_interview.summarize_interview_profile(cid)
        comp_record = database.get_company(cid)
        sources = signal_stack.build_signal_stack(cid, comp_record, profile, replace_existing=True)

        # 4. Ingest Realistic Internal Intelligence Logs
        signal_stack.ingest_internal_intelligence(cid, f"{cid.capitalize()} Internal CRM & Support Logs", comp["internal_notes"])

        # 5. Generate initial grounded brief if not crawling immediately
        print(f"[SEED] {comp['name']}: {len(comp['qa'])} Q&As, {len(sources)} tailored sources, {len(comp['internal_notes'])} internal logs.")
        seeded_ids.append(cid)

    return seeded_ids


def crawl_and_export_reports(company_ids: List[str], max_per_source: int = 2) -> None:
    """Runs live crawls across all seeded companies and exports sample_reports/*.md."""
    reports_dir = os.path.join(os.path.dirname(__file__), "sample_reports")
    os.makedirs(reports_dir, exist_ok=True)

    filename_map = {
        "meetuniversity": "MeetUniversity_Brief.md",
        "zerodha": "Zerodha_Brief.md",
        "postman": "Postman_Brief.md"
    }

    total_signals_collected = 0
    for cid in company_ids:
        comp = database.get_company(cid)
        print(f"\n[CRAWL] Running live crawl for {comp['name']}...")
        raw_items = crawler.crawl_sources(cid, max_per_source=max_per_source)
        ranked = crawler.analyze_and_rank_signals(cid, raw_items, comp)
        all_sigs = database.get_signals_by_company(cid, sort_by="relevance")
        total_signals_collected += len(all_sigs)
        print(f"[CRAWL] {cid}: fetched {len(raw_items)} live items -> saved {len(ranked)} new signals (total in DB: {len(all_sigs)}).")

        brief = brief_generator.generate_monday_brief(cid)
        md_content = brief_generator.export_brief_markdown(brief, comp["name"])

        out_name = filename_map.get(cid, f"{cid}_Brief.md")
        out_path = os.path.join(reports_dir, out_name)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"[EXPORT] Saved complete 10-section report -> {out_path}")

    print(f"\n[DONE] Total signals across all 3 companies in SQLite: {total_signals_collected}")


def main():
    parser = argparse.ArgumentParser(description="Seed Signal Stack multi-industry database and optionally run live crawls.")
    parser.add_argument("--crawl-all", action="store_true", help="Run live crawls across all 3 companies and export sample_reports/*.md")
    parser.add_argument("--max-per-source", type=int, default=2, help="Max live items fetched per source when crawling (default: 2)")
    args = parser.parse_args()

    ids = seed_all_companies(clean_reset=True)
    if args.crawl_all:
        crawl_and_export_reports(ids, max_per_source=args.max_per_source)
    else:
        # Generate initial briefs from internal seeded signals if not live crawling
        for cid in ids:
            brief_generator.generate_monday_brief(cid)
        print("\n[INFO] Seeding complete. Run `python seed_data.py --crawl-all` to run live crawls and export sample_reports/*.md.")


if __name__ == "__main__":
    main()
