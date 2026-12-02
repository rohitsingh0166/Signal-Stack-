"""
Live Web Crawling & Signal Analysis Engine for Signal Stack.
Performs real-time crawling via:
- feedparser (Google News RSS, blog RSS/Atom feeds)
- duckduckgo-search (DDGS().news & DDGS().text)
- requests + BeautifulSoup (direct web page metadata & excerpt extraction)

Updates source health & audit logs in SQLite, then analyzes and ranks
discovered signals using Groq LLM with a deterministic BM25/keyword fallback.
"""

import os
import re
import math
import time
import json
import logging
from datetime import datetime, timezone
from urllib.parse import quote_plus, urlparse, parse_qs
from urllib.robotparser import RobotFileParser
from typing import Dict, List, Any, Optional, Callable

import requests
import feedparser
from bs4 import BeautifulSoup

import database
import llm_client

logger = logging.getLogger(__name__)

POLITE_HEADERS = {
    "User-Agent": "SignalStackBot/2.0 (Executive Intelligence Engine; +https://signalstack.local)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.8",
}

BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}


def _clean_html(raw_html: str) -> str:
    """Strips HTML tags and collapses whitespace cleanly."""
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator=" ", strip=True)
    return re.sub(r"\s+", " ", text).strip()


def _extract_search_query(source: Dict[str, Any]) -> str:
    """Derives a clean search query from a source URL or name."""
    url = source.get("url", "")
    if "q=" in url:
        parsed = urlparse(url)
        qs = parse_qs(parsed.query)
        if "q" in qs and qs["q"]:
            return qs["q"][0]
    if url.startswith("search://"):
        return url.replace("search://", "").replace("+", " ")
    # Fallback to source name
    name = source.get("name", "")
    return re.sub(r"\b(News|Updates|Feed|Watch|Discussions|Reviews|Forum|RSS)\b", "", name, flags=re.IGNORECASE).strip()


def _crawl_rss(url: str, max_items: int = 3) -> Dict[str, Any]:
    """Fetches and parses an RSS/Atom feed with polite timeouts."""
    t0 = time.time()
    items = []
    status = "Active"
    err = ""

    try:
        resp = requests.get(url, headers=POLITE_HEADERS, timeout=8)
        latency_ms = int((time.time() - t0) * 1000)

        if resp.status_code == 200:
            feed = feedparser.parse(resp.content)
            for entry in feed.entries[:max_items]:
                title = (entry.get("title") or "").strip()
                link = (entry.get("link") or "").strip()
                published = (entry.get("published") or entry.get("updated") or datetime.now(timezone.utc).isoformat()).strip()
                raw_desc = entry.get("summary") or entry.get("description") or title
                quote = _clean_html(raw_desc)
                # Ensure quote isn't identical to title if description had publisher info
                if not quote:
                    quote = title

                if title and link and link.startswith("http"):
                    items.append({
                        "title": title[:220],
                        "evidence_url": link,
                        "evidence_quote": quote[:450],
                        "published_at": published
                    })
            if not items and feed.bozo:
                status = "Degraded"
                err = "Feed parsed with 0 valid entries"
        elif resp.status_code in (403, 429):
            status = "Degraded"
            err = f"HTTP {resp.status_code} rate/access limit"
        else:
            status = "Offline"
            err = f"HTTP {resp.status_code}"
    except requests.Timeout:
        latency_ms = int((time.time() - t0) * 1000)
        status = "Degraded"
        err = "Request timeout"
    except Exception as exc:
        latency_ms = int((time.time() - t0) * 1000)
        status = "Offline"
        err = str(exc)[:120]

    return {"items": items, "status": status, "latency_ms": latency_ms, "error": err}


