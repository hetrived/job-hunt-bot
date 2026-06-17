"""
Dynamically discovers startup job postings from Greenhouse and Lever
by searching their public job boards for matching roles — no static
company list needed. Covers hundreds of companies automatically.
"""
import requests
import time
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json, text/html, */*",
}

ROLE_KEYWORDS = [
    "data scientist", "machine learning", "ml engineer", "ai engineer",
    "analytics engineer", "data engineer", "applied scientist",
    "nlp engineer", "llm engineer", "mlops engineer", "research scientist",
    "junior data", "associate data", "entry level data",
]

NON_STARTUP = [
    "amazon", "google", "microsoft", "meta", "apple", "netflix", "uber",
    "airbnb", "twitter", "linkedin", "salesforce", "oracle", "ibm", "intel",
    "nvidia", "cisco", "accenture", "deloitte", "jpmorgan", "goldman",
    "morgan stanley", "bank of america", "capital one", "walmart", "boeing",
    "palantir", "snowflake", "databricks", "openai", "anthropic", "figma",
    "coinbase", "robinhood", "stripe", "lyft", "samsara", "toast",
]

SEARCH_QUERIES = [
    "data scientist",
    "machine learning engineer",
    "data engineer",
    "ai engineer",
    "analytics engineer",
    "applied scientist",
    "nlp engineer",
    "mlops",
]


def _is_non_startup(company: str) -> bool:
    c = company.lower()
    return any(ns in c for ns in NON_STARTUP)


def _matches(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def _is_usa(location: str) -> bool:
    if not location:
        return True
    loc = location.lower()
    return any(u in loc for u in [
        "us", "usa", "united states", "remote", "new york", "san francisco",
        "chicago", "austin", "seattle", "boston", "los angeles", "denver",
        "miami", "atlanta", "anywhere",
    ])


def _scrape_greenhouse_search(query: str) -> list[dict]:
    """Search Greenhouse job board API for a role across all companies."""
    jobs = []
    try:
        r = requests.get(
            "https://boards-api.greenhouse.io/v1/boards/jobs",
            params={"q": query, "per_page": 100},
            headers=HEADERS,
            timeout=15,
        )
        if r.status_code != 200:
            return jobs
        for job in r.json().get("jobs", []):
            title = job.get("title", "")
            if not _matches(title):
                continue
            company = job.get("company", {}).get("name", "") if isinstance(job.get("company"), dict) else str(job.get("company", ""))
            if _is_non_startup(company):
                continue
            loc_raw = job.get("location", {})
            location = loc_raw.get("name", "") if isinstance(loc_raw, dict) else str(loc_raw)
            if not _is_usa(location):
                continue
            from datetime import datetime, timezone
            raw_date = job.get("updated_at") or job.get("first_published") or ""
            posted_at = None
            if raw_date:
                try:
                    posted_at = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
                except Exception:
                    pass
            jobs.append({
                "title":       title,
                "company":     company,
                "location":    location or "USA",
                "url":         job.get("absolute_url", ""),
                "source":      "greenhouse_search",
                "description": (title + " " + BeautifulSoup(job.get("content", ""), "html.parser").get_text(" ", strip=True))[:5000],
                "posted_at":   posted_at,
            })
    except Exception as e:
        print(f"[Dynamic/Greenhouse] '{query}': {e}")
    return jobs


def _scrape_lever_search(query: str) -> list[dict]:
    """Search Lever's public job index."""
    jobs = []
    try:
        r = requests.get(
            "https://api.lever.co/v0/postings",
            params={"mode": "json", "query": query, "limit": 100},
            headers=HEADERS,
            timeout=15,
        )
        if r.status_code != 200:
            return jobs
        for job in r.json():
            title = job.get("text", "")
            if not _matches(title):
                continue
            company = job.get("company", "")
            if _is_non_startup(company):
                continue
            location = job.get("categories", {}).get("location", "")
            if not _is_usa(location):
                continue
            from datetime import datetime, timezone
            raw_ts = job.get("createdAt")
            posted_at = None
            if raw_ts:
                try:
                    posted_at = datetime.fromtimestamp(int(raw_ts) / 1000, tz=timezone.utc)
                except Exception:
                    pass
            desc = job.get("descriptionPlain", "") or BeautifulSoup(job.get("description", ""), "html.parser").get_text(" ", strip=True)
            jobs.append({
                "title":       title,
                "company":     company,
                "location":    location or "USA",
                "url":         job.get("hostedUrl", ""),
                "source":      "lever_search",
                "description": (title + " " + desc)[:5000],
                "posted_at":   posted_at,
            })
    except Exception as e:
        print(f"[Dynamic/Lever] '{query}': {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()

    for query in SEARCH_QUERIES:
        for job in _scrape_greenhouse_search(query) + _scrape_lever_search(query):
            key = job.get("url") or (job["title"] + job["company"])
            if key and key not in seen:
                seen.add(key)
                all_jobs.append(job)
        time.sleep(1)

    print(f"[Dynamic Startups] Found {len(all_jobs)} unique jobs across Greenhouse+Lever search.")
    return all_jobs
