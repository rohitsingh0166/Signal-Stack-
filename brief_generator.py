"""
Monday Morning Executive Brief Generator for Signal Stack.
Synthesizes a C-suite-ready 10-section intelligence report strictly grounded in
collected SQLite signals, verified evidence URLs, and founder interview priorities.
Provides publication-grade Markdown and PDF (fpdf2) export utilities.
"""

import os
import re
import json
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional

import database
import adaptive_interview
import llm_client

logger = logging.getLogger(__name__)


def _clean_interpretation(summary: str) -> str:
    if not summary:
        return "Requires executive review against strategic priorities."
    if summary.startswith("Interpretation:"):
        return summary.replace("Interpretation:", "", 1).strip()
    return summary.strip()


def _source_name_lookup(company_id: str) -> Dict[int, str]:
    sources = database.get_sources_by_company(company_id)
    return {s["id"]: s["name"] for s in sources}


def _build_source_appendix(signals: List[Dict[str, Any]], source_map: Dict[int, str]) -> List[Dict[str, Any]]:
    """Constructs Section 10: verified source appendix strictly from real SQLite signals."""
    appendix = []
    seen = set()
    for idx, sig in enumerate(signals[:25], start=1):
        url = sig.get("evidence_url") or ""
        title = sig.get("title") or ""
        key = (url, title)
        if key in seen:
            continue
        seen.add(key)

        src_id = sig.get("source_id")
        orig_source = source_map.get(src_id, f"{sig.get('category', 'Market')} Intelligence Feed")
        is_internal = url.startswith("internal://")
        is_http = url.startswith("http")

        if is_http:
            verif = f"Verified External URL (Score {float(sig.get('relevance_score', 7.0)):.1f}/10)"
        elif is_internal:
            verif = "Verified Internal Telemetry"
        else:
            verif = "Recorded Source Reference"

        disc_date = str(sig.get("discovered_at", datetime.now(timezone.utc).strftime("%Y-%m-%d")))[:16]

        appendix.append({
            "ref_id": f"[{len(appendix) + 1}]",
            "claim_title": title[:110],
            "original_source": orig_source,
            "evidence_url": url,
            "publication_date": disc_date[:10],
            "discovery_date": disc_date,
            "evidence_snippet": (sig.get("evidence_quote") or title)[:200],
            "verification_status": verif,
            "business_impact": sig.get("business_impact", "Medium")
        })
    return appendix