def _crawl_ddgs(query: str, max_items: int = 3) -> Dict[str, Any]:
    """Queries DuckDuckGo News / Text search safely and falls back to Google News RSS if DDGS returns 0."""
    t0 = time.time()
    items = []
    status = "Active"
    err = ""

    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            # Prefer news search for rich summaries & dates
            try:
                results = list(ddgs.news(query, max_results=max_items))
            except Exception:
                results = []

            for r in results:
                title = (r.get("title") or "").strip()
                url = (r.get("url") or r.get("href") or "").strip()
                body = (r.get("body") or r.get("excerpt") or title).strip()
                pub = (r.get("date") or datetime.now(timezone.utc).isoformat()).strip()
                if title and url and url.startswith("http"):
                    items.append({
                        "title": title[:220],
                        "evidence_url": url,
                        "evidence_quote": _clean_html(body)[:450],
                        "published_at": pub
                    })

            if not items:
                try:
                    text_results = list(ddgs.text(query, max_results=max_items))
                except Exception:
                    text_results = []
                for r in text_results:
                    title = (r.get("title") or "").strip()
                    url = (r.get("href") or r.get("url") or "").strip()
                    body = (r.get("body") or title).strip()
                    if title and url and url.startswith("http"):
                        items.append({
                            "title": title[:220],
                            "evidence_url": url,
                            "evidence_quote": _clean_html(body)[:450],
                            "published_at": datetime.now(timezone.utc).isoformat()
                        })
    except Exception as exc:
        err = str(exc)[:120]

    # Polite fallback to Google News RSS if DDGS returned 0 or was rate-limited
    if not items:
        rss_url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"
        rss_res = _crawl_rss(rss_url, max_items=max_items)
        items = rss_res["items"]
        if not items:
            status = "Degraded" if not err else rss_res["status"]
            err = err or rss_res["error"]

    latency_ms = int((time.time() - t0) * 1000)
    return {"items": items, "status": status, "latency_ms": latency_ms, "error": err}


_ROBOTS_CACHE: Dict[str, Optional[RobotFileParser]] = {}


def _is_allowed_by_robots(url: str, user_agent: str = "SignalStackBot") -> bool:
    """Checks robots.txt politely with in-memory host caching; defaults to True if unreachable."""
    try:
        parsed = urlparse(url)
        if not parsed.scheme.startswith("http") or not parsed.netloc:
            return True
        base = f"{parsed.scheme}://{parsed.netloc}"
        if base not in _ROBOTS_CACHE:
            rp = RobotFileParser()
            robots_url = f"{base}/robots.txt"
            try:
                r = requests.get(robots_url, headers=POLITE_HEADERS, timeout=4)
                if r.status_code == 200:
                    rp.parse(r.text.splitlines())
                    _ROBOTS_CACHE[base] = rp
                else:
                    _ROBOTS_CACHE[base] = None
            except Exception:
                _ROBOTS_CACHE[base] = None
        cached_rp = _ROBOTS_CACHE.get(base)
        if cached_rp is not None:
            return cached_rp.can_fetch(user_agent, url)
    except Exception:
        pass
    return True


def _crawl_web_page(url: str, source_name: str, max_items: int = 2) -> Dict[str, Any]:
    """Fetches a direct webpage using requests + BeautifulSoup and extracts real metadata & quotes."""
    t0 = time.time()
    items = []
    status = "Active"
    err = ""

    if not _is_allowed_by_robots(url):
        return {
            "items": [],
            "status": "Degraded",
            "latency_ms": int((time.time() - t0) * 1000),
            "error": "Disallowed by site robots.txt"
        }

    try:
        resp = requests.get(url, headers=BROWSER_HEADERS, timeout=8)
        latency_ms = int((time.time() - t0) * 1000)

        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            page_title = soup.title.string.strip() if soup.title and soup.title.string else source_name
            desc_tag = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
            meta_desc = desc_tag["content"].strip() if desc_tag and desc_tag.get("content") else ""

            # Extract meaningful paragraph quotes
            paragraphs = [
                re.sub(r"\s+", " ", p.get_text(" ", strip=True))
                for p in soup.find_all("p")
                if len(p.get_text(strip=True)) > 55
            ]
            quote = meta_desc or (paragraphs[0] if paragraphs else "")
            if not quote:
                headings = [h.get_text(" ", strip=True) for h in soup.find_all(["h1", "h2"]) if h.get_text(strip=True)]
                quote = " | ".join(headings[:3])

            if page_title and quote:
                items.append({
                    "title": f"{source_name}: {page_title[:140]}",
                    "evidence_url": url,
                    "evidence_quote": quote[:450],
                    "published_at": datetime.now(timezone.utc).isoformat()
                })
        elif resp.status_code in (403, 429):
            # Site blocks automated scraping; do NOT fabricate content, mark Degraded and try news query fallback
            status = "Degraded"
            err = f"HTTP {resp.status_code} access restriction"
        else:
            status = "Offline"
            err = f"HTTP {resp.status_code}"

    except requests.Timeout:
        latency_ms = int((time.time() - t0) * 1000)
        status = "Degraded"
        err = "Page request timeout"
    except Exception as exc:
        latency_ms = int((time.time() - t0) * 1000)
        status = "Offline"
        err = str(exc)[:120]

    return {"items": items, "status": status, "latency_ms": latency_ms, "error": err}


