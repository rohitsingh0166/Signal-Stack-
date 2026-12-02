"""
Tab 4: Monday Morning Executive Brief
C-Suite formatted 10-section executive report viewer backed by brief_generator.py and SQLite.
Features:
- On-demand brief synthesis from crawled SQLite signals
- Historical Brief selector to inspect and compare past weeks
- All 10 mandatory sections with priority/urgency/owner tags & clickable Source Appendix
- Markdown (.md) and PDF (.pdf) downloads
"""

import streamlit as st
import pandas as pd
import database
import brief_generator
from styles import render_html


def _normalize_brief_schema(raw_brief: dict) -> dict:
    """Normalizes legacy seeded briefs or modern 10-section briefs into a uniform 10-section schema."""
    if "executive_summary" in raw_brief:
        return raw_brief

    # Adapt legacy seeded brief cleanly so UI renders all 10 sections seamlessly
    cust = raw_brief.get("customer_signals", {})
    cust_items = [
        {
            "title": n.get("need", ""),
            "evidence_quote": n.get("evidence", ""),
            "interpretation": f"{n.get('frequency', '')} — {n.get('sentiment', '')}",
            "evidence_url": "",
            "impact": "High"
        }
        for n in cust.get("unmet_needs", [])
    ]

    comp_items = [
        {
            "competitor_or_title": c.get("competitor", ""),
            "evidence_quote": c.get("recent_move", ""),
            "why_it_matters": c.get("counter_strategy", ""),
            "strategic_implication": c.get("counter_strategy", ""),
            "evidence_url": "",
            "threat_level": c.get("threat_level", "Medium")
        }
        for c in raw_brief.get("competitor_intelligence", [])
    ]

    mkt_items = [
        {
            "title": m.get("region", ""),
            "category_tag": m.get("status", "Policy"),
            "evidence_quote": m.get("policy_update", ""),
            "impact_assessment": m.get("impact_on_meetuniv", ""),
            "evidence_url": "",
            "business_impact": "High" if "Favorable" in m.get("status", "") or "Unfavorable" in m.get("status", "") else "Medium"
        }
        for m in raw_brief.get("market_intelligence", [])
    ]

    opps = [
        {
            "priority": o.get("priority", "P1"),
            "title": o.get("title", ""),
            "supporting_evidence": o.get("strategic_rationale", ""),
            "expected_impact": o.get("potential_value", ""),
            "next_step": o.get("action", ""),
            "evidence_url": ""
        }
        for o in raw_brief.get("opportunities", [])
    ]

    risks = [
        {
            "urgency": r.get("level", "HIGH"),
            "risk": r.get("risk", ""),
            "impact_assessment": r.get("risk", ""),
            "mitigation": r.get("mitigation", ""),
            "evidence_url": ""
        }
        for r in raw_brief.get("risks_and_threats", [])
    ]

    actions = [
        {
            "priority": "P0" if idx == 0 else "P1",
            "action": a.get("action", ""),
            "reasoning": f"Deadline: {a.get('deadline', 'This Week')} ({a.get('status', 'Pending')})",
            "owner": a.get("owner", "Founder"),
            "deadline": a.get("deadline", "This Week")
        }
        for idx, a in enumerate(raw_brief.get("recommended_actions", []))
    ]

    appendix = [
        {
            "ref_id": f"[{idx+1}]",
            "claim_title": s.get("citation", ""),
            "original_source": s.get("verification", ""),
            "evidence_url": s.get("url", ""),
            "publication_date": "2026-06-01",
            "discovery_date": "2026-06-01",
            "evidence_snippet": s.get("citation", ""),
            "verification_status": s.get("status", "Verified"),
            "business_impact": "High"
        }
        for idx, s in enumerate(raw_brief.get("source_appendix", []))
    ]

    return {
        "title": raw_brief.get("title", "Monday Morning Intelligence Brief"),
        "company": raw_brief.get("company", "MeetUniversity"),
        "industry": "EdTech / Study Abroad",
        "week_label": "Week 23, 2026",
        "generated_at": raw_brief.get("generated_at", ""),
        "confidentiality": raw_brief.get("confidentiality", "STRICTLY CONFIDENTIAL"),
        "signals_analyzed_count": len(appendix),
        "executive_summary": raw_brief.get("executive_takeaways", []),
        "customer_signals": {"overall_sentiment": cust.get("overall_sentiment", "Guarded Optimism"), "items": cust_items},
        "competitor_intelligence": comp_items,
        "market_intelligence": mkt_items,
        "internal_intelligence": [],
        "opportunities_identified": opps,
        "risks_and_threats": risks,
        "recommended_actions": actions,
        "what_to_watch": [],
        "source_appendix": appendix
    }


