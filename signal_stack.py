"""
Signal Stack Discovery & Context Reassessment Engine.
Dynamically generates 20+ tailored intelligence sources across Customers, Competitors,
Market, and Internal Intelligence based on company research and founder interview profile.
Supports LLM-driven context reassessment when business priorities pivot.
"""

import os
import re
import json
import logging
from urllib.parse import quote_plus
from typing import Dict, List, Any, Optional

import database
import llm_client

logger = logging.getLogger(__name__)


def _google_news_rss(query: str) -> str:
    """Builds a real Google News RSS search URL for a given topic/entity."""
    return f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"


def _extract_interview_text(company_id: str, company_data: dict, interview_profile: dict) -> str:
    """Combines company metadata, verified facts, assumptions, and Q&A answers into a single context string."""
    parts = [
        company_data.get("name", ""),
        company_data.get("industry", ""),
        company_data.get("website", ""),
        " ".join(company_data.get("verified_facts", [])),
        " ".join(company_data.get("assumptions", [])),
    ]
    if interview_profile:
        parts.append(interview_profile.get("summary_statement", ""))
        parts.append(" ".join(interview_profile.get("verified_facts", [])))

    history = database.get_interview_history(company_id)
    for row in history:
        if row.get("answer") and "[Confidential" not in row["answer"]:
            parts.append(f"{row.get('category', '')}: {row['answer']}")

    return " ".join(p for p in parts if p)


def _call_groq_for_stack(
    company_name: str,
    company_data: dict,
    context_blob: str
) -> Optional[List[Dict[str, Any]]]:
    """Calls Groq / Gemini LLM to generate 20+ bespoke sources across 4 categories."""
    prompt = f"""You are an elite corporate intelligence architect designing a Signal Stack for:
Company: {company_name}
Website: {company_data.get('website', '')}
Industry: {company_data.get('industry', '')}
Strategic Context & Interview Answers:
{context_blob[:3500]}

Generate 22 concrete, tailored intelligence sources covering all 4 mandatory categories:
1. "Customers" (5-6 sources): Real subreddits, forums, Q&A sites, review platforms where THIS company's specific customers discuss pain points.
2. "Competitors" (6-8 sources): Identify 5-8 REAL direct/indirect competitors or substitutes for THIS company and create monitoring sources (real website/blog URLs or exact quoted Google News RSS search URLs).
3. "Market" (5-6 sources): Real regulatory bodies, government portals, industry journals, and macro/policy RSS or web feeds relevant to THIS industry.
4. "Internal" (3-4 sources): Structured internal telemetry pipelines (CRM Lost Deals Log, Sales Call Transcripts, Customer Support Escalations, Onboarding Funnel Logs).

For Google News RSS endpoints, use: https://news.google.com/rss/search?q=<url_encoded_query>&hl=en-US&gl=US&ceid=US:en

Return ONLY raw valid JSON with key "sources" containing a list of objects, each with:
- "name": string
- "url": string (real URL, RSS URL, or internal:// URI)
- "category": one of "Customers", "Competitors", "Market", "Internal"
- "source_type": one of "RSS", "Search", "Web", "Internal_Log"
- "inclusion_reason": string (specific justification tied to the company's strategy)
- "health_status": "Active"
"""
    parsed = llm_client.call_llm_json(
        system_prompt="Return valid JSON only with a 'sources' array.",
        user_prompt=prompt,
        temperature=0.25,
        max_tokens=3200,
        timeout=25,
    )
    if parsed:
        sources = parsed.get("sources", [])
        if isinstance(sources, list) and len(sources) >= 12:
            return sources
    return None


def _detect_domain_archetype(company_name: str, industry: str, context_blob: str) -> str:
    """Detects the domain vertical from company data and interview answers."""
    text = f"{company_name} {industry} {context_blob}".lower()
    if any(k in text for k in ["study abroad", "meetuniversity", "university", "ielts", "visa", "overseas education", "edtech"]):
        return "edtech_study_abroad"
    if any(k in text for k in ["broking", "zerodha", "fintech", "trading", "stock", "sebi", "mutual fund", "wealth", "payment", "upi"]):
        return "fintech"
    if any(k in text for k in ["api", "postman", "devtools", "developer", "sdk", "saas", "devops", "cloud", "software"]):
        return "devtools_saas"
    if any(k in text for k in ["health", "clinic", "patient", "pharma", "medical", "fda", "telehealth"]):
        return "healthtech"
    if any(k in text for k in ["robot", "autonomous", "hardware", "drone", "manufacturing", "iot"]):
        return "robotics_hardware"
    if any(k in text for k in ["commerce", "d2c", "retail", "marketplace", "shopify", "consumer"]):
        return "ecommerce"
    return "generic_b2b"


def _extract_custom_keywords_and_competitors(company_name: str, context_blob: str) -> Dict[str, List[str]]:
    """Extracts capitalized competitor names or strategic focus keywords from interview context."""
    # Look for explicit competitor mentions or capitalized proper nouns
    clean_name = company_name.split("(")[0].strip()
    stop_words = {
        "The", "This", "That", "With", "From", "India", "Indian", "Tier", "Pillar",
        "Customers", "Competitors", "Market", "Internal", "Enterprise", "Global",
        "Primary", "Strategic", "Assumes", "Assumed", "Confidential", "Question",
        "Founder", "Skipped", "Online", "Digital", "Platform", "Growth", clean_name
    }
    candidates = re.findall(r"\b[A-Z][a-zA-Z0-9]{2,}\b", context_blob)
    unique_terms = []
    for c in candidates:
        if c not in stop_words and c not in unique_terms:
            unique_terms.append(c)

    return {
        "entities": unique_terms[:8],
    }