def crawl_sources(
    company_id: str,
    max_per_source: int = 3,
    progress_callback: Optional[Callable[[int, int, str], None]] = None
) -> List[Dict[str, Any]]:
    """
    Performs REAL live crawling of the company's active sources in SQLite.
    Respects timeouts and access restrictions, updates each source's health_status &
    last_checked timestamp in SQLite, and logs source audit diagnostics.
    Every returned item contains real title, real evidence_url, timestamp, and real quote.
    """
    sources = database.get_sources_by_company(company_id)
    raw_items: List[Dict[str, Any]] = []
    total = len(sources)

    for idx, src in enumerate(sources):
        src_id = src["id"]
        src_name = src["name"]
        src_type = src.get("source_type", "Web")
        url = src.get("url", "")
        category = src.get("category", "Market")

        if progress_callback:
            progress_callback(idx + 1, total, src_name)

        # Skip internal logs for HTTP crawl (they are populated via CRM/CSV/paste ingestion)
        if src_type == "Internal_Log" or url.startswith("internal://"):
            database.update_source_health(src_id, "Active")
            database.log_source_audit(company_id, src_id, src_name, "Active", latency_ms=5, items_fetched=0, error_message="")
            continue

        # Dispatch based on source_type / URL pattern
        if src_type == "RSS" or "rss" in url.lower() or url.endswith("/feed") or url.endswith("/feed/"):
            res = _crawl_rss(url, max_items=max_per_source)
        elif src_type == "Search" or url.startswith("search://") or "duckduckgo.com" in url:
            query = _extract_search_query(src)
            res = _crawl_ddgs(query, max_items=max_per_source)
        else:
            res = _crawl_web_page(url, src_name, max_items=max_per_source)
            # If direct page blocked/returned 0 due to JS/anti-bot, also check news mentions for that domain/source
            if not res["items"] and res["status"] in ("Degraded", "Active"):
                fallback_q = _extract_search_query(src)
                ddg_res = _crawl_ddgs(fallback_q, max_items=max_per_source)
                if ddg_res["items"]:
                    res["items"] = ddg_res["items"]

        # Update source health and log audit diagnostics
        database.update_source_health(src_id, res["status"])
        database.log_source_audit(
            company_id=company_id,
            source_id=src_id,
            source_name=src_name,
            health_status=res["status"],
            latency_ms=res["latency_ms"],
            items_fetched=len(res["items"]),
            error_message=res["error"]
        )

        # Attach source context strictly preserving verified facts
        for item in res["items"]:
            if item.get("title") and item.get("evidence_url") and item.get("evidence_quote"):
                raw_items.append({
                    "source_id": src_id,
                    "source_name": src_name,
                    "category": category,
                    "title": item["title"],
                    "evidence_url": item["evidence_url"],
                    "evidence_quote": item["evidence_quote"],
                    "published_at": item["published_at"]
                })

    return raw_items


