"""
Sidebar navigation, company switcher, and system health status indicators.
Integrated with SQLite backend layer and executive light theme.
"""

import streamlit as st
import database
import llm_client
from styles import render_html


def render_sidebar():
    """Renders the executive sidebar with company switcher and health indicators."""
    llm_name, llm_status = llm_client.get_active_llm_label()
    llm_dot_color = "#059669" if llm_status == "Active" else "#D97706"
    llm_status_text_color = "#047857" if llm_status == "Active" else "#B45309"

    with st.sidebar:
        # App Branding Header
        st.markdown(
            """
            <div style="padding: 6px 0 16px 0; border-bottom: 1px solid #E2E8F0; margin-bottom: 20px;">
                <div style="display: flex; align-items: center; gap: 10px;">
                    <div style="background: linear-gradient(135deg, #2563EB, #1D4ED8); width: 34px; height: 34px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 1.1rem; color: #FFFFFF; box-shadow: 0 4px 10px rgba(37, 99, 235, 0.25);">
                        ⚡
                    </div>
                    <div>
                        <div style="font-size: 1.15rem; font-weight: 800; letter-spacing: -0.02em; color: #0F172A; line-height: 1.1;">SIGNAL STACK</div>
                        <div style="font-size: 0.72rem; color: #64748B; font-weight: 600; text-transform: uppercase; letter-spacing: 0.08em;">Executive Intelligence</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Company Switcher Section
        st.markdown("<p style='font-size: 0.75rem; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px;'>Active Entity</p>", unsafe_allow_html=True)

        # Load companies from SQLite database
        db_companies = database.list_all_companies()
        company_name_to_id = {c["name"]: c["id"] for c in db_companies}
        company_options = [c["name"] for c in db_companies] + ["+ Add New Company"]

        # Ensure default selected company exists
        if "selected_company" not in st.session_state or st.session_state.selected_company not in company_options:
            st.session_state.selected_company = company_options[0] if company_options else "+ Add New Company"

        current_idx = company_options.index(st.session_state.selected_company) if st.session_state.selected_company in company_options else 0

        selected = st.selectbox(
            "Select Company",
            options=company_options,
            index=current_idx,
            label_visibility="collapsed",
            key="company_selector"
        )

        if selected != st.session_state.selected_company:
            st.session_state.selected_company = selected
            if selected in company_name_to_id:
                st.session_state.active_company_id = company_name_to_id[selected]
            st.rerun()

        # Update active_company_id in session state
        if st.session_state.selected_company in company_name_to_id:
            st.session_state.active_company_id = company_name_to_id[st.session_state.selected_company]
        else:
            st.session_state.active_company_id = "meetuniversity"

        # Handle "+ Add New Company" form
        if st.session_state.selected_company == "+ Add New Company":
            st.markdown(
                """
                <div style="background: #EFF6FF; border: 1px solid #BFDBFE; border-radius: 8px; padding: 12px; margin-top: 10px;">
                    <p style="font-size: 0.85rem; font-weight: 700; color: #1D4ED8; margin-bottom: 0;">Onboard New Enterprise</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            with st.form("add_company_form", clear_on_submit=True):
                new_name = st.text_input("Company Name", placeholder="e.g. Razorpay")
                new_website = st.text_input("Website URL", placeholder="https://example.com")
                new_industry = st.selectbox("Industry Domain", ["FinTech", "EdTech / Higher Ed", "DevTools / Enterprise SaaS", "HealthTech", "E-Commerce / D2C", "AI Infrastructure"])
                submitted = st.form_submit_button("⚡ Create Entity Profile", use_container_width=True)

                if submitted and new_name:
                    full_key = f"{new_name} ({new_industry.split()[0]})"
                    new_id = database.save_company(
                        name=full_key,
                        website=new_website,
                        industry=new_industry,
                        verified_facts=[],
                        assumptions=[]
                    )
                    st.session_state.selected_company = full_key
                    st.session_state.active_company_id = new_id
                    st.success(f"Added {new_name} to database!")
                    st.rerun()
        else:
            # Display active company metadata badge from SQLite
            active_info = database.get_company(st.session_state.active_company_id) or {}
            st.markdown(
                f"""
                <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px 12px; margin-top: 6px; font-size: 0.78rem;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                        <span style="color: #64748B;">Domain:</span>
                        <span style="color: #0F172A; font-weight: 600;">{active_info.get('industry', 'N/A')}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                        <span style="color: #64748B;">Database ID:</span>
                        <span style="color: #2563EB; font-weight: 600; font-family: monospace;">{active_info.get('id', 'N/A')}</span>
                    </div>
                    <div style="display: flex; justify-content: space-between;">
                        <span style="color: #64748B;">Web:</span>
                        <a href="{active_info.get('website', '#')}" target="_blank" style="color: #4F46E5; text-decoration: none; font-weight: 600;">Visit &nearr;</a>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("<div style='margin-top: 24px; margin-bottom: 12px; border-top: 1px solid #E2E8F0;'></div>", unsafe_allow_html=True)

        # Database Telemetry Counts
        active_comp_id = st.session_state.active_company_id
        db_sources = database.get_sources_by_company(active_comp_id)
        db_signals = database.get_signals_by_company(active_comp_id)

        # System Health Indicators
        st.markdown("<p style='font-size: 0.75rem; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 12px;'>Infrastructure Health</p>", unsafe_allow_html=True)

        render_html(
            f"""
            <div style="display: flex; flex-direction: column; gap: 8px;">
                <div style="display: flex; justify-content: space-between; align-items: center; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 8px 12px; border-radius: 6px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 8px; height: 8px; border-radius: 50%; background: {llm_dot_color};"></div>
                        <span style="font-size: 0.78rem; font-weight: 600; color: #0F172A;">{llm_name}</span>
                    </div>
                    <span style="font-size: 0.72rem; color: {llm_status_text_color}; font-family: monospace; font-weight: 700;">{llm_status}</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 8px 12px; border-radius: 6px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 8px; height: 8px; border-radius: 50%; background: #059669;"></div>
                        <span style="font-size: 0.78rem; font-weight: 600; color: #0F172A;">SQLite (signal_stack.db)</span>
                    </div>
                    <span style="font-size: 0.72rem; color: #047857; font-weight: 700;">Connected</span>
                </div>
                <div style="display: flex; justify-content: space-between; align-items: center; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 8px 12px; border-radius: 6px;">
                    <div style="display: flex; align-items: center; gap: 8px;">
                        <div style="width: 8px; height: 8px; border-radius: 50%; background: #059669;"></div>
                        <span style="font-size: 0.78rem; font-weight: 600; color: #0F172A;">APScheduler v3</span>
                    </div>
                    <span style="font-size: 0.72rem; color: #2563EB; font-weight: 700;">Mon 08:00</span>
                </div>
            </div>
            """
        )

        st.markdown("<div style='margin-top: 24px; margin-bottom: 12px; border-top: 1px solid #E2E8F0;'></div>", unsafe_allow_html=True)

        # Quick Live Telemetry
        st.markdown("<p style='font-size: 0.75rem; font-weight: 700; color: #64748B; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 8px;'>Telemetry Overview</p>", unsafe_allow_html=True)
        st.markdown(
            f"""
            <div style="background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 8px; padding: 12px; font-size: 0.76rem;">
                <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
                    <span style="color: #475569;">Monitored Sources:</span>
                    <span style="color: #0F172A; font-weight: 700; font-family: monospace;">{len(db_sources)} Active</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
                    <span style="color: #475569;">Signals in SQLite:</span>
                    <span style="color: #059669; font-weight: 700; font-family: monospace;">{len(db_signals)} Items</span>
                </div>
                <div style="display: flex; justify-content: space-between; margin-bottom: 6px;">
                    <span style="color: #475569;">Deduplication:</span>
                    <span style="color: #2563EB; font-weight: 700; font-family: monospace;">URL + Title</span>
                </div>
                <div style="display: flex; justify-content: space-between;">
                    <span style="color: #475569;">Next Brief Due:</span>
                    <span style="color: #D97706; font-weight: 700; font-family: monospace;">Mon 08:00</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        # User / Session Footer
        st.markdown(
            """
            <div style="margin-top: 24px; padding-top: 12px; border-top: 1px solid #E2E8F0; font-size: 0.72rem; color: #64748B; text-align: center;">
                Signal Stack Engine v2.4 • Light Mode
            </div>
            """,
            unsafe_allow_html=True
        )