def render_tab_brief():
    """Renders the 10-section Monday Morning Executive Brief tab."""
    active_company_id = st.session_state.get("active_company_id", "meetuniversity")
    company_info = database.get_company(active_company_id) or {"id": active_company_id, "name": active_company_id}
    company_name = company_info.get("name", active_company_id)

    # -------------------------------------------------------------
    # Top Control Bar: Generate Fresh Brief + Historical Selector
    # -------------------------------------------------------------
    ctrl_col1, ctrl_col2 = st.columns([4, 6])
    with ctrl_col1:
        if st.button("⚡ Generate Fresh Monday Morning Brief", type="primary", use_container_width=True):
            with st.spinner("Synthesizing 10-section C-Suite Brief from SQLite signals & interview profile..."):
                new_brief = brief_generator.generate_monday_brief(active_company_id)
            st.success(f"Generated Brief #{new_brief.get('brief_id')} ({new_brief.get('week_label')}) and archived in SQLite!")
            st.rerun()

    history_briefs = database.get_briefs_by_company(active_company_id)
    selected_brief_record = None

    with ctrl_col2:
        if history_briefs:
            options = {
                f"Brief #{b['id']} — {b['week_label']} (Generated {str(b['generated_at'])[:16]})": b
                for b in history_briefs
            }
            chosen_label = st.selectbox(
                "Historical Brief Archive",
                options=list(options.keys()),
                label_visibility="collapsed",
                key=f"brief_history_select_{active_company_id}"
            )
            selected_brief_record = options[chosen_label]
        else:
            st.info(f"No archived briefs yet for '{company_name}'. Click 'Generate Fresh Monday Morning Brief' to synthesize one from crawled signals.")
            return

    brief = _normalize_brief_schema(selected_brief_record["brief_data"])
    brief_id_label = f"SQLite Brief #{selected_brief_record['id']} • {selected_brief_record['week_label']}"

    # -------------------------------------------------------------
    # Header Banner & Export Buttons (.md + .pdf)
    # -------------------------------------------------------------
    st.markdown(
        f"""
        <div class="executive-header">
            <div>
                <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 4px;">
                    <span style="background: #FEF2F2; color: #B91C1C; border: 1px solid #FECACA; font-size: 0.72rem; font-weight: 800; padding: 2px 8px; border-radius: 4px; letter-spacing: 0.08em;">
                        STRICTLY CONFIDENTIAL
                    </span>
                    <span style="font-size: 0.76rem; color: #64748B; font-family: monospace;">
                        {brief.get('generated_at', '')}
                    </span>
                    <span style="font-size: 0.72rem; color: #047857; font-family: monospace; background: #ECFDF5; border: 1px solid #A7F3D0; padding: 2px 6px; border-radius: 4px;">
                        {brief_id_label}
                    </span>
                </div>
                <h1 style="font-size: 1.65rem; font-weight: 800; color: #0F172A; margin: 0;">
                    {brief.get('title', 'Monday Morning Intelligence Brief')}
                </h1>
                <div style="font-size: 0.85rem; color: #475569; margin-top: 4px;">
                    Prepared for: <strong style="color: #1D4ED8;">Executive Leadership & Board</strong> • {company_name} ({brief.get('signals_analyzed_count', 0)} Signals Analyzed)
                </div>
            </div>
            <div>
                <span class="status-pill online">
                    <span class="status-dot"></span> Verified Grounded Report
                </span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    md_content = brief_generator.export_brief_markdown(brief, company_name)
    pdf_bytes = brief_generator.export_brief_pdf(brief, company_name)

    d_col1, d_col2, d_spacer = st.columns([3, 3, 6])
    with d_col1:
        st.download_button(
            label="📄 Download Brief (.md)",
            data=md_content,
            file_name=f"{active_company_id}_monday_brief_{selected_brief_record['id']}.md",
            mime="text/markdown",
            use_container_width=True
        )
    with d_col2:
        st.download_button(
            label="📕 Download Brief (.pdf)",
            data=pdf_bytes,
            file_name=f"{active_company_id}_monday_brief_{selected_brief_record['id']}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 1: Executive Summary (Top 5 Critical Developments)
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #2563EB; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">1. Executive Summary (Top 5 Critical Developments)</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    for idx, t in enumerate(brief.get("executive_summary", []), start=1):
        imp = str(t.get("impact", "HIGH")).upper()
        if "HIGH" in imp or "THREAT" in imp:
            color, bg_tint, border_cls = "#B91C1C", "#FEF2F2", "threat"
        elif "POSITIVE" in imp or "CRIT" in imp:
            color, bg_tint, border_cls = "#047857", "#ECFDF5", "critical"
        elif "STRATEGIC" in imp:
            color, bg_tint, border_cls = "#6D28D9", "#F5F3FF", "strategic"
        else:
            color, bg_tint, border_cls = "#B45309", "#FFFBEB", "efficiency"

        link_html = f'<a href="{t["evidence_url"]}" target="_blank" style="color: #2563EB; text-decoration: none; font-size: 0.75rem; font-weight: 600;">🔗 Source &nearr;</a>' if str(t.get("evidence_url", "")).startswith("http") else ""

        render_html(
            f"""
            <div class="takeaway-box {border_cls}">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <span style="font-size: 0.72rem; font-weight: 800; color: {color}; background: {bg_tint}; border: 1px solid {color}44; padding: 2px 7px; border-radius: 4px;">
                            {imp}
                        </span>
                        <span style="font-size: 0.78rem; font-weight: 700; color: #0F172A; font-family: monospace;">#{idx}</span>
                        {link_html}
                    </div>
                    <span style="font-size: 0.78rem; font-weight: 700; color: {color}; font-family: monospace; background: {bg_tint}; border: 1px solid {color}33; padding: 2px 8px; border-radius: 4px;">
                        {t.get('metric', '')}
                    </span>
                </div>
                <div style="font-size: 1.02rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">
                    {t.get('headline', '')}
                </div>
                <div style="font-size: 0.84rem; color: #334155; line-height: 1.45;">
                    {t.get('summary', '')}
                </div>
            </div>
            """
        )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 2: Customer Signals
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #059669; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">2. Customer Signals & Unmet Needs</h3>
        </div>
        """,
        unsafe_allow_html=True
    )
    cust = brief.get("customer_signals", {})
    st.markdown(
        f"""
        <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 14px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;">
            <div>
                <span style="font-size: 0.76rem; color: #64748B; text-transform: uppercase; font-weight: 700;">Composite Sentiment:</span>
                <span style="font-size: 0.88rem; font-weight: 700; color: #047857; margin-left: 8px;">{cust.get('overall_sentiment', 'Active Monitoring')}</span>
            </div>
            <span class="status-pill online"><span class="status-dot"></span> {len(cust.get('items', []))} Signals</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    if cust.get("items"):
        cols = st.columns(min(len(cust["items"]), 3))
        for idx, c in enumerate(cust["items"][:6]):
            with cols[idx % len(cols)]:
                link_h = f'<a href="{c["evidence_url"]}" target="_blank" style="color: #2563EB; font-size: 0.72rem; text-decoration: none; font-weight: 600;">Verified Source &nearr;</a>' if str(c.get("evidence_url", "")).startswith("http") else ""
                render_html(
                    f"""
                    <div class="intel-card">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
                            <span class="badge badge-p1">{c.get('impact', 'Medium')}</span>
                            {link_h}
                        </div>
                        <div style="font-size: 0.94rem; font-weight: 700; color: #0F172A; margin-bottom: 6px;">{c.get('title', '')}</div>
                        <div style="font-size: 0.78rem; color: #334155; font-style: italic; background: #F8FAFC; padding: 8px; border-radius: 6px; border-left: 2px solid #059669; margin-bottom: 6px;">
                            "{c.get('evidence_quote', '')}"
                        </div>
                        <div style="font-size: 0.78rem; color: #1D4ED8;">{c.get('interpretation', '')}</div>
                    </div>
                    """
                )
    else:
        st.caption("No customer signals captured yet for this cycle. Run a Live Crawl in Tab 3 to collect fresh customer threads.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 3: Competitor Intelligence
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #DC2626; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">3. Competitor Intelligence</h3>
        </div>
        """,
        unsafe_allow_html=True
    )
    comp_items = brief.get("competitor_intelligence", [])
    if comp_items:
        cc1, cc2 = st.columns(2)
        for idx, comp in enumerate(comp_items):
            target = cc1 if idx % 2 == 0 else cc2
            t_lvl = comp.get("threat_level", "Medium")
            t_color, t_bg = ("#B91C1C", "#FEF2F2") if t_lvl == "High" else ("#B45309", "#FFFBEB")
            link_h = f'<a href="{comp["evidence_url"]}" target="_blank" style="color: #2563EB; font-size: 0.72rem; text-decoration: none; font-weight: 600;">🔗 Source &nearr;</a>' if str(comp.get("evidence_url", "")).startswith("http") else ""
            with target:
                st.markdown(
                    f"""
                    <div class="intel-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                            <span style="font-size: 0.98rem; font-weight: 800; color: #0F172A;">{comp.get('competitor_or_title', '')}</span>
                            <span style="font-size: 0.7rem; font-weight: 700; color: {t_color}; background: {t_bg}; border: 1px solid {t_color}44; padding: 2px 7px; border-radius: 4px;">
                                THREAT: {t_lvl.upper()}
                            </span>
                        </div>
                        <div style="font-size: 0.8rem; color: #334155; font-style: italic; margin-bottom: 6px;">
                            "{comp.get('evidence_quote', '')}" {link_h}
                        </div>
                        <div style="background: #EFF6FF; border-left: 3px solid #2563EB; padding: 8px 10px; border-radius: 0 6px 6px 0; font-size: 0.78rem; color: #1E3A8A;">
                            <strong>Why It Matters:</strong> {comp.get('why_it_matters', '')}<br/>
                            <strong>Implication:</strong> {comp.get('strategic_implication', '')}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
    else:
        st.caption("No competitor movements recorded in this cycle.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 4 & 5: Market Intelligence & Internal Intelligence
    # -------------------------------------------------------------
    col_mkt, col_int = st.columns(2)
    with col_mkt:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                <div style="background: #2563EB; width: 4px; height: 18px; border-radius: 2px;"></div>
                <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">4. Market & Regulatory Intelligence</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        mkt_items = brief.get("market_intelligence", [])
        if mkt_items:
            for m in mkt_items[:5]:
                link_h = f'<a href="{m["evidence_url"]}" target="_blank" style="color: #2563EB; font-size: 0.72rem; text-decoration: none; font-weight: 600;">🔗 Source &nearr;</a>' if str(m.get("evidence_url", "")).startswith("http") else ""
                st.markdown(
                    f"""
                    <div class="intel-card">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                            <span style="font-size: 0.7rem; font-weight: 700; color: #1D4ED8; background: #EFF6FF; border: 1px solid #BFDBFE; padding: 2px 6px; border-radius: 4px;">{m.get('category_tag', 'Market')}</span>
                            {link_h}
                        </div>
                        <div style="font-size: 0.92rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">{m.get('title', '')}</div>
                        <div style="font-size: 0.78rem; color: #475569; margin-bottom: 4px;">"{m.get('evidence_quote', '')[:180]}"</div>
                        <div style="font-size: 0.78rem; color: #1D4ED8;"><strong>Impact:</strong> {m.get('impact_assessment', '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.caption("No market/regulatory developments recorded.")

    with col_int:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                <div style="background: #7C3AED; width: 4px; height: 18px; border-radius: 2px;"></div>
                <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">5. Internal Intelligence (Sales & Ops)</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        int_items = brief.get("internal_intelligence", [])
        if int_items:
            for ii in int_items[:5]:
                st.markdown(
                    f"""
                    <div class="intel-card">
                        <div style="font-size: 0.92rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">{ii.get('title', '')}</div>
                        <div style="font-size: 0.78rem; color: #475569; font-style: italic; margin-bottom: 4px;">"{ii.get('evidence_quote', '')}"</div>
                        <div style="font-size: 0.78rem; color: #6D28D9;"><strong>Pattern:</strong> {ii.get('operational_pattern', '')}</div>
                        <div style="font-size: 0.76rem; color: #047857; margin-top: 4px;"><strong>Action:</strong> {ii.get('recommendation', '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.info("No internal sales/CRM logs ingested yet. Upload or paste internal notes in Tab 2 to populate this section.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 6 & 7: Opportunities (P0/P1/P2) & Risks/Threats
    # -------------------------------------------------------------
    col_opp, col_rsk = st.columns(2)
    with col_opp:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                <div style="background: #059669; width: 4px; height: 18px; border-radius: 2px;"></div>
                <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">6. Opportunities Identified</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        for opp in brief.get("opportunities_identified", []):
            prio = opp.get("priority", "P1")
            p_cls = f"badge-{prio.lower()}" if prio.lower() in ("p0", "p1", "p2") else "badge-p1"
            st.markdown(
                f"""
                <div class="intel-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span class="badge {p_cls}">{prio} PRIORITY</span>
                        <span style="font-size: 0.76rem; color: #047857; font-weight: 700;">{opp.get('expected_impact', '')[:55]}</span>
                    </div>
                    <div style="font-size: 0.96rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">{opp.get('title', '')}</div>
                    <div style="font-size: 0.78rem; color: #475569; margin-bottom: 6px;"><strong>Evidence:</strong> "{opp.get('supporting_evidence', '')}"</div>
                    <div style="background: #ECFDF5; border-left: 2px solid #059669; padding: 6px 8px; font-size: 0.78rem; color: #064E3B;">
                        <strong>Next Step:</strong> {opp.get('next_step', '')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    with col_rsk:
        st.markdown(
            """
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                <div style="background: #DC2626; width: 4px; height: 18px; border-radius: 2px;"></div>
                <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">7. Risks & Threats</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        for rsk in brief.get("risks_and_threats", []):
            urg = str(rsk.get("urgency", "MODERATE")).upper()
            u_color, u_bg = ("#B91C1C", "#FEF2F2") if urg == "CRITICAL" else (("#B45309", "#FFFBEB") if urg == "HIGH" else ("#1D4ED8", "#EFF6FF"))
            st.markdown(
                f"""
                <div class="intel-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                        <span style="font-size: 0.72rem; font-weight: 800; color: {u_color}; background: {u_bg}; border: 1px solid {u_color}44; padding: 2px 7px; border-radius: 4px;">
                            {urg} URGENCY
                        </span>
                    </div>
                    <div style="font-size: 0.96rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">{rsk.get('risk', '')}</div>
                    <div style="font-size: 0.78rem; color: #334155; margin-bottom: 6px;">{rsk.get('impact_assessment', '')}</div>
                    <div style="background: #FEF2F2; border-left: 2px solid {u_color}; padding: 6px 8px; font-size: 0.78rem; color: #7F1D1D;">
                        <strong>Mitigation:</strong> {rsk.get('mitigation', '')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 8: Recommended Actions This Week (Interactive Action Tracking)
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #D97706; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">8. Recommended Actions This Week (Action Tracker)</h3>
        </div>
        """,
        unsafe_allow_html=True
    )
    if brief.get("recommended_actions"):
        actions_list = brief["recommended_actions"]
        for a in actions_list:
            if "status" not in a:
                a["status"] = "Pending"
        actions_df = pd.DataFrame(actions_list)
        edited_actions = st.data_editor(
            actions_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "status": st.column_config.SelectboxColumn(
                    "Status",
                    options=["Pending", "In Progress", "Done"],
                    required=True,
                )
            },
            key=f"action_editor_{active_company_id}_{selected_brief_record['id']}"
        )
        if st.button("💾 Save Action Tracking Status", key=f"save_actions_{selected_brief_record['id']}"):
            raw_b = selected_brief_record["brief_data"]
            raw_b["recommended_actions"] = edited_actions.to_dict(orient="records")
            database.update_brief_data(selected_brief_record["id"], raw_b)
            st.success("Action tracking statuses saved to SQLite!")
            st.rerun()

    with st.expander("📧 Email-Ready Executive Digest (Copy for Monday Morning Distribution)", expanded=False):
        st.text_area(
            "Email-Ready Markdown Digest",
            value=md_content,
            height=220,
            label_visibility="collapsed",
            key=f"email_ready_{selected_brief_record['id']}"
        )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 9: What to Watch (Weak Signals)
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #0891B2; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">9. What to Watch (Early-Stage Weak Signals)</h3>
        </div>
        """,
        unsafe_allow_html=True
    )
    watch_items = brief.get("what_to_watch", [])
    if watch_items:
        w_cols = st.columns(min(len(watch_items), 2))
        for idx, w in enumerate(watch_items):
            with w_cols[idx % len(w_cols)]:
                st.markdown(
                    f"""
                    <div class="intel-card">
                        <div style="font-size: 0.92rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">🔭 {w.get('signal_title', '')}</div>
                        <div style="font-size: 0.78rem; color: #475569; margin-bottom: 4px;"><em>"{w.get('early_indicator', '')}"</em></div>
                        <div style="font-size: 0.76rem; color: #0E7490;"><strong>Watch Trigger:</strong> {w.get('monitoring_trigger', '')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
    else:
        st.caption("No weak emerging signals flagged for secondary monitoring in this cycle.")

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # Section 10: Verified Source Appendix (Interactive Clickable Table)
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #7C3AED; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">10. Verified Source Appendix</h3>
        </div>
        """,
        unsafe_allow_html=True
    )
    if brief.get("source_appendix"):
        app_df = pd.DataFrame(brief["source_appendix"])
        col_order = [c for c in ["ref_id", "original_source", "claim_title", "publication_date", "discovery_date", "evidence_snippet", "verification_status", "evidence_url"] if c in app_df.columns]
        st.dataframe(
            app_df[col_order] if col_order else app_df,
            use_container_width=True,
            column_config={
                "ref_id": st.column_config.TextColumn("Ref", width="small"),
                "original_source": st.column_config.TextColumn("Original Source", width="medium"),
                "claim_title": st.column_config.TextColumn("Claim / Headline", width="large"),
                "publication_date": st.column_config.TextColumn("Published", width="small"),
                "discovery_date": st.column_config.TextColumn("Discovered", width="small"),
                "evidence_snippet": st.column_config.TextColumn("Evidence Snippet", width="large"),
                "verification_status": st.column_config.TextColumn("Verification", width="medium"),
                "evidence_url": st.column_config.LinkColumn("Direct Link", width="medium"),
            },
            hide_index=True
        )