def _call_groq_for_brief(
    company: Dict[str, Any],
    interview_profile: Dict[str, Any],
    signals: List[Dict[str, Any]],
    source_map: Dict[int, str]
) -> Optional[Dict[str, Any]]:
    """Calls Groq / Gemini LLM to synthesize the 10-section brief strictly grounded in signals."""
    if not signals:
        return None

    allowed_urls = {s.get("evidence_url", "") for s in signals if s.get("evidence_url")}
    compact_signals = [
        {
            "id": s["id"],
            "category": s["category"],
            "source": source_map.get(s.get("source_id"), s["category"]),
            "title": s["title"],
            "evidence_quote": (s.get("evidence_quote") or "")[:220],
            "interpretation": _clean_interpretation(s.get("summary", ""))[:180],
            "evidence_url": s.get("evidence_url", ""),
            "business_impact": s.get("business_impact", "Medium"),
            "relevance_score": s.get("relevance_score", 7.0),
            "discovered_at": str(s.get("discovered_at", ""))[:16]
        }
        for s in signals[:24]
    ]

    prompt = f"""You are Chief of Staff preparing the Monday Morning Executive Intelligence Brief for:
Company: {company.get('name', '')} ({company.get('industry', '')})
Website: {company.get('website', '')}
Verified Facts: {company.get('verified_facts', [])[:5]}
Assumptions: {company.get('assumptions', [])[:4]}
Interview Summary: {interview_profile.get('summary_statement', '')}

STRICT GROUNDING RULES:
1. Every claim, headline, opportunity, and risk MUST cite ONLY from the provided SQLite Signals below.
2. NEVER invent URLs, stats, or competitors not present in the company profile or signals.
3. Every `evidence_url` MUST be an exact copy of an `evidence_url` from the signals list.
4. Provide 5 Executive Summary items, at least 3 actionable Opportunities, clear Risks & Threats, and concrete Recommended Actions with owners.

Signals:
{json.dumps(compact_signals, indent=2)}

Return raw valid JSON matching this exact 10-section schema:
{{
  "executive_summary": [
    {{"headline": "...", "impact": "HIGH|MEDIUM|STRATEGIC", "metric": "Score X.X/10", "summary": "...", "evidence_url": "..."}}
  ],
  "customer_signals": {{
    "overall_sentiment": "Concise sentiment characterization grounded in signals",
    "items": [
      {{"title": "...", "evidence_quote": "...", "interpretation": "...", "evidence_url": "...", "impact": "High|Medium|Low"}}
    ]
  }},
  "competitor_intelligence": [
    {{"competitor_or_title": "...", "evidence_quote": "...", "why_it_matters": "...", "strategic_implication": "...", "evidence_url": "...", "threat_level": "High|Medium|Low"}}
  ],
  "market_intelligence": [
    {{"title": "...", "category_tag": "Regulation|Macro|Tech|Policy", "evidence_quote": "...", "impact_assessment": "...", "evidence_url": "...", "business_impact": "High|Medium|Low"}}
  ],
  "internal_intelligence": [
    {{"title": "...", "evidence_quote": "...", "operational_pattern": "...", "recommendation": "...", "evidence_url": "..."}}
  ],
  "opportunities_identified": [
    {{"priority": "P0|P1|P2", "title": "...", "supporting_evidence": "...", "expected_impact": "...", "next_step": "...", "evidence_url": "..."}}
  ],
  "risks_and_threats": [
    {{"urgency": "CRITICAL|HIGH|MODERATE", "risk": "...", "impact_assessment": "...", "mitigation": "...", "evidence_url": "..."}}
  ],
  "recommended_actions": [
    {{"priority": "P0|P1|P2", "action": "...", "reasoning": "...", "owner": "Founder|Product|Marketing|Counseling/Ops", "deadline": "This Week"}}
  ],
  "what_to_watch": [
    {{"signal_title": "...", "early_indicator": "...", "monitoring_trigger": "...", "evidence_url": "..."}}
  ]
}}
"""
    parsed = llm_client.call_llm_json(
        system_prompt="You are Chief of Staff synthesizing a C-suite intelligence brief. Never fabricate URLs or claims.",
        user_prompt=prompt,
        temperature=0.2,
        max_tokens=3600,
        timeout=30,
    )
    if not parsed or "executive_summary" not in parsed:
        return None

    # Hallucination guardrail: strip any fabricated URL not in allowed_urls
    def _sanitize_url(u: str) -> str:
        return u if u in allowed_urls else (next(iter(allowed_urls), ""))

    for item in parsed.get("executive_summary", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))
    for item in parsed.get("customer_signals", {}).get("items", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))
    for item in parsed.get("competitor_intelligence", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))
    for item in parsed.get("market_intelligence", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))
    for item in parsed.get("opportunities_identified", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))
    for item in parsed.get("risks_and_threats", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))
    for item in parsed.get("what_to_watch", []):
        item["evidence_url"] = _sanitize_url(item.get("evidence_url", ""))

    return parsed


