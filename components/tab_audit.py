"""
Tab 5: Scheduler & Health Audit
Integrated with scheduler.py (APScheduler BackgroundScheduler) and SQLite audit logs.
Displays live cron job status, next run timestamps, manual pipeline/audit triggers,
source health metrics (Active / Degraded / Offline), and job execution history.
"""

import streamlit as st
import pandas as pd
import database
import scheduler
from styles import render_html


def render_tab_audit():
    """Renders the Scheduler & Health Audit tab connected to scheduler.py."""
    active_company_id = st.session_state.get("active_company_id", "meetuniversity")
    sched_status = scheduler.get_scheduler_status()

    st.markdown(
        """
        <div style="margin-bottom: 18px;">
            <h2 style="margin: 0; font-size: 1.5rem; font-weight: 800; color: #0F172A;">Scheduler & Infrastructure Health Audit</h2>
            <p style="color: #475569; font-size: 0.88rem; margin-top: 4px;">
                Live APScheduler orchestration (Weekly Monday 08:00 AM Brief + Monthly Source-Health Audit) and SQLite endpoint diagnostics.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -------------------------------------------------------------
    # 1. Live APScheduler Status & Scheduled Jobs
    # -------------------------------------------------------------
    running_pill = (
        '<span class="status-pill online"><span class="status-dot"></span> APScheduler Running</span>'
        if sched_status.get("running")
        else '<span class="status-pill critical"><span class="status-dot"></span> Stopped</span>'
    )

    jobs = sched_status.get("jobs", [])
    weekly_job = next((j for j in jobs if j["id"] == "weekly_monday_brief"), {})
    monthly_job = next((j for j in jobs if j["id"] == "monthly_source_health_audit"), {})

    render_html(
        f"""
        <div class="intel-card" style="border-left: 4px solid #2563EB;">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
                <div>
                    <span style="font-size: 0.72rem; font-weight: 700; color: #2563EB; text-transform: uppercase; letter-spacing: 0.08em;">
                        APScheduler Background Engine (Singleton Cached)
                    </span>
                    <h3 style="font-size: 1.2rem; font-weight: 800; color: #0F172A; margin: 4px 0;">
                        Automated Briefing & Source Audit Schedules
                    </h3>
                </div>
                {running_pill}
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 14px; background: #F8FAFC; border: 1px solid #E2E8F0; padding: 14px; border-radius: 8px;">
                <div>
                    <div style="font-size: 0.72rem; color: #64748B; text-transform: uppercase; font-weight: 700;">1. Weekly Automated Brief Job</div>
                    <div style="font-size: 0.92rem; color: #0F172A; font-weight: 700; margin-top: 2px;">Every Monday at 08:00 AM ({sched_status.get('timezone', 'Asia/Kolkata')})</div>
                    <div style="font-size: 0.78rem; color: #B45309; margin-top: 4px;">Next Run: <strong>{weekly_job.get('next_run', 'Pending')}</strong></div>
                    <div style="font-size: 0.72rem; color: #64748B; font-family: monospace; margin-top: 2px;">crawl_sources → analyze_and_rank → generate_monday_brief</div>
                </div>
                <div>
                    <div style="font-size: 0.72rem; color: #64748B; text-transform: uppercase; font-weight: 700;">2. Monthly Source-Health Audit Job</div>
                    <div style="font-size: 0.92rem; color: #0F172A; font-weight: 700; margin-top: 2px;">1st of Every Month at 02:00 AM</div>
                    <div style="font-size: 0.78rem; color: #2563EB; margin-top: 4px;">Next Run: <strong>{monthly_job.get('next_run', 'Pending')}</strong></div>
                    <div style="font-size: 0.72rem; color: #64748B; font-family: monospace; margin-top: 2px;">HTTP uptime + signal yield → SQLite health flags</div>
                </div>
            </div>
        </div>
        """
    )

    # Live Demonstration Action Triggers
    c_trig1, c_trig2, c_scope = st.columns([4, 4, 4])
    with c_scope:
        run_scope = st.selectbox(
            "Execution Scope",
            [f"Active Company Only ({active_company_id})", "All Onboarded Companies"],
            label_visibility="collapsed"
        )
    target_cid = active_company_id if "Active Company" in run_scope else None

    with c_trig1:
        if st.button("🚀 Run Weekly Pipeline Now", type="primary", use_container_width=True, help="Executes crawl -> rank -> generate brief right now"):
            with st.spinner("Executing Weekly Brief Pipeline (Crawling → Ranking → Generating Brief)..."):
                res = scheduler.run_weekly_brief_pipeline(company_id=target_cid)
            st.success(f"✅ {res['summary']} (Finished in {res['duration_sec']}s)")
            st.rerun()

    with c_trig2:
        if st.button("🛡️ Run Source Health Audit Now", use_container_width=True, help="Checks live HTTP status & latency of all sources"):
            with st.spinner("Auditing live HTTP status, latency, and signal yield across sources..."):
                audit_res = scheduler.run_monthly_source_health_audit(company_id=target_cid)
            st.success(f"✅ {audit_res['summary']} (Finished in {audit_res['duration_sec']}s)")
            st.rerun()

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 2. Source Health Audit Metrics (Real SQLite Data)
    # -------------------------------------------------------------
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 10px;">
            <div style="background: #059669; width: 4px; height: 18px; border-radius: 2px;"></div>
            <h3 style="margin: 0; font-size: 1.15rem; font-weight: 800; color: #0F172A;">Source Health & Reliability Audit</h3>
        </div>
        """,
        unsafe_allow_html=True
    )

    db_sources = database.get_sources_by_company(active_company_id)
    total_src = len(db_sources)
    active_cnt = sum(1 for s in db_sources if s.get("health_status") == "Active")
    degraded_cnt = sum(1 for s in db_sources if s.get("health_status") == "Degraded")
    offline_cnt = sum(1 for s in db_sources if s.get("health_status") == "Offline")
    uptime_pct = round((active_cnt / max(total_src, 1)) * 100, 1) if total_src else 100.0

    h1, h2, h3, h4 = st.columns(4)
    with h1:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #059669, #10B981);">
                <div class="stat-label">Healthy Rate</div>
                <div class="stat-value" style="color: #059669;">{uptime_pct}%</div>
                <div class="stat-delta" style="color: #047857;">{active_cnt} Active Sources</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with h2:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #2563EB, #4F46E5);">
                <div class="stat-label">Active Sources</div>
                <div class="stat-value" style="color: #2563EB;">{active_cnt} / {total_src}</div>
                <div class="stat-delta" style="color: #1D4ED8;">Entity: {active_company_id}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with h3:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #D97706, #F59E0B);">
                <div class="stat-label">Degraded (Rate/Timeout)</div>
                <div class="stat-value" style="color: #D97706;">{degraded_cnt}</div>
                <div class="stat-delta" style="color: #B45309;">Auto-Flagged</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with h4:
        st.markdown(
            f"""
            <div class="stat-card" style="--accent-gradient: linear-gradient(90deg, #DC2626, #EF4444);">
                <div class="stat-label">Offline / Broken</div>
                <div class="stat-value" style="color: {'#DC2626' if offline_cnt else '#059669'};">{offline_cnt}</div>
                <div class="stat-delta" style="color: #64748B;">404 / Unreachable</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

    # -------------------------------------------------------------
    # 3. Source Health Table (Active / Degraded / Offline)
    # -------------------------------------------------------------
    st.markdown(f"<h4 style='font-size: 1rem; color: #0F172A; margin-bottom: 8px;'>Configured Sources Health Status ({active_company_id})</h4>", unsafe_allow_html=True)
    if db_sources:
        audit_df = pd.DataFrame([
            {
                "Source ID": f"SRC-{s['id']:03d}",
                "Source Name": s["name"],
                "Category": s["category"],
                "Type": s.get("source_type", "Web"),
                "Health Status": s.get("health_status", "Active"),
                "Last Checked": str(s.get("last_checked", "Pending"))[:19]
            }
            for s in db_sources
        ])
        st.dataframe(audit_df, use_container_width=True, hide_index=True)

    # -------------------------------------------------------------
    # 4. Audit & Job Run Logs from SQLite
    # -------------------------------------------------------------
    c_log1, c_log2 = st.columns(2)
    with c_log1:
        st.markdown("<h4 style='font-size: 1rem; color: #0F172A; margin-top: 12px; margin-bottom: 8px;'>Scheduler Job Execution History (<code>job_runs</code>)</h4>", unsafe_allow_html=True)
        job_runs = database.get_job_runs(limit=15)
        if job_runs:
            jr_df = pd.DataFrame([
                {
                    "Job": r["job_name"],
                    "Scope": r["company_id"] or "All Companies",
                    "Status": r["status"],
                    "Duration (s)": r["duration_sec"],
                    "Details": r["details"],
                    "Executed At": str(r["executed_at"])[:19]
                }
                for r in job_runs
            ])
            st.dataframe(jr_df, use_container_width=True, hide_index=True)
        else:
            st.info("No manual or cron job runs recorded yet. Click 'Run Weekly Pipeline Now' or 'Run Source Health Audit Now' above.")

    with c_log2:
        st.markdown("<h4 style='font-size: 1rem; color: #0F172A; margin-top: 12px; margin-bottom: 8px;'>Endpoint Audit Telemetry (<code>source_audit_logs</code>)</h4>", unsafe_allow_html=True)
        live_audit_logs = database.get_source_audit_logs(active_company_id, limit=25)
        if live_audit_logs:
            logs_df = pd.DataFrame([
                {
                    "Source": r["source_name"],
                    "Status": r["health_status"],
                    "Latency (ms)": r["latency_ms"],
                    "Yield": r["items_fetched"],
                    "Note": r["error_message"] or "OK",
                    "Checked At": str(r["checked_at"])[:19]
                }
                for r in live_audit_logs
            ])
            st.dataframe(logs_df, use_container_width=True, hide_index=True)
        else:
            st.info("No endpoint audit logs yet for this company. Run a live crawl or health audit above.")

    # -------------------------------------------------------------
    # 5. Scheduler & Monitoring Settings
    # -------------------------------------------------------------
    st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)
    with st.expander("⚙️ Briefing Schedule & Monitoring Settings", expanded=False):
        with st.form("scheduler_settings_form"):
            sc1, sc2, sc3, sc4 = st.columns(4)
            with sc1:
                day_sel = st.selectbox("Weekly Briefing Day", ["mon", "tue", "wed", "thu", "fri", "sat", "sun"], index=0)
            with sc2:
                hour_sel = st.number_input("Hour (24h)", min_value=0, max_value=23, value=8)
            with sc3:
                min_sel = st.number_input("Minute", min_value=0, max_value=59, value=0)
            with sc4:
                tz_sel = st.selectbox("Time Zone", ["Asia/Kolkata", "UTC", "America/New_York", "Europe/London"], index=0)

            save_sched = st.form_submit_button("💾 Update Briefing Schedule", use_container_width=True)
            if save_sched:
                scheduler.update_schedule_settings(day_of_week=day_sel, hour=int(hour_sel), minute=int(min_sel), timezone_str=tz_sel)
                st.success(f"Updated weekly brief schedule to {day_sel.upper()} at {int(hour_sel):02d}:{int(min_sel):02d} ({tz_sel})!")
                st.rerun()
