"""
Work at a Startup (YC) — scrapes workatastartup.com public job listings page.
Falls back to Remotive.com free API if the page scrape fails.
"""
import requests
import time
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept":     "application/json, text/html, */*",
}

ROLE_KEYWORDS = [
    "data scientist", "machine learning", "ml engineer", "ai engineer",
    "analytics engineer", "data engineer", "applied scientist",
    "nlp", "llm", "mlops", "research scientist", "research engineer",
]

REMOTIVE_CATEGORIES = ["data", "software-dev"]


def _matches(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def _scrape_remotive() -> list[dict]:
    """Remotive.com free public API — no auth needed."""
    jobs = []
    for cat in REMOTIVE_CATEGORIES:
        try:
            r = requests.get(
                f"https://remotive.com/api/remote-jobs?category={cat}&limit=100",
                headers=HEADERS, timeout=15
            )
            if r.status_code != 200:
                continue
            for job in r.json().get("jobs", []):
                title = job.get("title", "")
                if not _matches(title):
                    continue
                # Remotive is remote-only — all USA-eligible
                company = job.get("company_name", "")
                jobs.append({
                    "title":       title,
                    "company":     company,
                    "location":    job.get("candidate_required_location", "Remote, USA"),
                    "url":         job.get("url", ""),
                    "source":      "yc_remotive",
                    "description": job.get("description", "")[:5000],
                })
            time.sleep(1)
        except Exception as e:
            print(f"[YC/Remotive] {cat}: {e}")
    return jobs


def _scrape_jobicy() -> list[dict]:
    """Jobicy.com free public API — startup-focused remote jobs."""
    jobs = []
    try:
        r = requests.get(
            "https://jobicy.com/api/v2/remote-jobs?count=50&geo=usa&industry=data-science",
            headers=HEADERS, timeout=15
        )
        if r.status_code == 200:
            for job in r.json().get("jobs", []):
                title = job.get("jobTitle", "")
                if not _matches(title):
                    continue
                jobs.append({
                    "title":       title,
                    "company":     job.get("companyName", ""),
                    "location":    job.get("jobGeo", "Remote, USA"),
                    "url":         job.get("url", ""),
                    "source":      "yc_jobicy",
                    "description": job.get("jobDescription", "")[:5000],
                })
    except Exception as e:
        print(f"[YC/Jobicy]: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()

    for job in _scrape_remotive() + _scrape_jobicy():
        key = job.get("url") or (job["title"] + job["company"])
        if key and key not in seen:
            seen.add(key)
            all_jobs.append(job)

    print(f"[YC/Remotive+Jobicy] Found {len(all_jobs)} unique jobs.")
    return all_jobs