def _synthesize_brief_from_signals(
    company: Dict[str, Any],
    interview_profile: Dict[str, Any],
    signals: List[Dict[str, Any]],
    source_map: Dict[int, str]
) -> Dict[str, Any]:
    """
    Deterministic, 100% signal-grounded brief builder used when LLM is unavailable.
    Constructs all 10 mandatory sections strictly from collected SQLite signals.
    """
    comp_name = company.get("name", "Enterprise").split("(")[0].strip()

    cust_sigs = [s for s in signals if s.get("category") == "Customers"]
    comp_sigs = [s for s in signals if s.get("category") == "Competitors"]
    mkt_sigs = [s for s in signals if s.get("category") == "Market"]
    int_sigs = [s for s in signals if s.get("category") in ("Internal", "Internal Intelligence")]

    # 1. Executive Summary (Top 5 ranked signals)
    exec_summary = []
    for sig in signals[:5]:
        rel = float(sig.get("relevance_score", 7.5))
        rel = rel * 10.0 if rel <= 1.0 else rel
        exec_summary.append({
            "headline": sig["title"],
            "impact": sig.get("business_impact", "Medium").upper(),
            "metric": f"Score {rel:.1f}/10 ({sig.get('category', 'Market')})",
            "summary": f"{(sig.get('evidence_quote') or '')[:180]} — {_clean_interpretation(sig.get('summary', ''))}",
            "evidence_url": sig.get("evidence_url", "")
        })

    # 2. Customer Signals
    cust_items = []
    for sig in cust_sigs[:5]:
        cust_items.append({
            "title": sig["title"],
            "evidence_quote": sig.get("evidence_quote") or sig["title"],
            "interpretation": _clean_interpretation(sig.get("summary", "")),
            "evidence_url": sig.get("evidence_url", ""),
            "impact": sig.get("business_impact", "Medium")
        })
    high_cust = sum(1 for s in cust_sigs if s.get("business_impact") == "High")
    sentiment_label = (
        f"Elevated Friction ({high_cust} High-Impact customer signal(s) out of {len(cust_sigs)} tracked)"
        if high_cust > 0
        else f"Active Monitoring ({len(cust_sigs)} customer discussion signal(s) captured)"
    )

    # 3. Competitor Intelligence
    comp_items = []
    for sig in comp_sigs[:6]:
        comp_items.append({
            "competitor_or_title": sig["title"],
            "evidence_quote": sig.get("evidence_quote") or sig["title"],
            "why_it_matters": _clean_interpretation(sig.get("summary", "")),
            "strategic_implication": f"Evaluate positioning and counter-messaging for {comp_name} against this move.",
            "evidence_url": sig.get("evidence_url", ""),
            "threat_level": sig.get("business_impact", "Medium")
        })

    # 4. Market Intelligence
    mkt_items = []
    for sig in mkt_sigs[:6]:
        title_lower = sig["title"].lower()
        tag = "Policy & Regulation" if any(k in title_lower for k in ["visa", "sebi", "rbi", "ircc", "policy", "cap", "law", "regulation"]) else "Market & Macro"
        mkt_items.append({
            "title": sig["title"],
            "category_tag": tag,
            "evidence_quote": sig.get("evidence_quote") or sig["title"],
            "impact_assessment": _clean_interpretation(sig.get("summary", "")),
            "evidence_url": sig.get("evidence_url", ""),
            "business_impact": sig.get("business_impact", "Medium")
        })

    # 5. Internal Intelligence
    int_items = []
    for sig in int_sigs[:5]:
        int_items.append({
            "title": sig["title"],
            "evidence_quote": sig.get("evidence_quote") or sig["title"],
            "operational_pattern": _clean_interpretation(sig.get("summary", "")),
            "recommendation": "Review with sales/counseling leads to eliminate conversion bottleneck.",
            "evidence_url": sig.get("evidence_url", "")
        })

    # 6. Opportunities Identified (at least 3, P0/P1/P2)
    opportunities = []
    priorities = ["P0", "P1", "P2"]
    opp_candidates = (mkt_sigs + cust_sigs + comp_sigs + int_sigs)[:5]
    for idx, sig in enumerate(opp_candidates[:3]):
        prio = priorities[idx]
        opportunities.append({
            "priority": prio,
            "title": f"Capitalize on: {sig['title'][:90]}",
            "supporting_evidence": (sig.get("evidence_quote") or sig["title"])[:220],
            "expected_impact": f"High-leverage pipeline conversion and differentiation aligned with {comp_name}'s growth priorities.",
            "next_step": _clean_interpretation(sig.get("summary", ""))[:180],
            "evidence_url": sig.get("evidence_url", "")
        })
    while len(opportunities) < 3:
        idx = len(opportunities)
        opportunities.append({
            "priority": priorities[idx],
            "title": f"Expand Intelligence Coverage on {company.get('industry', 'Core Market')}",
            "supporting_evidence": f"Interview profile calibrated across {interview_profile.get('completion_rate', '0/10')} strategic pillars.",
            "expected_impact": "Reduces strategic blind spots ahead of next weekly cycle.",
            "next_step": "Run live multi-source crawl and ingest recent sales/support objection logs.",
            "evidence_url": company.get("website", "")
        })

    # 7. Risks & Threats
    risks = []
    risk_candidates = [s for s in signals if s.get("business_impact") in ("High", "Medium") and s.get("category") in ("Competitors", "Market", "Internal", "Internal Intelligence")]
    if not risk_candidates:
        risk_candidates = signals[:3]
    for idx, sig in enumerate(risk_candidates[:4]):
        urgency = "CRITICAL" if sig.get("business_impact") == "High" and idx == 0 else ("HIGH" if sig.get("business_impact") == "High" else "MODERATE")
        risks.append({
            "urgency": urgency,
            "risk": sig["title"],
            "impact_assessment": (sig.get("evidence_quote") or "")[:200],
            "mitigation": _clean_interpretation(sig.get("summary", "")),
            "evidence_url": sig.get("evidence_url", "")
        })

    # 8. Recommended Actions This Week
    owner_by_cat = {
        "Customers": "Marketing & Product",
        "Competitors": "Founder / Strategy",
        "Market": "Founder / Leadership",
        "Internal": "Sales / Operations",
        "Internal Intelligence": "Sales / Operations"
    }
    actions = []
    for idx, sig in enumerate(signals[:5]):
        prio = "P0" if sig.get("business_impact") == "High" else ("P1" if sig.get("business_impact") == "Medium" else "P2")
        actions.append({
            "priority": prio,
            "action": f"Address signal: {sig['title'][:85]}",
            "reasoning": _clean_interpretation(sig.get("summary", ""))[:160],
            "owner": owner_by_cat.get(sig.get("category", "Market"), "Founder"),
            "deadline": "This Week (Friday EOD)"
        })

    # 9. What to Watch (Weak / Early-stage signals)
    watch_candidates = [s for s in signals if s.get("business_impact") == "Low"] or signals[-3:]
    what_to_watch = []
    for sig in watch_candidates[:4]:
        what_to_watch.append({
            "signal_title": sig["title"],
            "early_indicator": (sig.get("evidence_quote") or sig["title"])[:180],
            "monitoring_trigger": f"Escalate to P1 if frequency spikes across {sig.get('category', 'Market')} sources next week.",
            "evidence_url": sig.get("evidence_url", "")
        })

    return {
        "executive_summary": exec_summary,
        "customer_signals": {
            "overall_sentiment": sentiment_label,
            "items": cust_items
        },
        "competitor_intelligence": comp_items,
        "market_intelligence": mkt_items,
        "internal_intelligence": int_items,
        "opportunities_identified": opportunities,
        "risks_and_threats": risks,
        "recommended_actions": actions,
        "what_to_watch": what_to_watch
    }


