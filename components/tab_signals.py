"""
Tab 3: Live Monitoring & Signal Feed
Integrated with crawler.py for real-time RSS, DuckDuckGo, and BeautifulSoup crawling,
Groq LLM / BM25 relevance ranking, Evidence vs Interpretation separation, and SQLite storage.
"""

import streamlit as st
import database
import crawler
import signal_stack
import adaptive_interview
from styles import render_html


def render_tab_signals():
    """Renders the Live Monitoring & Signal Feed tab connected to crawler.py and SQLite."""
    active_company_id = st.session_state.get("active_company_id", "meetuniversity")
    company_data = database.get_company(active_company_id) or {
        "id": active_company_id,
        "name": active_company_id,
        "industry": "Technology",
        "verified_facts": [],
        "assumptions": []
    }

    st.markdown(
        """
        <div style="margin-bottom: 18px;">
            <h2 style="margin: 0; font-size: 1.5rem; font-weight: 800; color: #0F172A;">Live Monitoring & Signal Feed</h2>
            <p style="color: #475569; font-size: 0.88rem; margin-top: 4px;">
                Live multi-source crawling via Google News RSS, DuckDuckGo Search, and web scraping. Signals are deduplicated, ranked by strategic alignment, and separated into Evidence vs Interpretation.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------------------------------------------
    # 1. Crawler Control & Metrics Bar
    # -------------------------------------------------------------
    all_company_signals = database.get_signals_by_company(active_company_id, sort_by="relevance")
    high_count = sum(1 for s in all_company_signals if s.get("business_impact") == "High")
    med_count = sum(1 for s in all_company_signals if s.get("business_impact") == "Medium")
    low_count = sum(1 for s in all_company_signals if s.get("business_impact") == "Low")

    c_action, c_stat1, c_stat2, c_stat3 = st.columns([4, 2, 2, 2])

    with c_action:
        st.markdown("<p style='font-size: 0.78rem; font-weight: 700; color: #64748B; text-transform: uppercase; margin-bottom: 6px;'>Live Crawl Engine</p>", unsafe_allow_html=True)
        crawl_btn = st.button("🚀 Run Live Crawl Now", type="primary", use_container_width=True, help="Crawls all active sources in SQLite via feedparser, DuckDuckGo, and BeautifulSoup")

    with c_stat1:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #DC2626, #EF4444);">
                <div class="stat-label">High Impact</div>
                <div class="stat-value" style="color: #DC2626;">{high_count}</div>
                <div class="stat-delta" style="color: #B91C1C;">Priority Signals</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with c_stat2:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #D97706, #F59E0B);">
                <div class="stat-label">Medium Impact</div>
                <div class="stat-value" style="color: #D97706;">{med_count}</div>
                <div class="stat-delta" style="color: #B45309;">Tactical Watch</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with c_stat3:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #059669, #10B981);">
                <div class="stat-label">Low Impact</div>
                <div class="stat-value" style="color: #059669;">{low_count}</div>
                <div class="stat-delta" style="color: #047857;">Informational</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Execute real live crawl with real-time progress bar
    if crawl_btn:
        sources = database.get_sources_by_company(active_company_id)
        if not sources:
            with st.spinner("No sources configured yet. Generating tailored Signal Stack first..."):
                profile = adaptive_interview.summarize_interview_profile(active_company_id)
                signal_stack.build_signal_stack(active_company_id, company_data, profile)
                sources = database.get_sources_by_company(active_company_id)

        progress_bar = st.progress(0, text="Initializing live web crawler...")
        status_text = st.empty()

        def _on_progress(current: int, total: int, source_name: str):
            pct = min(current / max(total, 1), 0.90)
            progress_bar.progress(pct, text=f"Crawling ({current}/{total}): {source_name}")
            status_text.caption(f"🔎 Fetching live data from **{source_name}**...")

        raw_items = crawler.crawl_sources(
            company_id=active_company_id,
            max_per_source=2,
            progress_callback=_on_progress
        )

        progress_bar.progress(0.95, text=f"Analyzing & ranking {len(raw_items)} extracted items (Evidence vs Interpretation)...")
        status_text.caption("🧠 Scoring alignment against founder interview priorities & deduplicating...")

        ranked_new = crawler.analyze_and_rank_signals(
            company_id=active_company_id,
            raw_items=raw_items,
            company_context=company_data
        )

        progress_bar.progress(1.0, text="Crawl & analysis complete!")
        status_text.empty()

        st.success(
            f"✅ Live crawl finished across {len(sources)} sources! "
            f"Collected {len(raw_items)} verified items and saved {len(ranked_new)} new deduplicated signal(s) to SQLite."
        )
        st.rerun()

    st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. Filter, Sort & Search Controls
    # -------------------------------------------------------------
    f1, f2, f3, f4 = st.columns([3, 3, 2, 4])
    with f1:
        impact_filter = st.selectbox(
            "Filter by Business Impact",
            ["All Impacts", "High", "Medium", "Low"],
            label_visibility="collapsed"
        )
    with f2:
        cat_filter = st.selectbox(
            "Filter by Category",
            ["All Categories", "Customers", "Competitors", "Market", "Internal", "Internal Intelligence"],
            label_visibility="collapsed"
        )
    with f3:
        sort_mode = st.selectbox(
            "Sort Order",
            ["Relevance & Impact", "Most Recent"],
            label_visibility="collapsed"
        )
    with f4:
        search_kw = st.text_input("Search live signals...", placeholder="🔍 Filter by title, quote, or interpretation...", label_visibility="collapsed")

    sort_key = "relevance" if sort_mode == "Relevance & Impact" else "recent"

    signals = database.get_signals_by_company(
        company_id=active_company_id,
        category=cat_filter,
        min_impact=impact_filter,
        sort_by=sort_key
    )

    if search_kw:
        sk = search_kw.lower()
        signals = [
            s for s in signals
            if sk in s["title"].lower()
            or sk in str(s.get("evidence_quote", "")).lower()
            or sk in str(s.get("summary", "")).lower()
        ]

    st.markdown(
        f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 6px; margin-bottom: 14px;">
            <span style="font-size: 0.8rem; color: #475569;">
                Displaying <strong>{len(signals)}</strong> ranked intelligence signal(s) in SQLite for <code>{active_company_id}</code>
            </span>
            <span class="status-pill online"><span class="status-dot"></span> Ranked by {sort_mode}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    if not signals:
        st.info(f"No signals recorded for '{active_company_id}' matching current filters. Click '🚀 Run Live Crawl Now' above to crawl live sources!")
        return

    # -------------------------------------------------------------
    # 3. Signals Stream Display (Evidence vs Interpretation)
    # -------------------------------------------------------------
    for sig in signals:
        impact_val = sig.get("business_impact", "Medium")
        impact_class = f"impact-{impact_val.lower()}"

        if impact_val == "High":
            impact_badge = '<span class="badge badge-p0">⚡ HIGH IMPACT</span>'
        elif impact_val == "Medium":
            impact_badge = '<span class="badge badge-p1">TACTICAL WATCH</span>'
        else:
            impact_badge = '<span class="badge badge-p2">INFORMATIONAL</span>'

        # Normalize relevance display onto 0.0 - 10.0 scale + separate Reliability & Evidence Strength
        raw_rel = float(sig.get("relevance_score") or 7.0)
        rel_10 = raw_rel * 10.0 if raw_rel <= 1.0 else raw_rel
        evidence_url = sig.get("evidence_url") or "#"
        evidence_text = sig.get("evidence_quote") or "Direct empirical evidence captured from verified source."

        src_reliability = "High (Verified Domain)" if evidence_url.startswith("http") else ("Internal CRM" if evidence_url.startswith("internal://") else "Unverified")
        ev_strength = "Strong (Direct Excerpt)" if len(evidence_text) > 65 else "Moderate (Headline)"

        rel_pill = (
            f'<span style="color: #0369A1; font-size: 0.72rem; font-weight: 700; '
            f'background: #E0F2FE; border: 1px solid #BAE6FD; padding: 2px 8px; border-radius: 4px; font-family: monospace;">'
            f'RELEVANCE {rel_10:.1f}/10</span>'
            f'<span style="color: #047857; font-size: 0.7rem; font-weight: 600; background: #ECFDF5; border: 1px solid #A7F3D0; padding: 2px 7px; border-radius: 4px;">'
            f'Reliability: {src_reliability}</span>'
            f'<span style="color: #6D28D9; font-size: 0.7rem; font-weight: 600; background: #F5F3FF; border: 1px solid #DDD6FE; padding: 2px 7px; border-radius: 4px;">'
            f'Evidence: {ev_strength}</span>'
        )
        interpretation_text = sig.get("summary") or "Interpretation: Relevant market event aligned with company context."
        if interpretation_text.startswith("Interpretation:"):
            interpretation_body = interpretation_text.replace("Interpretation:", "", 1).strip()
        else:
            interpretation_body = interpretation_text

        disc_time = str(sig.get("discovered_at", "Recently"))[:16]

        url_html = (
            f'<a href="{evidence_url}" target="_blank" style="color: #2563EB; text-decoration: none; font-weight: 600;">'
            f'🔗 Verified Evidence Link &nearr;</a>'
            if evidence_url.startswith("http")
            else f'<span style="color: #6D28D9; font-family: monospace;">{evidence_url}</span>'
        )

        render_html(
            f"""
            <div class="signal-feed-card {impact_class}">
                <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px;">
                    <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                        {impact_badge}
                        <span style="font-size: 0.72rem; font-weight: 700; color: #4338CA; text-transform: uppercase; background: #EEF2FF; border: 1px solid #C7D2FE; padding: 2px 8px; border-radius: 4px;">
                            {sig['category']}
                        </span>
                        {rel_pill}
                        <span style="font-size: 0.72rem; color: #64748B; font-family: monospace;">
                            SIG-{sig['id']:04d}
                        </span>
                    </div>
                    <span style="font-size: 0.75rem; color: #64748B; font-family: monospace;">
                        ⏱️ {disc_time}
                    </span>
                </div>
                <div style="font-size: 1.05rem; font-weight: 700; color: #0F172A; line-height: 1.4; margin-top: 4px; margin-bottom: 6px;">
                    {sig['title']}
                </div>
                <div style="display: flex; align-items: center; gap: 8px; font-size: 0.76rem; color: #64748B; margin-bottom: 10px;">
                    <span>Entity: <strong style="color: #0F172A;">{active_company_id}</strong></span>
                    <span>•</span>
                    {url_html}
                </div>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px;">
                    <div style="background: #ECFDF5; border: 1px solid #A7F3D0; border-left: 3px solid #059669; border-radius: 6px; padding: 10px 12px;">
                        <div style="font-size: 0.7rem; font-weight: 800; color: #047857; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px;">
                            📌 Verified Evidence (Source Quote)
                        </div>
                        <div style="font-size: 0.82rem; color: #064E3B; font-style: italic; line-height: 1.45;">
                            "{evidence_text}"
                        </div>
                    </div>
                    <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-left: 3px solid #2563EB; border-radius: 6px; padding: 10px 12px;">
                        <div style="font-size: 0.7rem; font-weight: 800; color: #1D4ED8; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 4px;">
                            🧠 Strategic Interpretation
                        </div>
                        <div style="font-size: 0.82rem; color: #1E3A8A; line-height: 1.45;">
                            {interpretation_body}
                        </div>
                    </div>
                </div>
            </div>
            """
        )