def _bm25_keyword_score(item: Dict[str, Any], company_context: Dict[str, Any]) -> Dict[str, Any]:
    """
    Deterministic BM25-inspired relevance & impact classifier when Groq LLM is offline/rate-limited.
    Clearly separates Evidence (extracted quote) from Interpretation (strategic implication).
    """
    text = f"{item.get('title', '')} {item.get('evidence_quote', '')}".lower()

    # Build weighted keyword profile from company context & interview priorities
    context_tokens = set()
    for field in [
        company_context.get("name", ""),
        company_context.get("industry", ""),
        " ".join(company_context.get("verified_facts", [])),
        " ".join(company_context.get("assumptions", [])),
        item.get("source_name", ""),
    ]:
        for tok in re.findall(r"[a-z0-9]{4,}", field.lower()):
            if tok not in {"news", "feed", "updates", "market", "watch", "reviews", "platform"}:
                context_tokens.add(tok)

    high_urgency_terms = {
        "visa", "cap", "policy", "regulation", "sebi", "ircc", "rbi", "opt", "ban",
        "funding", "raised", "launch", "acquisition", "partnership", "growth", "surge",
        "drop", "delay", "shortage", "loan", "fintech", "pricing", "fee", "ai", "security",
        "broker", "stock", "trading", "api", "student", "university", "india", "revenue"
    }

    tokens = re.findall(r"[a-z0-9]{3,}", text)
    doc_len = max(len(tokens), 1)
    k1, b, avgdl = 1.5, 0.75, 40.0

    score = 4.6  # base score for verified source match
    matched_terms = []

    for term in context_tokens:
        tf = tokens.count(term)
        if tf > 0:
            matched_terms.append(term)
            bm25_tf = (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * (doc_len / avgdl)))
            score += 0.85 * bm25_tf

    urgency_hits = [t for t in high_urgency_terms if t in text]
    score += min(len(urgency_hits) * 0.8, 3.0)

    # Category priority bump
    if item.get("category") in ("Competitors", "Market"):
        score += 0.7

    relevance_score = round(min(max(score, 2.0), 9.9), 2)

    if relevance_score >= 7.6 or len(urgency_hits) >= 2:
        impact = "High"
    elif relevance_score >= 5.6:
        impact = "Medium"
    else:
        impact = "Low"

    comp_name = company_context.get("name", "the company").split("(")[0].strip()
    cat = item.get("category", "Market")

    if cat == "Competitors":
        interp = (
            f"Interpretation: Competitive movement detected in {item.get('source_name', 'market feed')}. "
            f"Evaluates rival positioning/pricing shifts relevant to {comp_name}'s pipeline defense."
        )
    elif cat == "Customers":
        interp = (
            f"Interpretation: Direct customer sentiment/pain-point signal captured. "
            f"Indicates shifting buyer expectations or conversion friction for {comp_name}."
        )
    else:
        interp = (
            f"Interpretation: External macro/regulatory shift detected ({', '.join(urgency_hits[:3]) or cat}). "
            f"Requires leadership review to assess impact on {comp_name}'s growth assumptions."
        )

    return {
        "business_impact": impact,
        "relevance_score": relevance_score,
        "interpretation": interp
    }


def _analyze_batch_with_groq(
    items: List[Dict[str, Any]],
    company_context: Dict[str, Any]
) -> Optional[List[Dict[str, Any]]]:
    """Uses Groq / Gemini LLM to analyze and rank crawled items in batches."""
    if not items:
        return None

    all_results: List[Dict[str, Any]] = []
    batch_size = 15
    for start in range(0, len(items), batch_size):
        batch = items[start : start + batch_size]
        compact_items = [
            {
                "idx": start + offset,
                "category": it["category"],
                "source": it["source_name"],
                "title": it["title"],
                "evidence_quote": it["evidence_quote"][:240]
            }
            for offset, it in enumerate(batch)
        ]

        prompt = f"""Analyze these crawled intelligence signals for:
Company: {company_context.get('name', '')} ({company_context.get('industry', '')})
Verified Facts: {company_context.get('verified_facts', [])[:4]}
Strategic Assumptions: {company_context.get('assumptions', [])[:4]}

Items:
{json.dumps(compact_items, indent=2)}

For EACH item, separate Evidence from Strategic Interpretation:
- "idx": integer matching input
- "business_impact": "High" | "Medium" | "Low"
- "relevance_score": float between 0.0 and 10.0
- "interpretation": 1-2 sentence executive interpretation explaining WHY this matters strategically for this company (do NOT repeat the quote verbatim; start with "Interpretation: ").

Return raw valid JSON object with key "results" containing the list.
"""
        parsed = llm_client.call_llm_json(
            system_prompt="You are a senior corporate intelligence analyst.",
            user_prompt=prompt,
            temperature=0.2,
            max_tokens=2600,
            timeout=25,
        )
        if parsed and isinstance(parsed.get("results"), list):
            all_results.extend(parsed["results"])

    return all_results if all_results else None