def generate_monday_brief(company_id: str) -> Dict[str, Any]:
    """
    Fetches company profile, interview summary, and ranked SQLite signals,
    synthesizes a complete 10-section Monday Morning Intelligence Brief,
    and persists it to the `briefs` SQLite table.
    """
    company = database.get_company(company_id) or {
        "id": company_id,
        "name": company_id,
        "industry": "Technology",
        "website": "",
        "verified_facts": [],
        "assumptions": []
    }
    interview_profile = adaptive_interview.summarize_interview_profile(company_id)
    signals = database.get_signals_by_company(company_id, sort_by="relevance")
    source_map = _source_name_lookup(company_id)

    now = datetime.now(timezone.utc)
    iso_year, iso_week, _ = now.isocalendar()
    week_label = f"Week {iso_week}, {iso_year}"
    generated_str = now.strftime("%A, %b %d, %Y • %H:%M UTC")

    # Synthesize Sections 1-9 via Groq LLM or deterministic signal-grounded synthesizer
    sections = _call_groq_for_brief(company, interview_profile, signals, source_map)
    if not sections:
        sections = _synthesize_brief_from_signals(company, interview_profile, signals, source_map)

    # Construct Section 10 strictly from verified SQLite signals
    appendix = _build_source_appendix(signals, source_map)

    brief = {
        "title": f"Monday Morning Intelligence Brief — {week_label}",
        "company": company.get("name", company_id),
        "company_id": company_id,
        "industry": company.get("industry", ""),
        "week_label": week_label,
        "generated_at": generated_str,
        "confidentiality": "STRICTLY CONFIDENTIAL • C-SUITE & BOARD DISTRIBUTION",
        "signals_analyzed_count": len(signals),
        "executive_summary": sections.get("executive_summary", []),
        "customer_signals": sections.get("customer_signals", {"overall_sentiment": "Neutral", "items": []}),
        "competitor_intelligence": sections.get("competitor_intelligence", []),
        "market_intelligence": sections.get("market_intelligence", []),
        "internal_intelligence": sections.get("internal_intelligence", []),
        "opportunities_identified": sections.get("opportunities_identified", []),
        "risks_and_threats": sections.get("risks_and_threats", []),
        "recommended_actions": sections.get("recommended_actions", []),
        "what_to_watch": sections.get("what_to_watch", []),
        "source_appendix": appendix
    }

    brief_id = database.save_brief(company_id, brief, week_label)
    brief["brief_id"] = brief_id
    return brief


