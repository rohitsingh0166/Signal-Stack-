"""
Tab 1: Company Setup & Adaptive Interview
Integrated with company_researcher.py (web scraping + LLM synthesis) and
adaptive_interview.py (10-pillar dynamic question engine) persisting into SQLite.
"""

import streamlit as st
import json
import database
import company_researcher
import adaptive_interview
from adaptive_interview import BASELINE_INTERVIEW_QA as INTERVIEW_QUESTIONS

def render_tab_interview():
    """Renders Company Setup & Adaptive Interview powered by real research and 10-pillar engine."""
    active_company_id = st.session_state.get("active_company_id", "meetuniversity")
    company_data = database.get_company(active_company_id) or {
        "id": active_company_id,
        "name": st.session_state.get("selected_company", "MeetUniversity (EdTech/Study Abroad)"),
        "website": "https://meetuniversity.com",
        "industry": "EdTech / Global Study Abroad AI Advisory",
        "verified_facts": [],
        "assumptions": []
    }

    # Header Title
    st.markdown(
        """
        <div style="margin-bottom: 18px;">
            <h2 style="margin: 0; font-size: 1.5rem; font-weight: 800; color: #0F172A;">Company Setup & Adaptive Interview</h2>
            <p style="color: #475569; font-size: 0.88rem; margin-top: 4px;">
                Autonomous web research, positioning analysis, and 10-pillar founder interview engine. Backed by SQLite persistence.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------------------------
    # 1. Company Setup & Live Research Card
    # --------------------------------------------------------------------------
    st.markdown(
        """
        <div class="intel-card" style="border-left: 4px solid #2563EB; margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                <span style="font-size: 0.76rem; font-weight: 700; color: #2563EB; text-transform: uppercase; letter-spacing: 0.08em;">
                    Step 1: Website Scraping & Intelligence Synthesis
                </span>
                <span class="status-pill online"><span class="status-dot"></span> Web Scraper & LLM Ready</span>
            </div>
            <p style="font-size: 0.84rem; color: #334155; margin-bottom: 12px;">
                Enter company credentials below. The engine will scrape visible headings, meta tags, and text to extract verified facts and hypotheses before starting the adaptive founder interview.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    r_col1, r_col2, r_col3 = st.columns([4, 5, 3])
    with r_col1:
        input_name = st.text_input("Company Name", value=company_data.get("name", "MeetUniversity").split("(")[0].strip(), key="setup_comp_name")
    with r_col2:
        input_web = st.text_input("Website URL", value=company_data.get("website", "https://meetuniversity.com"), key="setup_comp_web")
    with r_col3:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        run_research = st.button("⚡ Start Company Setup", type="primary", use_container_width=True)

    # Trigger research on button click
    if run_research:
        if not input_name or not input_web:
            st.warning("Please provide both Company Name and Website URL.")
        else:
            with st.spinner(f"Scraping {input_web} and synthesizing positioning via LLM..."):
                research_res = company_researcher.research_company(input_name, input_web)

            # Persist synthesized company data into SQLite
            full_display_name = f"{input_name} ({research_res.get('industry', 'Tech').split('/')[0].strip()})"
            saved_id = database.save_company(
                name=full_display_name,
                website=input_web,
                industry=research_res.get("industry", "Technology"),
                verified_facts=research_res.get("verified_facts", []),
                assumptions=research_res.get("assumptions", []),
                company_id=active_company_id
            )

            st.session_state.selected_company = full_display_name
            st.session_state.active_company_id = saved_id
            st.session_state.research_cache = research_res
            st.success(f"Successfully researched {input_name}! Verified facts and assumptions committed to SQLite.")
            st.rerun()

    # Load fresh data from SQLite
    company_data = database.get_company(active_company_id) or company_data
    verified_facts = company_data.get("verified_facts", [])
    assumptions = company_data.get("assumptions", [])
    history = database.get_interview_history(active_company_id)

    # --------------------------------------------------------------------------
    # 2. Side-by-Side Research Results Display: Facts vs Assumptions
    # --------------------------------------------------------------------------
    if verified_facts or assumptions:
        c_facts, c_assump = st.columns(2)
        with c_facts:
            facts_list_html = "<ul style='margin: 0; padding-left: 18px; font-size: 0.8rem; color: #064E3B; line-height: 1.5;'>"
            for f in verified_facts[:5]:
                facts_list_html += f"<li style='margin-bottom: 6px;'>{f}</li>"
            facts_list_html += "</ul>"
            st.markdown(
                f"""
                <div class="facts-box">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <span style="font-size: 0.82rem; font-weight: 700; color: #047857; text-transform: uppercase;">
                            ✅ Verified Facts (Extracted from {company_data.get('website', '')})
                        </span>
                        <span style="font-size: 0.7rem; color: #059669; font-weight: 700; font-family: monospace;">{len(verified_facts)} confirmed</span>
                    </div>
                    {facts_list_html}
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_assump:
            assump_list_html = "<ul style='margin: 0; padding-left: 18px; font-size: 0.8rem; color: #78350F; line-height: 1.5;'>"
            for a in assumptions[:4]:
                assump_list_html += f"<li style='margin-bottom: 6px;'>{a}</li>"
            assump_list_html += "</ul>"
            st.markdown(
                f"""
                <div class="assumptions-box">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                        <span style="font-size: 0.82rem; font-weight: 700; color: #B45309; text-transform: uppercase;">
                            ⚠️ Inferred Hypotheses (Awaiting Founder Validation)
                        </span>
                        <span style="font-size: 0.7rem; color: #D97706; font-weight: 700; font-family: monospace;">{len(assumptions)} hypotheses</span>
                    </div>
                    {assump_list_html}
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------------------------
    # 3. Adaptive Interview Flow (10-Pillar Engine)
    # --------------------------------------------------------------------------
    next_q = adaptive_interview.generate_next_question(
        company_name=company_data.get("name", "MeetUniversity"),
        company_data=company_data,
        answered_questions=history
    )

    q_num = next_q["question_number"]
    total_q = 10
    progress_val = min(len(history) / total_q, 1.0)
    interview_complete = len(history) >= total_q

    col_interview, col_matrix = st.columns([7, 5])

    with col_interview:
        # Progress Bar & Status Pill
        st.markdown(
            f"""
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <span style="font-size: 0.82rem; font-weight: 800; color: #1D4ED8; text-transform: uppercase; letter-spacing: 0.08em; background: #EFF6FF; border: 1px solid #BFDBFE; padding: 4px 10px; border-radius: 6px;">
                        Question {min(len(history) + 1, 10)} of {total_q}
                    </span>
                    <span style="font-size: 0.78rem; font-weight: 600; color: #475569; text-transform: uppercase; letter-spacing: 0.05em;">
                        {next_q['category']}
                    </span>
                </div>
                <span style="font-size: 0.8rem; font-weight: 700; color: #059669; font-family: monospace;">
                    {int(progress_val * 100)}% Calibrated ({len(history)}/{total_q})
                </span>
            </div>
            """,
            unsafe_allow_html=True
        )
        st.progress(progress_val)

        if not interview_complete:
            # Current Adaptive Question Bubble
            st.markdown(
                f"""
                <div class="chat-agent-bubble">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
                        <span style="background: #2563EB; color: white; border-radius: 50%; width: 22px; height: 22px; display: inline-flex; align-items: center; justify-content: center; font-size: 0.75rem; font-weight: 800;">AI</span>
                        <span style="font-size: 0.82rem; font-weight: 700; color: #1D4ED8; text-transform: uppercase; letter-spacing: 0.06em;">Executive Intelligence Agent • Pillar #{q_num}</span>
                    </div>
                    <div style="font-size: 1.05rem; font-weight: 700; color: #0F172A; line-height: 1.45; margin-bottom: 8px;">
                        {next_q['question']}
                    </div>
                    <div style="font-size: 0.82rem; color: #475569; font-style: italic; border-top: 1px solid #E2E8F0; padding-top: 8px; margin-top: 8px;">
                        🎯 <strong>Adaptive Context:</strong> {next_q['context_reason']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Auto-populate sample answer helper for MeetUniversity benchmark
            sample_answer_text = ""
            if q_num <= len(INTERVIEW_QUESTIONS):
                sample_answer_text = INTERVIEW_QUESTIONS[q_num - 1].get("sample_answer", "")

            c_hint, c_demo = st.columns([4, 2])
            with c_demo:
                if sample_answer_text:
                    if st.button("✨ Load Sample Answer", key=f"demo_q_{q_num}", use_container_width=True):
                        st.session_state[f"answer_input_{q_num}"] = sample_answer_text
                        st.rerun()

            current_input_val = st.session_state.get(f"answer_input_{q_num}", "")
            founder_answer = st.text_area(
                "Founder Answer",
                value=current_input_val,
                height=130,
                placeholder="Provide candid operational context. If this probe involves proprietary secrets, click 'Skip (Confidential)' below...",
                key=f"text_q_{q_num}",
                label_visibility="collapsed"
            )

            # Action Buttons Row
            btn_sub, btn_skip, btn_reset = st.columns([3, 3, 2])

            with btn_sub:
                if st.button("💾 Submit Answer ➡", type="primary", use_container_width=True):
                    final_ans = founder_answer.strip() if founder_answer else sample_answer_text
                    if not final_ans:
                        st.warning("Please provide a response or click 'Skip (Confidential)'.")
                    else:
                        database.save_interview_answer(
                            company_id=active_company_id,
                            q_num=q_num,
                            question=next_q["question"],
                            answer=final_ans,
                            category=next_q["category"]
                        )
                        # Re-summarize profile and update facts
                        adaptive_interview.summarize_interview_profile(active_company_id)
                        st.success(f"Answer for Pillar #{q_num} saved to SQLite!")
                        st.rerun()

            with btn_skip:
                if st.button("🛡️ Skip (Confidential)", help="Marks this probe as confidential and relies on secondary external radar", use_container_width=True):
                    skip_text = f"[Confidential - Skipped by Founder for {next_q['category']}]"
                    database.save_interview_answer(
                        company_id=active_company_id,
                        q_num=q_num,
                        question=next_q["question"],
                        answer=skip_text,
                        category=next_q["category"]
                    )
                    adaptive_interview.summarize_interview_profile(active_company_id)
                    st.info(f"Pillar #{q_num} marked confidential. Moving to next pillar.")
                    st.rerun()

            with btn_reset:
                if st.button("🔄 Reset Interview", help="Clear answered Q&As for this company in SQLite", use_container_width=True):
                    conn = database.get_connection()
                    conn.execute("DELETE FROM interview_qa WHERE company_id = ?;", (active_company_id,))
                    conn.commit()
                    conn.close()
                    st.success("Interview reset.")
                    st.rerun()

        else:
            # Interview Completed State
            st.markdown(
                """
                <div class="chat-agent-bubble" style="border-color: #A7F3D0; border-left: 4px solid #059669; background: #ECFDF5;">
                    <div style="font-size: 1.15rem; font-weight: 800; color: #047857; margin-bottom: 6px;">
                        🎉 Adaptive Founder Interview Fully Calibrated!
                    </div>
                    <div style="font-size: 0.88rem; color: #064E3B; line-height: 1.5;">
                        All 10 strategic pillars have been thoroughly evaluated and committed to SQLite. The intelligence engine is now primed to filter signal noise, track competitor moves, and draft your Monday Executive Briefing.
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            if st.button("🔄 Restart Interview from Question 1", use_container_width=False):
                conn = database.get_connection()
                conn.execute("DELETE FROM interview_qa WHERE company_id = ?;", (active_company_id,))
                conn.commit()
                conn.close()
                st.rerun()

        # Dynamic Q&A History Log with Inline Edit Support
        with st.expander(f"📜 Answered Interview History in SQLite — View & Edit ({len(history)} of {total_q})", expanded=False):
            if not history:
                st.caption("No questions answered yet.")
            else:
                for item in history:
                    confidential = "[Confidential" in item["answer"]
                    badge_style = "color: #B91C1C; background: #FEF2F2; border: 1px solid #FECACA;" if confidential else "color: #1D4ED8; background: #EFF6FF; border: 1px solid #BFDBFE;"
                    st.markdown(
                        f"""
                        <div style="background: #FFFFFF; border: 1px solid #E2E8F0; padding: 12px 14px; border-radius: 8px; margin-bottom: 6px;">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                                <span style="font-size: 0.74rem; font-weight: 700; {badge_style} padding: 2px 7px; border-radius: 4px;">
                                    Pillar {item['question_number']}: {item['category']}
                                </span>
                                <span style="font-size: 0.68rem; color: #64748B; font-family: monospace;">{item['created_at']}</span>
                            </div>
                            <div style="font-size: 0.82rem; font-weight: 700; color: #0F172A; margin-bottom: 4px;">{item['question']}</div>
                            <div style="font-size: 0.8rem; color: #334155; line-height: 1.4;">{item['answer']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    with st.popover(f"✏️ Edit Pillar {item['question_number']} Answer"):
                        with st.form(f"edit_qa_{active_company_id}_{item['question_number']}"):
                            edited_ans = st.text_area("Update Answer", value=item["answer"], height=90)
                            if st.form_submit_button("💾 Save Updated Answer", use_container_width=True):
                                database.save_interview_answer(
                                    company_id=active_company_id,
                                    q_num=item["question_number"],
                                    question=item["question"],
                                    answer=edited_ans.strip(),
                                    category=item["category"],
                                )
                                adaptive_interview.summarize_interview_profile(active_company_id)
                                st.success(f"Updated Pillar #{item['question_number']}!")
                                st.rerun()

    # --------------------------------------------------------------------------
    # Right Column: Company Intelligence Matrix Panel
    # --------------------------------------------------------------------------
    with col_matrix:
        profile_summary = adaptive_interview.summarize_interview_profile(active_company_id)

        st.markdown(
            f"""
            <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 16px; box-shadow: 0 2px 6px rgba(15,23,42,0.03);">
                <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #E2E8F0; padding-bottom: 10px; margin-bottom: 14px;">
                    <div>
                        <div style="font-size: 0.95rem; font-weight: 800; color: #0F172A;">Intelligence Profile Matrix</div>
                        <div style="font-size: 0.72rem; color: #64748B;">Entity: <code>{active_company_id}</code></div>
                    </div>
                    <span class="status-pill online"><span class="status-dot"></span> Live Model</span>
                </div>
            """,
            unsafe_allow_html=True
        )

        m1, m2 = st.columns(2)
        with m1:
            st.markdown(
                f"""
                <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #059669, #10B981);">
                    <div class="stat-label">Pillars Mapped</div>
                    <div class="stat-value" style="color: #059669;">{len(history)}/10</div>
                    <div class="stat-delta" style="color: #047857;">Framework Progress</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with m2:
            st.markdown(
                f"""
                <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #2563EB, #4F46E5);">
                    <div class="stat-label">Facts & Hypotheses</div>
                    <div class="stat-value" style="color: #2563EB;">{len(verified_facts) + len(assumptions)}</div>
                    <div class="stat-delta" style="color: #1D4ED8;">Knowledge Graph</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        # Strategic Intelligence Summary Card
        st.markdown(
            f"""
            <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 12px; margin-bottom: 12px; font-size: 0.82rem;">
                <div style="font-weight: 700; color: #1D4ED8; margin-bottom: 4px;">🧠 Executive Synthesis Status:</div>
                <div style="color: #1E293B; line-height: 1.4;">{profile_summary.get('summary_statement', 'Profile actively calibrating.')}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Export JSON Button
        st.download_button(
            label="📥 Export Full Profile Matrix (JSON)",
            data=json.dumps(profile_summary, indent=2),
            file_name=f"{active_company_id}_executive_profile.json",
            mime="application/json",
            use_container_width=True
        )

        st.markdown("</div>", unsafe_allow_html=True)
