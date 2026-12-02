"""
Tab 2: Signal Stack Explorer
Integrated with signal_stack.py for:
- Dynamic Signal Stack generation from company research & 10-Q interview profile
- Context reassessment when founder pivots or updates business priorities
- Manual + Add Source & Remove Source controls
- Internal Intelligence ingestion (CSV/JSON upload or pasted CRM/sales notes)
"""

import csv
import io
import json
import streamlit as st
import database
import signal_stack
import adaptive_interview
from styles import render_html


def _normalize_cat(cat: str) -> str:
    if cat in ("Internal", "Internal Intelligence"):
        return "Internal"
    return cat


def render_tab_sources():
    """Renders the Signal Stack Explorer tab backed by signal_stack.py and SQLite."""
    active_company_id = st.session_state.get("active_company_id", "meetuniversity")
    company_data = database.get_company(active_company_id) or {
        "id": active_company_id,
        "name": active_company_id,
        "industry": "Technology",
        "website": "",
        "verified_facts": [],
        "assumptions": []
    }
    sources = database.get_sources_by_company(active_company_id)

    st.markdown(
        """
        <div style="margin-bottom: 18px;">
            <h2 style="margin: 0; font-size: 1.5rem; font-weight: 800; color: #0F172A;">Signal Stack Explorer</h2>
            <p style="color: #475569; font-size: 0.88rem; margin-top: 4px;">
                Tailored multi-channel intelligence perimeter dynamically built from your company research and 10-pillar founder interview.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------------------------------------------
    # 1. Telemetry Snapshot & Rebuild Trigger
    # -------------------------------------------------------------
    total_sources = len(sources)
    active_sources = sum(1 for s in sources if s.get("health_status") == "Active")
    degraded_sources = sum(1 for s in sources if s.get("health_status") in ("Degraded", "Offline"))
    pct_healthy = (active_sources / max(total_sources, 1)) * 100

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #2563EB, #4F46E5);">
                <div class="stat-label">Configured Sources</div>
                <div class="stat-value" style="color: #0F172A;">{total_sources}</div>
                <div class="stat-delta" style="color: #2563EB;">Entity: {active_company_id}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with m2:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #059669, #10B981);">
                <div class="stat-label">Healthy & Active</div>
                <div class="stat-value" style="color: #059669;">{active_sources}</div>
                <div class="stat-delta" style="color: #047857;">{pct_healthy:.1f}% Operational</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with m3:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #D97706, #F59E0B);">
                <div class="stat-label">Degraded / Offline</div>
                <div class="stat-value" style="color: #D97706;">{degraded_sources}</div>
                <div class="stat-delta" style="color: #B45309;">Audited Automatically</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with m4:
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        if st.button("⚡ Generate / Rebuild Signal Stack from Profile", type="primary", use_container_width=True):
            with st.spinner("Synthesizing 20+ tailored sources across Customers, Competitors, Market & Internal..."):
                profile = adaptive_interview.summarize_interview_profile(active_company_id)
                built = signal_stack.build_signal_stack(
                    company_id=active_company_id,
                    company_data=company_data,
                    interview_profile=profile,
                    replace_existing=True
                )
            st.success(f"Generated {len(built)} tailored intelligence sources for '{company_data.get('name', active_company_id)}'!")
            st.rerun()

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. Action Panels: Reassess Stack | + Add Source | Internal Notes
    # -------------------------------------------------------------
    p_col1, p_col2, p_col3 = st.columns(3)

    with p_col1:
        with st.expander("🔄 Update Business Context & Reassess Stack", expanded=False):
            st.caption("Pivot strategy or shift geography? Re-evaluates existing sources, prunes irrelevant feeds, and adds new tailored sources.")
            with st.form("reassess_stack_form"):
                updated_ctx = st.text_area(
                    "Updated Business Context / Strategic Pivot",
                    placeholder="e.g. Deprioritize Canada diplomas and pivot aggressively into Germany STEM Masters and non-collateral NBFC loan partnerships.",
                    height=95
                )
                reassess_btn = st.form_submit_button("🧠 Reassess Signal Stack", use_container_width=True)
                if reassess_btn and updated_ctx.strip():
                    with st.spinner("Re-evaluating Signal Stack alignment..."):
                        diff_report = signal_stack.reassess_signal_stack(active_company_id, updated_ctx.strip())
                    st.session_state[f"reassess_diff_{active_company_id}"] = diff_report
                    st.rerun()

    with p_col2:
        with st.expander("➕ Add Source", expanded=False):
            st.caption("Manually register a custom RSS feed, subreddit, competitor blog, or search query.")
            with st.form("add_source_form", clear_on_submit=True):
                s_name = st.text_input("Source Name", placeholder="e.g. Yocket Study Abroad Forum")
                s_url = st.text_input("URL / RSS Endpoint", placeholder="https://news.google.com/rss/search?q=...")
                s_cat = st.selectbox("Category", ["Customers", "Competitors", "Market", "Internal"])
                s_type = st.selectbox("Source Type", ["RSS", "Search", "Web", "Internal_Log"])
                s_reason = st.text_input("Reason for Inclusion", placeholder="Why this source matters for executive tracking...")
                submit_src = st.form_submit_button("➕ Add to Signal Stack", use_container_width=True)
                if submit_src and s_name and s_url:
                    new_id = signal_stack.add_manual_source(
                        company_id=active_company_id,
                        category=s_cat,
                        name=s_name,
                        url=s_url,
                        source_type=s_type,
                        inclusion_reason=s_reason or "Manually added by executive team."
                    )
                    st.success(f"Added '{s_name}' (SRC-{new_id:03d})!")
                    st.rerun()

    with p_col3:
        with st.expander("🗂️ Upload / Paste Internal Intelligence Notes", expanded=False):
            st.caption("Ingest CRM lost-deal logs, sales call objections, or support tickets (CSV, Excel, PDF, TXT, JSON, or pasted text).")
            with st.form("internal_intel_form", clear_on_submit=True):
                int_src_name = st.text_input("Internal Log Name", value="CRM Lost Deals & Call Objections")
                uploaded_file = st.file_uploader("Upload CSV, Excel, PDF, TXT, or JSON", type=["csv", "xlsx", "pdf", "txt", "json"])
                pasted_notes = st.text_area(
                    "Or Paste Internal Notes (one note per line)",
                    placeholder="Parents rejected 11.5% floating loan rate for US Masters.\n25 students stalled after Canada PAL delay.",
                    height=75
                )
                int_impact = st.selectbox("Default Impact Level", ["High", "Medium", "Low"])
                submit_int = st.form_submit_button("📥 Ingest Internal Intelligence", use_container_width=True)

                if submit_int:
                    notes_payload = []
                    if uploaded_file is not None:
                        fname = uploaded_file.name.lower()
                        raw_file_bytes = uploaded_file.read()
                        if fname.endswith(".json"):
                            try:
                                parsed_json = json.loads(raw_file_bytes.decode("utf-8", errors="ignore"))
                                if isinstance(parsed_json, list):
                                    for idx_r, row in enumerate(parsed_json):
                                        if isinstance(row, dict):
                                            notes_payload.append({
                                                "title": row.get("title") or row.get("subject") or f"Internal Record #{idx_r+1}",
                                                "text": row.get("text") or row.get("note") or row.get("summary") or json.dumps(row),
                                                "impact": row.get("impact", int_impact)
                                            })
                                        else:
                                            notes_payload.append({"title": f"Internal Note #{idx_r+1}", "text": str(row), "impact": int_impact})
                            except Exception as e:
                                st.error(f"Invalid JSON file: {e}")
                        elif fname.endswith(".xlsx"):
                            try:
                                import pandas as pd
                                df_xl = pd.read_excel(io.BytesIO(raw_file_bytes))
                                for idx_r, row in df_xl.iterrows():
                                    row_d = {str(k): str(v) for k, v in row.items() if pd.notna(v)}
                                    joined = " | ".join(f"{k}: {v}" for k, v in row_d.items())
                                    if joined:
                                        notes_payload.append({
                                            "title": row_d.get("title") or row_d.get("deal_name") or row_d.get("subject") or f"Excel Row #{idx_r+1}",
                                            "text": row_d.get("note") or row_d.get("reason") or row_d.get("description") or joined,
                                            "impact": row_d.get("impact", int_impact)
                                        })
                            except Exception as e:
                                st.error(f"Invalid Excel file: {e}")
                        elif fname.endswith(".pdf"):
                            try:
                                from pypdf import PdfReader
                                reader_pdf = PdfReader(io.BytesIO(raw_file_bytes))
                                pdf_lines = []
                                for page in reader_pdf.pages:
                                    txt = page.extract_text() or ""
                                    pdf_lines.extend([ln.strip() for ln in txt.splitlines() if len(ln.strip()) > 15])
                                for idx_r, ln in enumerate(pdf_lines[:20]):
                                    notes_payload.append({
                                        "title": f"PDF Note #{idx_r+1}: {ln[:45]}",
                                        "text": ln,
                                        "impact": int_impact
                                    })
                            except Exception as e:
                                st.error(f"Invalid PDF file: {e}")
                        elif fname.endswith(".txt"):
                            txt_content = raw_file_bytes.decode("utf-8", errors="ignore")
                            for idx_r, ln in enumerate(txt_content.splitlines()):
                                ln = ln.strip()
                                if ln:
                                    notes_payload.append({
                                        "title": f"TXT Note #{idx_r+1}: {ln[:45]}",
                                        "text": ln,
                                        "impact": int_impact
                                    })
                        else:
                            reader = csv.DictReader(io.StringIO(raw_file_bytes.decode("utf-8", errors="ignore")))
                            for idx_r, row in enumerate(reader):
                                joined = " | ".join(f"{k}: {v}" for k, v in row.items() if v)
                                notes_payload.append({
                                    "title": row.get("title") or row.get("deal_name") or row.get("subject") or f"CRM Row #{idx_r+1}",
                                    "text": row.get("note") or row.get("reason") or row.get("description") or joined,
                                    "impact": row.get("impact", int_impact)
                                })

                    if pasted_notes.strip():
                        for line in pasted_notes.strip().splitlines():
                            line = line.strip()
                            if line:
                                notes_payload.append({
                                    "title": f"Internal Note: {line[:55]}",
                                    "text": line,
                                    "impact": int_impact
                                })

                    if notes_payload:
                        ingest_res = signal_stack.ingest_internal_intelligence(active_company_id, int_src_name, notes_payload)
                        st.success(f"Ingested {ingest_res['ingested_count']} internal intelligence note(s) into SQLite!")
                        st.rerun()
                    else:
                        st.warning("Please upload a CSV/JSON file or paste at least one internal note.")

    # Show Reassessment Diff Banner if just reassessed
    diff_key = f"reassess_diff_{active_company_id}"
    if diff_key in st.session_state and st.session_state[diff_key]:
        diff = st.session_state[diff_key]
        removed_html = "".join(
            f"<li><strong>{r['name']}</strong> ({r['category']}) — <em>{r['reason']}</em></li>"
            for r in diff.get("removed_sources", [])
        ) or "<li>None removed (existing sources remain aligned).</li>"
        added_html = "".join(
            f"<li><strong>{a['name']}</strong> ({a['category']}) — <em>{a['inclusion_reason']}</em></li>"
            for a in diff.get("added_sources", [])
        ) or "<li>No new additions needed.</li>"

        st.markdown(
            f"""
            <div class="intel-card" style="border-left: 4px solid #7C3AED; background: #F5F3FF;">
                <div style="font-size: 0.92rem; font-weight: 800; color: #5B21B6; margin-bottom: 6px;">
                    🔄 Context Reassessment Completed
                </div>
                <div style="font-size: 0.84rem; color: #1E293B; margin-bottom: 10px;">
                    {diff.get('explanation', '')}
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px; font-size: 0.78rem;">
                    <div style="background: #FEF2F2; border: 1px solid #FECACA; padding: 8px 10px; border-radius: 6px;">
                        <strong style="color: #B91C1C;">🗑️ Removed Sources ({len(diff.get('removed_sources', []))})</strong>
                        <ul style="margin: 4px 0 0 16px; color: #7F1D1D;">{removed_html}</ul>
                    </div>
                    <div style="background: #ECFDF5; border: 1px solid #A7F3D0; padding: 8px 10px; border-radius: 6px;">
                        <strong style="color: #047857;">✨ Added Sources ({len(diff.get('added_sources', []))})</strong>
                        <ul style="margin: 4px 0 0 16px; color: #064E3B;">{added_html}</ul>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Duplicate URL inspection in Source Manager
    seen_urls = {}
    dup_ids = []
    for s in sources:
        norm_u = s.get("url", "").strip().rstrip("/").lower()
        if norm_u in seen_urls:
            dup_ids.append(s["id"])
        else:
            seen_urls[norm_u] = s["id"]
    if dup_ids:
        d_col1, d_col2 = st.columns([8, 4])
        with d_col1:
            st.warning(f"Detected {len(dup_ids)} duplicate source URL(s) in '{active_company_id}'.")
        with d_col2:
            if st.button("🧹 Remove Duplicate Sources", use_container_width=True):
                for did in dup_ids:
                    signal_stack.remove_source(did)
                st.success(f"Removed {len(dup_ids)} duplicate source(s).")
                st.rerun()

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 3. Search Bar & Category Grouping Tabs
    # -------------------------------------------------------------
    search_query = st.text_input("Search sources...", placeholder="🔍 Filter across all sources by name, URL, or reason for inclusion...", label_visibility="collapsed")
    if search_query:
        sq = search_query.lower()
        sources = [
            s for s in sources
            if sq in s["name"].lower()
            or sq in str(s.get("inclusion_reason", "")).lower()
            or sq in s["url"].lower()
        ]

    if not sources:
        st.info(f"No sources found for '{active_company_id}'. Click '⚡ Generate / Rebuild Signal Stack from Profile' above to generate 20+ tailored sources!")
        return

    # Group sources by mandatory 4 categories
    cat_groups = {
        "Customers": [s for s in sources if _normalize_cat(s["category"]) == "Customers"],
        "Competitors": [s for s in sources if _normalize_cat(s["category"]) == "Competitors"],
        "Market": [s for s in sources if _normalize_cat(s["category"]) == "Market"],
        "Internal": [s for s in sources if _normalize_cat(s["category"]) == "Internal"],
    }

    cat_tabs = st.tabs([
        f"👥 Customers ({len(cat_groups['Customers'])})",
        f"⚔️ Competitors ({len(cat_groups['Competitors'])})",
        f"🌍 Market ({len(cat_groups['Market'])})",
        f"🔒 Internal Intelligence ({len(cat_groups['Internal'])})",
    ])

    cat_color_map = {
        "Customers": "#059669",
        "Competitors": "#DC2626",
        "Market": "#2563EB",
        "Internal": "#7C3AED",
    }

    for tab_widget, cat_key in zip(cat_tabs, ["Customers", "Competitors", "Market", "Internal"]):
        with tab_widget:
            group_items = cat_groups[cat_key]
            if not group_items:
                st.info(f"No sources in '{cat_key}' yet. Add one above or rebuild the Signal Stack.")
                continue

            cat_badge_color = cat_color_map.get(cat_key, "#2563EB")
            c_left, c_right = st.columns(2)

            for idx, src in enumerate(group_items):
                target_col = c_left if idx % 2 == 0 else c_right
                status_val = src.get("health_status", "Active")
                status_pill_class = "online" if status_val == "Active" else ("warning" if status_val == "Degraded" else "critical")

                with target_col:
                    render_html(
                        f"""
                        <div class="source-card">
                            <div>
                                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px; flex-wrap: wrap; gap: 6px;">
                                    <div style="display: flex; align-items: center; gap: 6px; flex-wrap: wrap;">
                                        <span style="font-size: 0.7rem; font-weight: 700; color: {cat_badge_color}; background: #F8FAFC; padding: 3px 8px; border-radius: 4px; border: 1px solid {cat_badge_color}44; text-transform: uppercase;">
                                            {src['category']} • {src.get('source_type', 'Web')}
                                        </span>
                                        <span style="font-size: 0.68rem; color: #64748B; font-family: monospace; white-space: nowrap;">
                                            SRC-{src['id']:03d}
                                        </span>
                                    </div>
                                    <span class="status-pill {status_pill_class}">
                                        <span class="status-dot"></span> {status_val}
                                    </span>
                                </div>
                                <div style="font-size: 1.02rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">
                                    {src['name']}
                                </div>
                                <div style="font-size: 0.75rem; color: #2563EB; margin-bottom: 10px; word-break: break-all;">
                                    <a href="{src['url']}" target="_blank" style="color: #2563EB; text-decoration: none;">
                                        {src['url'][:95]}{'...' if len(src['url']) > 95 else ''} &nearr;
                                    </a>
                                </div>
                                <div style="background: #F8FAFC; border-left: 3px solid {cat_badge_color}; border-radius: 0 6px 6px 0; padding: 8px 10px; margin-bottom: 8px; font-size: 0.8rem; color: #334155; line-height: 1.45;">
                                    <strong style="color: #0F172A;">Reason for Inclusion:</strong> {src.get('inclusion_reason', 'Strategic source monitored by platform.')}
                                </div>
                            </div>
                            <div style="border-top: 1px solid #E2E8F0; padding-top: 8px; display: flex; justify-content: space-between; align-items: center; font-size: 0.72rem; color: #64748B;">
                                <span>Last Checked: <strong style="color: #2563EB;">{str(src.get('last_checked', 'Pending'))[:16]}</strong></span>
                            </div>
                        </div>
                        """
                    )
                    # Working Remove Source button per card
                    if st.button("🗑️ Remove Source", key=f"rm_src_{cat_key}_{src['id']}", use_container_width=True):
                        signal_stack.remove_source(src["id"])
                        st.success(f"Removed '{src['name']}' from Signal Stack.")
                        st.rerun()
                    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