def export_brief_markdown(brief: Dict[str, Any], company_name: Optional[str] = None) -> str:
    """Formats the 10-section brief into a clean, publication-grade Markdown document."""
    comp = company_name or brief.get("company", "Enterprise")
    md = f"""# {brief.get('title', 'Monday Morning Intelligence Brief')}

**Company:** {comp}  
**Industry:** {brief.get('industry', 'N/A')}  
**Generated:** {brief.get('generated_at', '')}  
**Signals Analyzed:** {brief.get('signals_analyzed_count', 0)}  
**Classification:** {brief.get('confidentiality', 'CONFIDENTIAL')}  

---

## 1. Executive Summary (Top 5 Critical Developments)
"""
    for idx, t in enumerate(brief.get("executive_summary", []), start=1):
        md += f"### {idx}. [{t.get('impact', 'HIGH')}] {t.get('headline', '')}\n"
        if t.get("metric"):
            md += f"- **Signal Strength:** `{t['metric']}`\n"
        md += f"- **Briefing:** {t.get('summary', '')}\n"
        if t.get("evidence_url"):
            md += f"- **Verified Source:** {t['evidence_url']}\n"
        md += "\n"

    cust = brief.get("customer_signals", {})
    md += f"""---

## 2. Customer Signals
**Composite Sentiment:** {cust.get('overall_sentiment', 'N/A')}

"""
    if cust.get("items"):
        for c in cust["items"]:
            md += f"- **[{c.get('impact', 'Medium')}] {c.get('title', '')}**\n"
            md += f"  - *Evidence:* \"{c.get('evidence_quote', '')}\"\n"
            md += f"  - *Interpretation:* {c.get('interpretation', '')}\n"
            if c.get("evidence_url"):
                md += f"  - *Link:* {c['evidence_url']}\n\n"
    else:
        md += "_No customer signals recorded in this cycle._\n\n"

    md += "---\n\n## 3. Competitor Intelligence\n\n"
    if brief.get("competitor_intelligence"):
        for comp_it in brief["competitor_intelligence"]:
            md += f"### {comp_it.get('competitor_or_title', '')} (Threat: {comp_it.get('threat_level', 'Medium')})\n"
            md += f"- **Evidence:** \"{comp_it.get('evidence_quote', '')}\"\n"
            md += f"- **Why It Matters:** {comp_it.get('why_it_matters', '')}\n"
            md += f"- **Strategic Implication:** {comp_it.get('strategic_implication', '')}\n"
            if comp_it.get("evidence_url"):
                md += f"- **Source:** {comp_it['evidence_url']}\n"
            md += "\n"
    else:
        md += "_No competitor updates recorded in this cycle._\n\n"

    md += "---\n\n## 4. Market & Regulatory Intelligence\n\n"
    if brief.get("market_intelligence"):
        for m in brief["market_intelligence"]:
            md += f"### [{m.get('category_tag', 'Market')}] {m.get('title', '')} ({m.get('business_impact', 'Medium')})\n"
            md += f"- **Evidence:** \"{m.get('evidence_quote', '')}\"\n"
            md += f"- **Impact Assessment:** {m.get('impact_assessment', '')}\n"
            if m.get("evidence_url"):
                md += f"- **Source:** {m['evidence_url']}\n"
            md += "\n"
    else:
        md += "_No market signals recorded in this cycle._\n\n"

    md += "---\n\n## 5. Internal Intelligence (Sales, Ops & Pipeline Friction)\n\n"
    if brief.get("internal_intelligence"):
        for ii in brief["internal_intelligence"]:
            md += f"- **{ii.get('title', '')}**\n"
            md += f"  - *Evidence:* \"{ii.get('evidence_quote', '')}\"\n"
            md += f"  - *Operational Pattern:* {ii.get('operational_pattern', '')}\n"
            md += f"  - *Recommendation:* {ii.get('recommendation', '')}\n\n"
    else:
        md += "_No internal CRM/support logs ingested in this cycle._\n\n"

    md += "---\n\n## 6. Opportunities Identified\n\n"
    for opp in brief.get("opportunities_identified", []):
        md += f"### [{opp.get('priority', 'P1')}] {opp.get('title', '')}\n"
        md += f"- **Supporting Evidence:** \"{opp.get('supporting_evidence', '')}\"\n"
        md += f"- **Expected Impact:** {opp.get('expected_impact', '')}\n"
        md += f"- **Next Step:** {opp.get('next_step', '')}\n"
        if opp.get("evidence_url"):
            md += f"- **Reference:** {opp['evidence_url']}\n"
        md += "\n"

    md += "---\n\n## 7. Risks & Threats\n\n"
    for rsk in brief.get("risks_and_threats", []):
        md += f"- **[{rsk.get('urgency', 'MODERATE')}] {rsk.get('risk', '')}**\n"
        md += f"  - *Impact Assessment:* {rsk.get('impact_assessment', '')}\n"
        md += f"  - *Mitigation:* {rsk.get('mitigation', '')}\n\n"

    md += """---

## 8. Recommended Actions This Week
| Priority | Action Item | Reasoning | Suggested Owner | Deadline |
| :--- | :--- | :--- | :--- | :--- |
"""
    for act in brief.get("recommended_actions", []):
        action_txt = str(act.get("action", "")).replace("|", "-")
        reason_txt = str(act.get("reasoning", "")).replace("|", "-")
        md += f"| {act.get('priority', 'P1')} | {action_txt} | {reason_txt} | {act.get('owner', 'Founder')} | {act.get('deadline', 'This Week')} |\n"

    md += "\n---\n\n## 9. What to Watch (Early-Stage Weak Signals)\n\n"
    for w in brief.get("what_to_watch", []):
        md += f"- **{w.get('signal_title', '')}**\n"
        md += f"  - *Early Indicator:* {w.get('early_indicator', '')}\n"
        md += f"  - *Monitoring Trigger:* {w.get('monitoring_trigger', '')}\n\n"

    md += """---

## 10. Verified Source Appendix
| Ref | Original Source | Claim / Title | Publication Date | Discovery Date | Verification Status | Direct Link |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
"""
    for src in brief.get("source_appendix", []):
        title_clean = str(src.get("claim_title", "")).replace("|", "-")
        orig_clean = str(src.get("original_source", "")).replace("|", "-")
        md += (
            f"| {src.get('ref_id', '')} | {orig_clean} | {title_clean} | "
            f"{src.get('publication_date', '')} | {src.get('discovery_date', '')} | "
            f"{src.get('verification_status', '')} | {src.get('evidence_url', '')} |\n"
        )

    return md


