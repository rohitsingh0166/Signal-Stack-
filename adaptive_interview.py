"""
Adaptive Founder Interview Engine for Signal Stack.
Generates context-aware, 1-by-1 adaptive questions following a 10-pillar framework.
Adapts to founder's past answers and website research using LLM (Groq / Gemini)
with high-fidelity contextual fallbacks.
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional
import database
import llm_client

logger = logging.getLogger(__name__)

# 10-Pillar Executive Framework Definitions
PILLARS = [
    {
        "pillar_id": 1,
        "name": "Primary Business Lines & Revenue Models",
        "description": "How the business monetizes, core margin drivers, and fee structures.",
        "default_question": "What are your primary revenue streams today (e.g., student counseling fees vs university commission vs ancillary fintech), and which drives the highest gross margin?",
        "context_reason": "Baseline mapping of monetization mechanics and margin concentration."
    },
    {
        "pillar_id": 2,
        "name": "Highest-Value Customer Segments",
        "description": "Ideal customer profile (ICP), demographic distribution, and household tiers.",
        "default_question": "Which specific customer demographic generates 80% of your lifetime value (e.g., Tier-2/3 Indian engineering graduates targeting US/UK STEM programs vs Tier-1 undergraduate parents)?",
        "context_reason": "Calibrating the core ICP to detect demographic demand anomalies."
    },
    {
        "pillar_id": 3,
        "name": "Unmet Customer Needs & Objections",
        "description": "Recurring customer friction, sales bottlenecks, and parent objections.",
        "default_question": "What is the #1 recurring objection or unmet need that causes high-intent prospects to stall or walk away (e.g., non-collateral loan caps, visa interview anxiety)?",
        "context_reason": "Surfacing user sentiment and friction points for live forum tracking."
    },
    {
        "pillar_id": 4,
        "name": "Value Proposition vs Substitutes",
        "description": "Moat and unique differentiation against conventional or digital alternatives.",
        "default_question": "Why does a student or enterprise choose you over conventional offline agencies or self-service direct portals? What is your defensible operational moat?",
        "context_reason": "Evaluating value proposition durability against substitutes."
    },
    {
        "pillar_id": 5,
        "name": "Direct & Indirect Competitors",
        "description": "Top rivals, price competition, and predatory acquisition tactics.",
        "default_question": "Who are the top 3 competitors aggressively bidding against you (e.g., LeapScholar, LeverageEdu, ApplyBoard), and where are they outspending you?",
        "context_reason": "Configuring competitive radar for targeted press and product scraping."
    },
    {
        "pillar_id": 6,
        "name": "Regulatory & Policy Exposure",
        "description": "Immigration rules, foreign student permit caps, and visa work authorization.",
        "default_question": "What is your direct revenue vulnerability to international student visa caps (e.g., Canada IRCC limits, UK MAC review, US OPT shifts) and foreign currency remittance rules?",
        "context_reason": "Weighting regulatory signals by geographic revenue contribution."
    },
    {
        "pillar_id": 7,
        "name": "Material Business Threats",
        "description": "Macro risks, geopolitical friction, or existential blindspots.",
        "default_question": "What unexpected black-swan scenario or macro headwind keeps you up at night that could invalidate your unit economics over the next 18 months?",
        "context_reason": "Defining early-warning threshold triggers in live signal streams."
    },
    {
        "pillar_id": 8,
        "name": "6-12 Month Strategic Growth Priorities",
        "description": "Immediate product roadmap releases, geographical expansion, or partnerships.",
        "default_question": "What are your top 2 strategic growth initiatives over the next 6-12 months (e.g., launching German/Irish university desks, embedding instant loan APIs)?",
        "context_reason": "Aligning opportunity identification with executive roadmap focus."
    },
    {
        "pillar_id": 9,
        "name": "Internal Conversion & Funnel Friction",
        "description": "Internal CRM drop-offs, counselor bandwidth bottlenecks, or operational leaks.",
        "default_question": "Where does the sharpest conversion drop occur inside your sales and advisory funnel, and what operational constraint prevents you from fixing it today?",
        "context_reason": "Cross-referencing internal sales telemetry against external signals."
    },
    {
        "pillar_id": 10,
        "name": "Core Executive Decisions & Briefing Needs",
        "description": "C-suite strategic decisions the weekly intelligence report must empower.",
        "default_question": "What are the specific weekly strategic decisions (e.g., budget reallocation, market expansion, lender renegotiation) that your Monday briefing must directly inform?",
        "context_reason": "Tailoring executive summary takeaways and action recommendations."
    }
]


def _call_llm_for_question(
    company_name: str,
    company_data: Dict[str, Any],
    pillar: Dict[str, Any],
    answered_questions: List[Dict[str, Any]],
    api_key: str
) -> Optional[Dict[str, Any]]:
    """Calls Groq or Gemini to formulate an adaptive question referencing past answers."""
    prev_context = ""
    for a in answered_questions[-3:]:
        prev_context += f"- Q{a.get('question_number', '')} ({a.get('category', '')}): {a.get('question', '')}\n  Founder Answer: {a.get('answer', '')}\n"

    prompt = f"""You are an elite corporate strategy interviewer conducting an adaptive executive interview for {company_name}.
