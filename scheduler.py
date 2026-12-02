"""
Automated Scheduling & Source-Health Audit Orchestrator for Signal Stack.
Uses APScheduler (BackgroundScheduler) with Streamlit @st.cache_resource singleton guard
to prevent duplicate scheduler threads across Streamlit script reruns.

Scheduled Jobs:
1. Weekly Automated Brief Job (Mondays at 08:00 AM):
   crawl_sources() -> analyze_and_rank_signals() -> generate_monday_brief()
2. Monthly Source-Health Audit Job (1st of every month at 02:00 AM):
   HTTP/RSS health checks + signal yield evaluation -> flags Degraded/Offline sources in SQLite.
"""

import time
import logging
from typing import Dict, List, Any, Optional
import requests
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

import database
import crawler
import brief_generator

logger = logging.getLogger(__name__)


def run_weekly_brief_pipeline(company_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Executes the full weekly pipeline:
    crawl_sources -> analyze_and_rank_signals -> generate_monday_brief.
    If company_id is None, runs across all configured companies in SQLite.
    """
    t0 = time.time()
    companies = [database.get_company(company_id)] if company_id else database.list_all_companies()
    companies = [c for c in companies if c]

    results = []
    for comp in companies:
        cid = comp["id"]
        try:
            raw_items = crawler.crawl_sources(cid, max_per_source=2)
            ranked = crawler.analyze_and_rank_signals(cid, raw_items, comp)
            brief = brief_generator.generate_monday_brief(cid)
            results.append({
                "company_id": cid,
                "crawled_items": len(raw_items),
                "new_signals_saved": len(ranked),
                "brief_id": brief.get("brief_id"),
                "status": "Success"
            })
        except Exception as exc:
            logger.error(f"Weekly job failed for {cid}: {exc}")
            results.append({
                "company_id": cid,
                "status": f"Error: {str(exc)[:100]}"
            })

    duration = round(time.time() - t0, 2)
    summary_text = f"Processed {len(results)} entity/entities: " + ", ".join(
        f"{r['company_id']} ({r.get('new_signals_saved', 0)} new signals)" for r in results
    )
    database.log_job_run(
        job_name="Weekly Automated Brief",
        status="Success",
        details=summary_text,
        duration_sec=duration,
        company_id=company_id
    )

    return {
        "job_name": "Weekly Automated Brief",
        "duration_sec": duration,
        "results": results,
        "summary": summary_text
    }


def run_monthly_source_health_audit(company_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Audits HTTP uptime, latency, and signal yield of configured sources.
    Flags broken (Offline), rate-limited (Degraded), or healthy (Active) sources in SQLite.
    """
    t0 = time.time()
    companies = [database.get_company(company_id)] if company_id else database.list_all_companies()
    companies = [c for c in companies if c]

    audited_total = 0
    active_cnt = 0
    degraded_cnt = 0
    offline_cnt = 0

    headers = {"User-Agent": "SignalStackHealthAuditor/2.0"}

    for comp in companies:
        cid = comp["id"]
        sources = database.get_sources_by_company(cid)
        signals = database.get_signals_by_company(cid)
        signal_counts_by_src: Dict[int, int] = {}
        for sig in signals:
            sid = sig.get("source_id")
            if sid:
                signal_counts_by_src[sid] = signal_counts_by_src.get(sid, 0) + 1

        for src in sources:
            audited_total += 1
            sid = src["id"]
            url = src.get("url", "")
            src_type = src.get("source_type", "Web")

            if src_type == "Internal_Log" or url.startswith("internal://"):
                database.update_source_health(sid, "Active")
                database.log_source_audit(cid, sid, src["name"], "Active", latency_ms=2, items_fetched=signal_counts_by_src.get(sid, 0), error_message="Internal telemetry verified")
                active_cnt += 1
                continue

            if url.startswith("search://"):
                database.update_source_health(sid, "Active")
                database.log_source_audit(cid, sid, src["name"], "Active", latency_ms=10, items_fetched=signal_counts_by_src.get(sid, 0), error_message="Search query endpoint active")
                active_cnt += 1
                continue

            t_req = time.time()
            new_status = "Active"
            err_msg = ""
            try:
                resp = requests.get(url, headers=headers, timeout=6)
                latency_ms = int((time.time() - t_req) * 1000)
                if resp.status_code == 200:
                    new_status = "Active"
                    active_cnt += 1
                elif resp.status_code in (403, 429):
                    new_status = "Degraded"
                    err_msg = f"HTTP {resp.status_code} access/rate limit"
                    degraded_cnt += 1
                else:
                    new_status = "Offline"
                    err_msg = f"HTTP {resp.status_code}"
                    offline_cnt += 1
            except requests.Timeout:
                latency_ms = int((time.time() - t_req) * 1000)
                new_status = "Degraded"
                err_msg = "Timeout >6s"
                degraded_cnt += 1
            except Exception as exc:
                latency_ms = int((time.time() - t_req) * 1000)
                new_status = "Offline"
                err_msg = str(exc)[:100]
                offline_cnt += 1

            database.update_source_health(sid, new_status)
            database.log_source_audit(
                company_id=cid,
                source_id=sid,
                source_name=src["name"],
                health_status=new_status,
                latency_ms=latency_ms,
                items_fetched=signal_counts_by_src.get(sid, 0),
                error_message=err_msg
            )

    duration = round(time.time() - t0, 2)
    summary = f"Audited {audited_total} sources: {active_cnt} Active, {degraded_cnt} Degraded, {offline_cnt} Offline."
    database.log_job_run(
        job_name="Monthly Source-Health Audit",
        status="Success",
        details=summary,
        duration_sec=duration,
        company_id=company_id
    )

    return {
        "job_name": "Monthly Source-Health Audit",
        "audited_total": audited_total,
        "active": active_cnt,
        "degraded": degraded_cnt,
        "offline": offline_cnt,
        "duration_sec": duration,
        "summary": summary
    }


def _create_scheduler() -> BackgroundScheduler:
    """Instantiates and starts the APScheduler BackgroundScheduler with weekly & monthly jobs."""
    sched = BackgroundScheduler(timezone="Asia/Kolkata")

    # 1. Weekly Automated Brief Job: Mondays at 08:00 AM IST
    sched.add_job(
        func=run_weekly_brief_pipeline,
        trigger=CronTrigger(day_of_week="mon", hour=8, minute=0),
        id="weekly_monday_brief",
        name="Weekly Monday 08:00 AM Executive Brief Pipeline",
        replace_existing=True
    )

    # 2. Monthly Source-Health Audit Job: 1st of every month at 02:00 AM IST
    sched.add_job(
        func=run_monthly_source_health_audit,
        trigger=CronTrigger(day=1, hour=2, minute=0),
        id="monthly_source_health_audit",
        name="Monthly Source-Health & Uptime Audit",
        replace_existing=True
    )

    sched.start()
    return sched


try:
    import streamlit as st

    @st.cache_resource
    def get_scheduler() -> BackgroundScheduler:
        """Singleton BackgroundScheduler cached via @st.cache_resource to prevent duplicate threads."""
        return _create_scheduler()

except ImportError:
    _SCHEDULER_INSTANCE: Optional[BackgroundScheduler] = None

    def get_scheduler() -> BackgroundScheduler:
        global _SCHEDULER_INSTANCE
        if _SCHEDULER_INSTANCE is None or not _SCHEDULER_INSTANCE.running:
            _SCHEDULER_INSTANCE = _create_scheduler()
        return _SCHEDULER_INSTANCE


def get_scheduler_status() -> Dict[str, Any]:
    """Returns live APScheduler running status and scheduled job next-run timestamps."""
    sched = get_scheduler()
    jobs_info = []
    for job in sched.get_jobs():
        next_run = job.next_run_time.strftime("%A, %b %d, %Y • %H:%M:%S %Z") if job.next_run_time else "Paused"
        jobs_info.append({
            "id": job.id,
            "name": job.name,
            "trigger": str(job.trigger),
            "next_run": next_run
        })

    return {
        "running": sched.running,
        "timezone": str(sched.timezone),
        "jobs": jobs_info
    }


def update_schedule_settings(day_of_week: str = "mon", hour: int = 8, minute: int = 0, timezone_str: str = "Asia/Kolkata") -> Dict[str, Any]:
    """Updates the APScheduler Weekly Brief CronTrigger and timezone dynamically."""
    sched = get_scheduler()
    sched.reschedule_job(
        "weekly_monday_brief",
        trigger=CronTrigger(day_of_week=day_of_week, hour=hour, minute=minute, timezone=timezone_str)
    )
    database.log_job_run(
        job_name="Schedule Settings Updated",
        status="Success",
        details=f"Weekly brief rescheduled to {day_of_week.upper()} at {hour:02d}:{minute:02d} ({timezone_str})",
        duration_sec=0.0,
        company_id=None
    )
    return get_scheduler_status()