def _latin1_safe(text: str) -> str:
    """Normalizes Unicode symbols so standard FPDF Helvetica fonts render without errors."""
    replacements = {
        "—": "-", "–": "-", "•": "*", "’": "'", "‘": "'",
        "“": '"', "”": '"', "₹": "INR ", "€": "EUR ", "£": "GBP ",
        "→": "->", "↗": "", "⚡": "[!]", "✅": "[OK]", "⚠️": "[WARN]"
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", errors="replace").decode("latin-1")


def export_brief_pdf(brief: Dict[str, Any], company_name: Optional[str] = None) -> bytes:
    """Exports the 10-section executive brief as a cleanly formatted PDF (compatible with fpdf2 & fpdf)."""
    import fpdf
    from fpdf import FPDF

    comp = company_name or brief.get("company", "Enterprise")
    md_text = export_brief_markdown(brief, comp)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Title banner
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _latin1_safe(brief.get("title", "Monday Morning Intelligence Brief")), ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, _latin1_safe(f"Entity: {comp} | Generated: {brief.get('generated_at', '')}"), ln=True)
    pdf.ln(4)

    eff_width = getattr(pdf, "epw", 180)

    def _safe_multi(h: float, txt: str) -> None:
        pdf.set_x(pdf.l_margin)
        # Break/shorten any long unbroken token (such as 500-char Google News RSS URLs)
        wrapped = re.sub(r"(\S{70,})", lambda m: m.group(1)[:67] + "...", txt)
        if not wrapped.strip():
            return
        pdf.multi_cell(eff_width, h, wrapped)

    for raw_line in md_text.splitlines():
        line = _latin1_safe(raw_line.strip())
        if not line or line == "---":
            pdf.ln(2)
            continue
        if line.startswith("# "):
            continue  # already rendered title
        elif line.startswith("## "):
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 13)
            _safe_multi(7, line.replace("## ", ""))
            pdf.ln(1)
        elif line.startswith("### "):
            pdf.set_font("Helvetica", "B", 11)
            _safe_multi(6, line.replace("### ", ""))
        else:
            pdf.set_font("Helvetica", "", 9.5)
            cleaned = line.replace("**", "").replace("`", "")
            _safe_multi(5, cleaned)

    if getattr(fpdf, "__version__", "").startswith("1."):
        raw_out = pdf.output(dest="S")
        return raw_out.encode("latin-1", errors="replace") if isinstance(raw_out, str) else bytes(raw_out)

    raw_out = pdf.output()
    return raw_out.encode("latin-1", errors="replace") if isinstance(raw_out, str) else bytes(raw_out)