Website / Industry: {company_data.get('website', '')} | {company_data.get('industry', '')}
Verified Facts Extracted: {company_data.get('verified_facts', [])[:3]}
Known Assumptions: {company_data.get('assumptions', [])[:3]}

Current Pillar ({pillar['pillar_id']}/10): {pillar['name']}
Pillar Objective: {pillar['description']}

Recent Founder Answers:
{prev_context if prev_context else 'None yet (first question).'}

Instructions:
Formulate a sharp, highly specific question strictly for Pillar {pillar['pillar_id']}.
If past answers exist, explicitly reference an insight from the founder's earlier response to probe deeper.
Do NOT repeat past questions. Keep it executive-level and actionable.

Return valid raw JSON only:
{{
  "question": "The sharp question text",
  "category": "{pillar['name']}",
  "context_reason": "One-sentence strategic reason explaining why this question is being asked based on founder's prior statements."
}}
"""
    return llm_client.call_llm_json(
        system_prompt="You are a corporate intelligence interviewer.",
        user_prompt=prompt,
        temperature=0.3,
        max_tokens=800,
        timeout=15,
    )


def generate_next_question(
    company_name: str,
    company_data: Dict[str, Any],
    answered_questions: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Generates a context-aware question strictly one at a time.
    Follows the 10-pillar framework, never repeats, and adapts to prior answers.
    """
    answered_numbers = {a.get("question_number") for a in answered_questions if a.get("question_number")}
    
    # Determine the next unanswered pillar
    next_pillar = None
    for p in PILLARS:
        if p["pillar_id"] not in answered_numbers:
            next_pillar = p
            break

    if not next_pillar:
        # All 10 completed
        return {
            "question_number": 10,
            "question": "Interview completed. All 10 strategic pillars have been calibrated.",
            "category": "Complete",
            "context_reason": "All 10 core dimensions mapped."
        }

    q_num = next_pillar["pillar_id"]
    result = _call_llm_for_question(company_name, company_data, next_pillar, answered_questions, "")

    if not result:
        # Contextual default with company name and industry tailoring
        default_q = next_pillar["default_question"]
        ind = company_data.get("industry", "")
        if "meetuniversity" in company_name.lower():
            # Domain-tailored for MeetUniversity
            if q_num == 1:
                default_q = "Beyond university commission payouts (e.g. $2,200/student), what percentage of revenue comes from ancillary education loans and forex, and what are their gross margins?"
            elif q_num == 2:
                default_q = "How do Tier-2/3 Indian engineering graduates compare with Tier-1 metropolitan students in terms of counseling fee conversion and willingness to pay?"
            elif q_num == 6:
                default_q = "How severely have recent Canadian student permit caps and UK dependent visa bans impacted your active applicant pipeline?"
        
        result = {
            "question": default_q,
            "category": next_pillar["name"],
            "context_reason": next_pillar["context_reason"]
        }

    return {
        "question_number": q_num,
        "question": result.get("question", next_pillar["default_question"]),
        "category": result.get("category", next_pillar["name"]),
        "context_reason": result.get("context_reason", next_pillar["context_reason"])
    }