def _dynamic_domain_stack(
    company_name: str,
    company_data: dict,
    context_blob: str
) -> List[Dict[str, Any]]:
    """
    Dynamically synthesizes 20-24 tailored sources for the company's specific vertical,
    entities, and founder interview context. Different industries produce completely
    different sources, competitors, and queries.
    """
    clean_name = company_name.split("(")[0].strip()
    industry = company_data.get("industry", "Enterprise Technology")
    archetype = _detect_domain_archetype(clean_name, industry, context_blob)
    ctx_lower = context_blob.lower()

    sources: List[Dict[str, Any]] = []

    if archetype == "edtech_study_abroad":
        # Tailored for Study Abroad / EdTech (e.g., MeetUniversity)
        sources.extend([
            # Customers (6)
            {
                "name": "Reddit r/studyabroad Student Discussions",
                "url": _google_news_rss("site:reddit.com/r/studyabroad OR study abroad student visa complaints"),
                "category": "Customers",
                "source_type": "RSS",
                "inclusion_reason": f"Tracks unvarnished student complaints, counselor trust issues, and visa anxiety impacting {clean_name}'s conversion funnel.",
                "health_status": "Active"
            },
            {
                "name": "Reddit r/gradadmissions & r/IntltoUSA",
                "url": "https://www.reddit.com/r/gradadmissions/",
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Captures graduate STEM applicant doubts on GRE waivers, university shortlisting, and SOP rejections.",
                "health_status": "Active"
            },
            {
                "name": "Shiksha Study Abroad Student Forum",
                "url": "https://studyabroad.shiksha.com/",
                "category": "Customers",
                "source_type": "Web",
                "inclusion_reason": "Primary Indian Tier-2/3 student Q&A hub comparing overseas education consultants, tuition, and scholarships.",
                "health_status": "Active"
            },
            {
                "name": "Yocket Community & Admit Discussions",
                "url": _google_news_rss("Yocket study abroad student reviews OR admit trends"),
                "category": "Customers",
                "source_type": "RSS",
                "inclusion_reason": "Monitors peer student cohorts evaluating US/UK/German admits and education loan challenges.",
                "health_status": "Active"
            },
            {
                "name": "Quora Study Abroad & Education Loans",
                "url": "https://www.quora.com/topic/Studying-Abroad",
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Captures parent and student objections regarding collateral-free loans and consultant fee transparency.",
                "health_status": "Active"
            },
            {
                "name": "Trustpilot Overseas Education Agency Reviews",
                "url": _google_news_rss("study abroad consultancy reviews refund complaints India"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Identifies competitor service failures that create switching opportunities for MeetUniversity.",
                "health_status": "Active"
            },
            # Competitors (7)
            {
                "name": "LeapScholar News & Product Moves",
                "url": _google_news_rss('"LeapScholar" OR "Leap Finance" study abroad'),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks LeapScholar's co-lending fintech products, IELTS bundles, and Tier-2 acquisition campaigns.",
                "health_status": "Active"
            },
            {
                "name": "LeverageEdu Press & Fly Finance Updates",
                "url": _google_news_rss('"Leverage Edu" OR "Fly Finance" study abroad'),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Monitors LeverageEdu's direct UK university partnerships, fairs, and forex/loan offerings.",
                "health_status": "Active"
            },
            {
                "name": "IDP Education Investor & Market Disclosures",
                "url": _google_news_rss("IDP Education India IELTS student placement"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks the global incumbent's South Asian placement volumes and Tier-3 walk-in center expansion.",
                "health_status": "Active"
            },
            {
                "name": "ApplyBoard Partner & Commission Bulletins",
                "url": _google_news_rss("ApplyBoard international students India Canada"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Monitors B2B aggregator commission changes and sub-agent fee pressure.",
                "health_status": "Active"
            },
            {
                "name": "upGrad Abroad & Study Abroad Launches",
                "url": _google_news_rss("upGrad Abroad study abroad pathway"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks hybrid 1+1 pathway degree programs competing directly on parent ROI sensitivity.",
                "health_status": "Active"
            },
            {
                "name": "Yocket Premium & Counseling Offerings",
                "url": "https://yocket.com/",
                "category": "Competitors",
                "source_type": "Web",
                "inclusion_reason": "Tracks self-serve freemium tools and counseling pricing benchmarks targeting Indian STEM aspirants.",
                "health_status": "Active"
            },
            {
                "name": "Edwise & KC Overseas Offline Network Watch",
                "url": _google_news_rss("KC Overseas OR Edwise International study abroad"),
                "category": "Competitors",
                "source_type": "Search",
                "inclusion_reason": "Monitors traditional brick-and-mortar agency admission fairs and regional commission wars.",
                "health_status": "Active"
            },
            # Market (6)
            {
                "name": "UK Visas & Graduate Route Policy RSS",
                "url": _google_news_rss("UK Graduate Route student visa Home Office MAC"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Protects revenue exposure by monitoring UK post-study work visa and dependent restriction rulings.",
                "health_status": "Active"
            },
            {
                "name": "Canada IRCC Student Permit & PAL Updates",
                "url": _google_news_rss("IRCC Canada study permit cap PAL PGWP Indian students"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks Canadian Provincial Attestation Letter quotas and PGWP eligibility revocations.",
                "health_status": "Active"
            },
            {
                "name": "US F-1 Visa Slots & STEM OPT Policy Feed",
                "url": _google_news_rss("US F1 student visa India slots STEM OPT"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Critical timing indicator for US embassy appointment releases and STEM OPT regulatory stability.",
                "health_status": "Active"
            },
            {
                "name": "Australia Student Visa & Deposit Directives",
                "url": _google_news_rss("Australia student visa Genuine Student requirement India"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks Australian university deposit hikes and visa rejection spikes for Indian applicants.",
                "health_status": "Active"
            },
            {
                "name": "The PIE News Global Higher Ed Trade Feed",
                "url": "https://thepienews.com/feed/",
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "High-authority trade journal covering global student mobility, university finances, and agent regulation.",
                "health_status": "Active"
            },
            {
                "name": "Germany DAAD & EU English Masters Growth",
                "url": _google_news_rss("Germany Indian students DAAD APS visa"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Monitors rising demand for zero-tuition German public universities and APS certificate bottlenecks.",
                "health_status": "Active"
            },
        ])

    elif archetype == "fintech":
        # Tailored for FinTech / Retail Broking (e.g., Zerodha)
        sources.extend([
            # Customers (5)
            {
                "name": "Reddit r/IndianStockMarket Retail Sentiment",
                "url": _google_news_rss("site:reddit.com/r/IndianStockMarket OR Indian retail trader brokerage"),
                "category": "Customers",
                "source_type": "RSS",
                "inclusion_reason": f"Tracks active retail trader feedback on execution outages, margin rules, and UX expectations vs {clean_name}.",
                "health_status": "Active"
            },
            {
                "name": "TradingQnA Community Discussions",
                "url": "https://tradingqna.com/",
                "category": "Customers",
                "source_type": "Web",
                "inclusion_reason": "Captures technical investor questions on F&O taxation, pledged collateral, and API trading limits.",
                "health_status": "Active"
            },
            {
                "name": "Reddit r/IndiaInvestments Wealth Discussions",
                "url": _google_news_rss("India mutual funds direct equity app investor feedback"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Monitors long-term investor pain points around SIP automation, NPS, and sovereign gold bonds.",
                "health_status": "Active"
            },
            {
                "name": "App Store & Play Store Broking Sentiment",
                "url": _google_news_rss("India stock trading app outage login glitch user complaints"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Surfaces reliability complaints across mobile broking apps during high-volatility market sessions.",
                "health_status": "Active"
            },
            {
                "name": "ValuePickr Equity Investor Forum",
                "url": "https://forum.valuepickr.com/",
                "category": "Customers",
                "source_type": "Web",
                "inclusion_reason": "High-LTV serious investor discussions on portfolio analytics and demat platform tools.",
                "health_status": "Active"
            },
            # Competitors (7)
            {
                "name": "Groww Product & Brokerage News",
                "url": _google_news_rss("Groww brokerage demat F&O market share"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks India's largest active investor base competitor on pricing, MTF, and mutual fund cross-sell.",
                "health_status": "Active"
            },
            {
                "name": "Angel One Super App & Fintech Updates",
                "url": _google_news_rss("Angel One brokerage quarterly results client acquisition"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Monitors listed rival's institutional disclosures, MTF book growth, and wealth management launch.",
                "health_status": "Active"
            },
            {
                "name": "Dhan Trading Terminal & API Releases",
                "url": _google_news_rss("Dhan trading app options trader features"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks fast-growing challenger specifically targeting power F&O and TradingView users.",
                "health_status": "Active"
            },
            {
                "name": "Upstox Product & Pricing Moves",
                "url": _google_news_rss("Upstox brokerage platform features pricing"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Monitors discount broking pricing shifts and institutional backing moves.",
                "health_status": "Active"
            },
            {
                "name": "Paytm Money & PhonePe Share.Market",
                "url": _google_news_rss("PhonePe Share.Market OR Paytm Money brokerage"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks UPI distribution giants attempting to convert payments users into equity investors.",
                "health_status": "Active"
            },
            {
                "name": "INDmoney US Stocks & Wealth SuperApp",
                "url": _google_news_rss("INDmoney wealth tracking US stocks India"),
                "category": "Competitors",
                "source_type": "Search",
                "inclusion_reason": "Monitors multi-asset aggregation and international investing adoption.",
                "health_status": "Active"
            },
            {
                "name": "Interactive Brokers & Global Platforms",
                "url": _google_news_rss("Interactive Brokers India retail LRS"),
                "category": "Competitors",
                "source_type": "Search",
                "inclusion_reason": "Tracks HNI cross-border equity access substitutes.",
                "health_status": "Active"
            },
            # Market (6)
            {
                "name": "SEBI Circulars & F&O Regulation Feed",
                "url": _google_news_rss("SEBI circular F&O expiry lot size discount broker true to label"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Critical regulatory radar tracking SEBI F&O curbs, weekly expiry limits, and exchange fee pass-through rules.",
                "health_status": "Active"
            },
            {
                "name": "NSE & BSE Exchange Volume & Policy News",
                "url": _google_news_rss("NSE BSE retail trading turnover derivatives policy"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Monitors exchange-level transaction charges and settlement cycle (T+0) mandates.",
                "health_status": "Active"
            },
            {
                "name": "RBI Monetary Policy & NBFC Margin Rules",
                "url": _google_news_rss("RBI fintech lending margin trading facility circular"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks central bank rules affecting MTF leverage and fintech credit partnerships.",
                "health_status": "Active"
            },
            {
                "name": "AMFI Mutual Fund Inflow & SIP Telemetry",
                "url": _google_news_rss("AMFI monthly SIP inflows retail equity India"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Measures macro retail wealth allocation momentum into passive and active funds.",
                "health_status": "Active"
            },
            {
                "name": "India Capital Markets & STT Tax Policy",
                "url": _google_news_rss("Securities Transaction Tax STT capital gains India budget"),
                "category": "Market",
                "source_type": "Search",
                "inclusion_reason": "Tracks fiscal policy changes affecting trader profitability and volumes.",
                "health_status": "Active"
            },
            {
                "name": "The Ken & Finshots Fintech Analysis",
                "url": _google_news_rss("India discount broking profitability fintech"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "In-depth analytical coverage of Indian broking unit economics and wealth consolidation.",
                "health_status": "Active"
            },
        ])

    elif archetype == "devtools_saas":
        # Tailored for DevTools / API Platform (e.g., Postman)
        sources.extend([
            # Customers (5)
            {
                "name": "Hacker News API & DevTools Sentiment",
                "url": _google_news_rss("site:news.ycombinator.com API client Postman Bruno Insomnia"),
                "category": "Customers",
                "source_type": "RSS",
                "inclusion_reason": f"Tracks unfiltered engineering community sentiment on {clean_name} pricing, local storage, and cloud sync.",
                "health_status": "Active"
            },
            {
                "name": "Reddit r/devops & r/webdev Tooling Threads",
                "url": _google_news_rss("API testing client developer complaints pricing cloud login"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Monitors developer friction points causing teams to evaluate lightweight local-first alternatives.",
                "health_status": "Active"
            },
            {
                "name": "GitHub Discussions & Open Source Issues",
                "url": "https://github.com/trending",
                "category": "Customers",
                "source_type": "Web",
                "inclusion_reason": "Tracks viral open-source developer workflows and feature requests in API tooling.",
                "health_status": "Active"
            },
            {
                "name": "Stack Overflow API Testing & OpenAPI Tag",
                "url": "https://stackoverflow.com/questions/tagged/openapi",
                "category": "Customers",
                "source_type": "Web",
                "inclusion_reason": "Identifies enterprise integration bottlenecks around OpenAPI 3.1, GraphQL, and gRPC testing.",
                "health_status": "Active"
            },
            {
                "name": "G2 Enterprise API Management Reviews",
                "url": _google_news_rss("G2 API management platform enterprise buyer feedback"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Evaluates procurement objections from CTOs and platform engineering leads.",
                "health_status": "Active"
            },
            # Competitors (7)
            {
                "name": "Bruno Open Source Git-First API Client",
                "url": _google_news_rss("Bruno API client open source Git"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks rapidly growing offline-first, Git-friendly challenger capturing privacy-sensitive dev teams.",
                "health_status": "Active"
            },
            {
                "name": "Kong Insomnia API Client Releases",
                "url": _google_news_rss("Kong Insomnia API testing enterprise"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Monitors direct competitor bundled with Kong API Gateway.",
                "health_status": "Active"
            },
            {
                "name": "Hoppscotch Open Source Ecosystem",
                "url": _google_news_rss("Hoppscotch API development platform"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks lightweight web/self-hosted API testing rival.",
                "health_status": "Active"
            },
            {
                "name": "SmartBear SwaggerHub & ReadyAPI",
                "url": _google_news_rss("SmartBear SwaggerHub API governance"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Monitors legacy enterprise OpenAPI specification and documentation competitor.",
                "health_status": "Active"
            },
            {
                "name": "Apidog All-in-One API Platform",
                "url": _google_news_rss("Apidog API design mock testing"),
                "category": "Competitors",
                "source_type": "Search",
                "inclusion_reason": "Tracks aggressive feature-bundling competitor in Asia and global startups.",
                "health_status": "Active"
            },
            {
                "name": "VS Code REST Client & Thunder Client",
                "url": _google_news_rss("Thunder Client VS Code API testing pricing"),
                "category": "Competitors",
                "source_type": "Search",
                "inclusion_reason": "Monitors IDE-native extensions eroding standalone desktop client usage.",
                "health_status": "Active"
            },
            {
                "name": "RapidAPI & API Marketplace Updates",
                "url": _google_news_rss("RapidAPI enterprise hub monetization"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": "Tracks external API discovery and developer marketplace monetization.",
                "health_status": "Active"
            },
            # Market (6)
            {
                "name": "AI Agents & MCP / Tool-Use API Standards",
                "url": _google_news_rss("Model Context Protocol MCP AI agent API tooling"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks emerging shift from human-consumed APIs to AI-agent-discoverable tool schemas.",
                "health_status": "Active"
            },
            {
                "name": "OWASP API Security Top 10 & Governance",
                "url": _google_news_rss("OWASP API security governance enterprise breaches"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Monitors enterprise compliance drivers accelerating API security posture budgets.",
                "health_status": "Active"
            },
            {
                "name": "OpenAPI Initiative (OAI) & AsyncAPI Specs",
                "url": _google_news_rss("OpenAPI Initiative specification release AsyncAPI"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks foundational protocol standards governing API design platforms.",
                "health_status": "Active"
            },
            {
                "name": "InfoQ & The New Stack Platform Engineering",
                "url": "https://thenewstack.io/feed/",
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Leading trade publication tracking internal developer portals (IDPs) and CI/CD budgets.",
                "health_status": "Active"
            },
            {
                "name": "CNCF Cloud Native API Gateway Trends",
                "url": _google_news_rss("CNCF API gateway Envoy Kubernetes trends"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Monitors cloud-native infrastructure shifts reshaping API observability.",
                "health_status": "Active"
            },
            {
                "name": "Enterprise SaaS Seat Consolidation & Spend",
                "url": _google_news_rss("enterprise SaaS devtools seat consolidation CIO budget"),
                "category": "Market",
                "source_type": "Search",
                "inclusion_reason": "Tracks CFO scrutiny on per-seat developer tool licensing.",
                "health_status": "Active"
            },
        ])

    else:
        # Dynamic Generic Builder tailored from company name, industry, and extracted entities
        extracted = _extract_custom_keywords_and_competitors(clean_name, context_blob)
        entities = extracted.get("entities", [])
        domain_kw = industry.split("/")[0].strip()

        # Customers (5)
        sources.extend([
            {
                "name": f"Reddit Customer Discussions ({domain_kw})",
                "url": _google_news_rss(f"{domain_kw} customer pain points OR reviews"),
                "category": "Customers",
                "source_type": "RSS",
                "inclusion_reason": f"Captures unfiltered buyer frustration and feature requests across {domain_kw}.",
                "health_status": "Active"
            },
            {
                "name": f"G2 & Capterra {domain_kw} Reviews",
                "url": _google_news_rss(f"{clean_name} OR {domain_kw} software reviews"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": f"Monitors verified buyer feedback, pricing complaints, and onboarding gaps for {clean_name}.",
                "health_status": "Active"
            },
            {
                "name": f"Hacker News & Tech Forums ({domain_kw})",
                "url": _google_news_rss(f"site:news.ycombinator.com {domain_kw}"),
                "category": "Customers",
                "source_type": "RSS",
                "inclusion_reason": "Tracks technical evaluator debates and build-vs-buy discussions.",
                "health_status": "Active"
            },
            {
                "name": f"Quora & StackExchange Buyer Queries",
                "url": _google_news_rss(f"best {domain_kw} platform alternatives"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": "Surfaces high-intent comparison searches from prospective customers.",
                "health_status": "Active"
            },
            {
                "name": f"Trustpilot {clean_name} & Peer Sentiment",
                "url": _google_news_rss(f"{clean_name} customer experience OR feedback"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": f"Monitors brand reputation and support responsiveness for {clean_name}.",
                "health_status": "Active"
            },
        ])

        # Competitors (6) - incorporate any entities discovered in interview/research
        comp_seeds = entities[:5] if len(entities) >= 3 else [
            f"{domain_kw} market leader",
            f"{domain_kw} startup challenger",
            f"{domain_kw} open source alternative",
            f"{domain_kw} enterprise incumbent",
            f"{domain_kw} pricing disruption"
        ]
        for idx, comp_term in enumerate(comp_seeds):
            sources.append({
                "name": f"Competitor Watch: {comp_term}",
                "url": _google_news_rss(f"{comp_term} {domain_kw} launch OR funding OR pricing"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": f"Monitors strategic product releases, funding, and positioning shifts by '{comp_term}' in {domain_kw}.",
                "health_status": "Active"
            })
        sources.append({
            "name": f"{clean_name} Direct Website & Release Monitor",
            "url": company_data.get("website") or f"https://www.google.com/search?q={quote_plus(clean_name)}",
            "category": "Competitors",
            "source_type": "Web",
            "inclusion_reason": f"Benchmarks {clean_name}'s public messaging against market movements.",
            "health_status": "Active"
        })

        # Market (6)
        sources.extend([
            {
                "name": f"{domain_kw} Global Regulatory & Compliance Feed",
                "url": _google_news_rss(f"{domain_kw} regulation policy compliance 2026"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": f"Tracks statutory changes, compliance rules, and policy headwinds impacting {industry}.",
                "health_status": "Active"
            },
            {
                "name": f"{domain_kw} Venture Funding & M&A Wire",
                "url": _google_news_rss(f"{domain_kw} Series A OR acquisition OR funding"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Monitors capital inflows and M&A consolidation reshaping competitive intensity.",
                "health_status": "Active"
            },
            {
                "name": f"Macro Enterprise Spend & AI Adoption ({domain_kw})",
                "url": _google_news_rss(f"{domain_kw} AI automation enterprise adoption"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks technology disruption and AI substitution risks within the vertical.",
                "health_status": "Active"
            },
            {
                "name": f"TechCrunch & Industry Press ({domain_kw})",
                "url": _google_news_rss(f"site:techcrunch.com {domain_kw}"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Captures category-defining launches and narrative shifts.",
                "health_status": "Active"
            },
            {
                "name": f"Reuters / Bloomberg Macro Sector Feed",
                "url": _google_news_rss(f"{domain_kw} market growth forecast"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Tracks institutional demand forecasts and macroeconomic sensitivity.",
                "health_status": "Active"
            },
            {
                "name": f"Trade Associations & Standards Watch ({domain_kw})",
                "url": _google_news_rss(f"{domain_kw} industry standard benchmark report"),
                "category": "Market",
                "source_type": "Search",
                "inclusion_reason": "Monitors whitepapers, trade benchmarks, and buyer budget reports.",
                "health_status": "Active"
            },
        ])

    # Add context-responsive extra sources if founder mentioned specific pivots in interview
    if "germany" in ctx_lower or "europe" in ctx_lower:
        if not any("Germany" in s["name"] for s in sources):
            sources.append({
                "name": "European Expansion & Bilateral Policy Feed",
                "url": _google_news_rss(f"{clean_name} OR {industry} Germany Europe expansion policy"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Added due to founder's explicit strategic priority on European/German market expansion.",
                "health_status": "Active"
            })
    if "loan" in ctx_lower or "fintech" in ctx_lower or "nbfc" in ctx_lower:
        if not any("NBFC" in s["name"] or "RBI" in s["name"] for s in sources):
            sources.append({
                "name": "RBI & NBFC Education Credit Guidelines",
                "url": _google_news_rss("RBI education loan NBFC co-lending Credila Avanse"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": "Added because founder flagged financing/loan drop-offs as primary funnel bottleneck.",
                "health_status": "Active"
            })

    # Mandatory Category D: Internal Intelligence (4 sources) — always tailored to the entity
    slug = re.sub(r"[^a-z0-9]+", "", clean_name.lower()) or "enterprise"
    sources.extend([
        {
            "name": f"{clean_name} CRM Lost-Deal & Objection Log",
            "url": f"internal://{slug}.internal/crm/lost-deals",
            "category": "Internal",
            "source_type": "Internal_Log",
            "inclusion_reason": f"Captures structured sales objections, competitor price matching, and conversion leaks inside {clean_name}'s pipeline.",
            "health_status": "Active"
        },
        {
            "name": f"{clean_name} Sales & Advisory Call Transcripts",
            "url": f"internal://{slug}.internal/calls/transcripts",
            "category": "Internal",
            "source_type": "Internal_Log",
            "inclusion_reason": "Extracts verbatim customer & buyer hesitations from frontline team conversations.",
            "health_status": "Active"
        },
        {
            "name": f"{clean_name} Support Escalations & Churn Tickets",
            "url": f"internal://{slug}.internal/support/escalations",
            "category": "Internal",
            "source_type": "Internal_Log",
            "inclusion_reason": "Early warning telemetry for service delivery bottlenecks, refund requests, and product bugs.",
            "health_status": "Active"
        },
        {
            "name": f"{clean_name} Funnel Telemetry & Drop-off Events",
            "url": f"internal://{slug}.internal/analytics/funnel",
            "category": "Internal",
            "source_type": "Internal_Log",
            "inclusion_reason": "Tracks stage-by-stage drop-off spikes across digital onboarding and checkout flows.",
            "health_status": "Active"
        }
    ])

    return sources


def build_signal_stack(
    company_id: str,
    company_data: dict,
    interview_profile: Optional[dict] = None,
    replace_existing: bool = True
) -> List[Dict[str, Any]]:
    """
    Dynamically generates a tailored 20+ source Signal Stack using company research
    and the 10-question interview profile, persisting all sources into SQLite.
    """
    company_name = company_data.get("name", company_id)
    context_blob = _extract_interview_text(company_id, company_data, interview_profile or {})

    # Try Groq LLM first; gracefully fall back to domain-tailored dynamic generator
    generated_sources = _call_groq_for_stack(company_name, company_data, context_blob)
    if not generated_sources:
        generated_sources = _dynamic_domain_stack(company_name, company_data, context_blob)

    if replace_existing:
        database.delete_sources_by_company(company_id)

    saved_sources = []
    for src in generated_sources:
        cat = src.get("category", "Market")
        # Normalize category to allowed DB values
        if cat not in ("Customers", "Competitors", "Market", "Internal", "Internal Intelligence"):
            cat = "Market"
        src_type = src.get("source_type", "Web")
        if src_type not in ("RSS", "Search", "Web", "Internal_Log"):
            src_type = "Web"

        src_id = database.add_source(
            company_id=company_id,
            category=cat,
            name=src.get("name", "Unnamed Source"),
            url=src.get("url", "https://news.google.com"),
            source_type=src_type,
            inclusion_reason=src.get("inclusion_reason", "Tailored from company intelligence profile."),
            health_status=src.get("health_status", "Active")
        )
        saved_item = dict(src)
        saved_item["id"] = src_id
        saved_item["category"] = cat
        saved_item["source_type"] = src_type
        saved_sources.append(saved_item)

    return saved_sources


def _call_groq_for_reassessment(
    company_name: str,
    existing_sources: List[Dict[str, Any]],
    updated_context: str
) -> Optional[Dict[str, Any]]:
    """Uses Groq / Gemini LLM to evaluate existing sources against a business pivot or updated context."""
    compact_sources = [
        {"id": s["id"], "name": s["name"], "category": s["category"], "reason": s.get("inclusion_reason", "")}
        for s in existing_sources[:30]
    ]

    prompt = f"""Company: {company_name}
Founder's Updated Strategic Context / Pivot:
"{updated_context}"

Existing Monitored Sources:
{json.dumps(compact_sources, indent=2)}

Evaluate the existing sources against the updated strategic context:
1. Identify up to 4 existing source IDs that are now low-priority or misaligned with the new focus (to remove).
2. Recommend 3-5 NEW tailored sources (with Google News RSS URLs `https://news.google.com/rss/search?q=...` or real domain URLs) specifically covering the new focus.
3. Provide a clear executive explanation of what changed and why.

Return raw valid JSON only:
{{
  "remove_ids": [1, 2],
  "remove_reasons": {{"1": "Reason why removed"}},
  "add_sources": [
    {{
      "name": "Source Name",
      "url": "https://news.google.com/rss/search?q=...",
      "category": "Market" | "Competitors" | "Customers" | "Internal",
      "source_type": "RSS" | "Search" | "Web",
      "inclusion_reason": "Specific link to updated context"
    }}
  ],
  "explanation": "Clear executive summary of the stack realignment."
}}
"""
    return llm_client.call_llm_json(
        system_prompt="Return valid JSON only.",
        user_prompt=prompt,
        temperature=0.2,
        max_tokens=1600,
        timeout=20,
    )


def reassess_signal_stack(company_id: str, updated_context: str) -> Dict[str, Any]:
    """
    Re-evaluates existing sources when the founder updates business context or pivots focus.
    Prunes misaligned sources, inserts newly tailored sources in SQLite, updates company
    assumptions/context, and returns a structured diff + explanation.
    """
    company = database.get_company(company_id) or {"id": company_id, "name": company_id, "industry": "Technology"}
    existing_sources = database.get_sources_by_company(company_id)
    company_name = company.get("name", company_id)

    llm_plan = _call_groq_for_reassessment(company_name, existing_sources, updated_context)

    removed_sources = []
    added_sources = []
    explanation = ""

    if llm_plan:
        remove_ids = set(llm_plan.get("remove_ids", []))
        remove_reasons = llm_plan.get("remove_reasons", {})
        for src in existing_sources:
            if src["id"] in remove_ids and src.get("source_type") != "Internal_Log":
                database.delete_source(src["id"])
                removed_sources.append({
                    "id": src["id"],
                    "name": src["name"],
                    "category": src["category"],
                    "reason": remove_reasons.get(str(src["id"]), "Deprioritized due to updated strategic context.")
                })

        for new_s in llm_plan.get("add_sources", []):
            new_id = database.add_source(
                company_id=company_id,
                category=new_s.get("category", "Market"),
                name=new_s.get("name", "Context Pivot Source"),
                url=new_s.get("url", _google_news_rss(updated_context[:60])),
                source_type=new_s.get("source_type", "RSS"),
                inclusion_reason=new_s.get("inclusion_reason", f"Added to track pivot: {updated_context[:100]}"),
                health_status="Active"
            )
            added_sources.append({**new_s, "id": new_id})

        explanation = llm_plan.get("explanation", f"Signal Stack realigned around updated context: {updated_context}")

    else:
        # Deterministic keyword & semantic reassessment fallback
        ctx_lower = updated_context.lower()
        stop_tokens = {
            "focus", "pivot", "shift", "expand", "market", "company", "towards", "instead",
            "prioritize", "deprioritize", "reduce", "drop", "stop", "exit", "pause", "away",
            "moving", "about", "their", "with", "into", "from",
            "and", "the", "for", "that", "this", "then", "also", "over", "more", "less",
            "aggressively", "diplomas", "programs", "services", "business", "strategy"
        }

        # Detect explicitly deprioritized topics (stop before conjunctions/punctuation)
        negative_cues = re.findall(
            r"(?:away from|drop|deprioritize|stop|reduce|exit|pause)\s+([a-z0-9\-]+(?:\s+(?!and\b|or\b|but\b|to\b|into\b|then\b)[a-z0-9\-]+)?)",
            ctx_lower
        )
        neg_terms = []
        for phrase in negative_cues:
            for w in phrase.split():
                if len(w) > 3 and w not in stop_tokens:
                    neg_terms.append(w.lower())

        # Remove sources matching negative cues via word-boundary match (never remove Internal_Log)
        for src in existing_sources:
            if src.get("source_type") == "Internal_Log":
                continue
            src_text = f"{src['name']} {src.get('inclusion_reason', '')}".lower()
            if neg_terms and any(re.search(rf"\b{re.escape(nt)}\b", src_text) for nt in neg_terms):
                database.delete_source(src["id"])
                removed_sources.append({
                    "id": src["id"],
                    "name": src["name"],
                    "category": src["category"],
                    "reason": f"Removed because founder deprioritized '{', '.join(neg_terms)}' in updated strategic context."
                })

        # Extract new positive strategic themes
        words = [w.strip(".,;:!?\"'()") for w in updated_context.split()]
        focus_terms = [w for w in words if len(w) > 3 and w.lower() not in stop_tokens and w.lower() not in neg_terms]
        focus_phrase = " ".join(focus_terms[:4]) if focus_terms else updated_context[:50]
        clean_comp = company_name.split("(")[0].strip()

        candidate_additions = [
            {
                "name": f"Strategic Pivot Radar: {focus_phrase} Policy & Market",
                "url": _google_news_rss(f"{focus_phrase} regulation market trend"),
                "category": "Market",
                "source_type": "RSS",
                "inclusion_reason": f"Tracks regulatory and macro demand developments directly aligned with founder pivot: '{updated_context[:100]}'."
            },
            {
                "name": f"Customer Demand Signals: {focus_phrase}",
                "url": _google_news_rss(f"{focus_phrase} customer reviews OR forum OR Reddit"),
                "category": "Customers",
                "source_type": "Search",
                "inclusion_reason": f"Captures prospective buyer pain points and adoption feedback around '{focus_phrase}'."
            },
            {
                "name": f"Competitive Landscape: {focus_phrase} Leaders",
                "url": _google_news_rss(f"{focus_phrase} {clean_comp} competitors funding launch"),
                "category": "Competitors",
                "source_type": "RSS",
                "inclusion_reason": f"Monitors incumbent rivals and emerging challengers competing in '{focus_phrase}'."
            }
        ]

        existing_names = {s["name"].lower() for s in existing_sources}
        for new_s in candidate_additions:
            if new_s["name"].lower() not in existing_names:
                new_id = database.add_source(
                    company_id=company_id,
                    category=new_s["category"],
                    name=new_s["name"],
                    url=new_s["url"],
                    source_type=new_s["source_type"],
                    inclusion_reason=new_s["inclusion_reason"],
                    health_status="Active"
                )
                added_sources.append({**new_s, "id": new_id})

        explanation = (
            f"Reassessed {len(existing_sources)} existing sources against updated context ('{updated_context[:120]}'). "
            f"Pruned {len(removed_sources)} misaligned source(s) and added {len(added_sources)} targeted RSS/Search feeds covering '{focus_phrase}'."
        )

    # Record updated strategic focus in company's verified facts
    facts = list(company.get("verified_facts", []))
    pivot_fact = f"Updated Strategic Focus: {updated_context[:160]}"
    if pivot_fact not in facts:
        facts.append(pivot_fact)
        database.save_company(
            name=company_name,
            website=company.get("website", ""),
            industry=company.get("industry", ""),
            verified_facts=facts,
            assumptions=company.get("assumptions", []),
            company_id=company_id
        )

    updated_sources = database.get_sources_by_company(company_id)

    return {
        "company_id": company_id,
        "updated_context": updated_context,
        "removed_sources": removed_sources,
        "added_sources": added_sources,
        "retained_count": len(updated_sources) - len(added_sources),
        "total_sources": len(updated_sources),
        "explanation": explanation
    }


def add_manual_source(
    company_id: str,
    category: str,
    name: str,
    url: str,
    source_type: str,
    inclusion_reason: str
) -> int:
    """Manually adds a source to the company's Signal Stack."""
    return database.add_source(
        company_id=company_id,
        category=category,
        name=name,
        url=url,
        source_type=source_type,
        inclusion_reason=inclusion_reason,
        health_status="Active"
    )


def remove_source(source_id: int) -> bool:
    """Manually removes a source from the Signal Stack by ID."""
    return database.delete_source(source_id)


def ingest_internal_intelligence(
    company_id: str,
    source_name: str,
    notes: List[Dict[str, str]]
) -> Dict[str, Any]:
    """
    Ingests uploaded CSV/JSON rows or pasted internal CRM/sales notes into SQLite.
    Ensures an Internal_Log source exists and saves each note as a verified Internal signal.
    """
    existing_sources = database.get_sources_by_company(company_id)
    internal_src_id = None
    for s in existing_sources:
        if s["name"].lower() == source_name.lower() or s.get("source_type") == "Internal_Log":
            internal_src_id = s["id"]
            break

    if not internal_src_id:
        internal_src_id = database.add_source(
            company_id=company_id,
            category="Internal",
            name=source_name,
            url=f"internal://{company_id}.internal/uploaded-logs",
            source_type="Internal_Log",
            inclusion_reason="Founder-uploaded CRM lost-deal logs, sales call transcripts, and customer objections.",
            health_status="Active"
        )

    saved_count = 0
    for note in notes:
        title = note.get("title") or f"Internal Sales/CRM Note: {note.get('text', '')[:60]}"
        text = note.get("text", "").strip()
        if not text:
            continue
        impact = note.get("impact", "High")
        if impact not in ("High", "Medium", "Low"):
            impact = "High"

        if not database.signal_exists(company_id, f"internal://log/{hash(text) & 0xffffffff}", title):
            database.save_signal(
                company_id=company_id,
                source_id=internal_src_id,
                category="Internal",
                title=title[:160],
                summary=f"Internal Intelligence ({source_name}): Direct operational signal requiring executive alignment.",
                evidence_quote=text[:500],
                evidence_url=f"internal://{company_id}.internal/crm/{saved_count + 1}",
                business_impact=impact,
                relevance_score=9.4 if impact == "High" else 7.8
            )
            saved_count += 1

    return {
        "source_id": internal_src_id,
        "source_name": source_name,
        "ingested_count": saved_count
    }