def analyze_and_rank_signals(
    company_id: str,
    raw_items: List[Dict[str, Any]],
    company_context: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Analyzes crawled items (separating Evidence from Interpretation), assigns
    business_impact ('High', 'Medium', 'Low') and relevance_score (0.0 to 10.0),
    deduplicates against SQLite, and saves ranked signals to `signals` table.
    """
    if not raw_items:
        return []

    if company_context is None:
        company_context = database.get_company(company_id) or {"id": company_id, "name": company_id}

    # Deduplicate raw_items within the current crawl batch first
    seen_urls = set()
    seen_titles = set()
    unique_items = []
    for item in raw_items:
        u = item.get("evidence_url", "")
        t = item.get("title", "").lower()
        if u in seen_urls or t in seen_titles:
            continue
        if database.signal_exists(company_id, u, item.get("title", "")):
            continue
        seen_urls.add(u)
        seen_titles.add(t)
        unique_items.append(item)

    if not unique_items:
        return []

    # Try Groq LLM ranking first; fallback to BM25 scoring
    llm_results = _analyze_batch_with_groq(unique_items, company_context)
    llm_by_idx = {}
    if llm_results:
        for r in llm_results:
            if isinstance(r, dict) and "idx" in r:
                llm_by_idx[r["idx"]] = r

    saved_signals: List[Dict[str, Any]] = []
    for idx, item in enumerate(unique_items):
        analysis = llm_by_idx.get(idx)
        if not analysis:
            analysis = _bm25_keyword_score(item, company_context)

        impact = analysis.get("business_impact", "Medium")
        if impact not in ("High", "Medium", "Low"):
            impact = "Medium"

        try:
            rel_score = float(analysis.get("relevance_score", 7.0))
            rel_score = round(min(max(rel_score, 0.0), 10.0), 2)
        except (TypeError, ValueError):
            rel_score = 7.0

        interpretation = analysis.get("interpretation", "Interpretation: Strategic market signal captured from verified feed.")
        if not interpretation.startswith("Interpretation:"):
            interpretation = f"Interpretation: {interpretation}"

        sig_id = database.save_signal(
            company_id=company_id,
            source_id=item.get("source_id"),
            category=item.get("category", "Market"),
            title=item["title"],
            summary=interpretation,
            evidence_quote=item["evidence_quote"],
            evidence_url=item["evidence_url"],
            business_impact=impact,
            relevance_score=rel_score
        )

        saved_signals.append({
            "id": sig_id,
            "company_id": company_id,
            "source_id": item.get("source_id"),
            "source_name": item.get("source_name", ""),
            "category": item.get("category", "Market"),
            "title": item["title"],
            "summary": interpretation,
            "evidence_quote": item["evidence_quote"],
            "evidence_url": item["evidence_url"],
            "business_impact": impact,
            "relevance_score": rel_score,
            "published_at": item.get("published_at")
        })

    # Return sorted by business_impact & relevance_score DESC
    impact_rank = {"High": 0, "Medium": 1, "Low": 2}
    saved_signals.sort(key=lambda x: (impact_rank.get(x["business_impact"], 2), -x["relevance_score"]))
    return saved_signals