def summarize_interview_profile(company_id: str) -> Dict[str, Any]:
    """
    Aggregates all answered Q&As into an updated, structured 'Company Intelligence Profile'.
    Persists newly derived verified facts & assumptions into SQLite database.
    """
    company = database.get_company(company_id) or {}
    history = database.get_interview_history(company_id)
    
    facts = list(company.get("verified_facts", []))
    assumptions = list(company.get("assumptions", []))
    pillars_covered = []

    for item in history:
        cat = item.get("category", "General")
        pillars_covered.append(cat)
        ans = item.get("answer", "")
        if ans and "[Confidential" not in ans:
            # Extract actionable facts from founder statements
            snippet = f"Pillar {item.get('question_number')}: {ans[:140]}..."
            if snippet not in facts and len(facts) < 12:
                facts.append(snippet)
        elif "[Confidential" in ans:
            note = f"Founder marked {cat} as confidential; monitored via external intelligence."
            if note not in assumptions:
                assumptions.append(note)

    # Save back to SQLite
    database.save_company(
        name=company.get("name", company_id),
        website=company.get("website", ""),
        industry=company.get("industry", ""),
        verified_facts=facts,
        assumptions=assumptions,
        company_id=company_id
    )

    profile = {
        "company_id": company_id,
        "company_name": company.get("name", company_id),
        "website": company.get("website", ""),
        "industry": company.get("industry", ""),
        "completion_rate": f"{len(history)}/10",
        "pillars_covered": list(set(pillars_covered)),
        "verified_facts": facts,
        "assumptions": assumptions,
        "summary_statement": f"Executive intelligence profile calibrated across {len(history)} dimensions with {len(facts)} verified facts and {len(assumptions)} monitored hypotheses."
    }

    return profile


BASELINE_INTERVIEW_QA = [
    {"id": 1, "category": "ICP & Core Value Prop", "question": "What is the primary ICP (Ideal Customer Profile) that generates 80% of your customer lifetime value?", "sample_answer": "Tier-2 and Tier-3 Indian engineering and commerce graduates (21-25 yrs) pursuing STEM Masters in USA, UK, and Germany. Household income 12L-30L INR looking for end-to-end guidance from GRE/IELTS prep to visa & education loans."},
    {"id": 2, "category": "Acquisition & CAC", "question": "Which acquisition channels are currently scaling, and what is your blended customer acquisition cost (CAC)?", "sample_answer": "Blended CAC is approximately ₹14,500. Campus ambassador networks in 85 engineering colleges drive 45% of enrollments at 4x lower CAC than Google/Meta ads. Meta CPA has inflated by 28% over the past 6 months."},
    {"id": 3, "category": "Competitive Moat", "question": "How do you defend your pipeline against heavily funded aggregators like LeapScholar and LeverageEdu?", "sample_answer": "We don't try to outspend them on performance marketing. Our moat is direct university sub-agent representation with 320+ verified admissions departments and an AI copilot that cuts SOP review latency from 5 days to 20 minutes."},
    {"id": 4, "category": "Regulatory & Macro", "question": "What is your vulnerability to recent international student visa caps (e.g., Canada IRCC caps, UK dependent restrictions)?", "sample_answer": "Canada represents 18% of our applications; we are seeing a 30% drop in inquiries there. To counter this, we opened German and Irish public university desks which saw a 75% quarter-on-quarter surge."},
    {"id": 5, "category": "Unit Economics & Monetization", "question": "What are your monetization streams beyond university commissions (e.g., student counseling fees, loan commissions, forex, housing)?", "sample_answer": "University commission is 62% of revenue (avg $2,200 per enrolled student). Ancillary fintech (education loan origination + forex cards) is 28% with 85% gross margin. Test prep & visa filing fees contribute 10%."},
    {"id": 6, "category": "Product Roadmap", "question": "What are the top 2 product features scheduled for deployment in the next two quarters?", "sample_answer": "1. 'VisaVoice AI' - a real-time conversational agent simulating US F-1 visa consular officer interviews with voice tone and confidence scoring. 2. Automated transcript evaluation with US WES/ECE equivalency calculation."},
    {"id": 7, "category": "Retention & Churn", "question": "Where does customer drop-off most frequently occur in your funnel, and why?", "sample_answer": "The highest drop-off (42%) happens between offer letter receipt and visa filing. The root cause is collateral requirements for private loans and parents hesitant to pledge property."},
    {"id": 8, "category": "Geographic Expansion", "question": "Which destination markets are you actively exploring for inbound/outbound expansion?", "sample_answer": "Outbound: Expanding student origination to Vietnam and Indonesia where high school study-abroad interest is surging. Destination: France (target: 30,000 Indian students by 2030) and Dubai campus satellites."},
    {"id": 9, "category": "Strategic Alliances", "question": "What strategic partnerships are essential to protect your competitive positioning?", "sample_answer": "Exclusive tie-ups with regional engineering universities for joint credit recognition, and an API integration with HDFC Credila and Avanse for instant pre-approved in-principle loan sanction letters."},
    {"id": 10, "category": "Founder's Existential Blindspot", "question": "What is the #1 strategic risk or unexpected trend that keeps you awake at night?", "sample_answer": "If Western destination countries simultaneously curtail post-study work rights (like UK Graduate Route or US STEM OPT), the core ROI narrative for Indian middle-class parents collapses overnight. We must build alternative pathways (dual-country degrees & remote first year)."},
]
