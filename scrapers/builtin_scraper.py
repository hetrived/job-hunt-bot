"""
Arbeitnow free job API + Jobicy additional categories — covers remote US startup jobs.
"""
import requests
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept":     "application/json",
}

ROLE_KEYWORDS = [
    "data scientist", "machine learning", "ml engineer", "ai engineer",
    "analytics engineer", "data engineer", "applied scientist",
    "nlp", "llm", "mlops", "research scientist", "research engineer",
    "junior", "associate",
]

JOBICY_INDUSTRIES = ["data-science", "engineering", "software-development"]


def _matches(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def _scrape_arbeitnow() -> list[dict]:
    """Arbeitnow free public API — remote-friendly tech jobs."""
    jobs = []
    try:
        for page in range(1, 4):
            r = requests.get(
                "https://www.arbeitnow.com/api/job-board-api",
                params={"page": page},
                headers=HEADERS,
                timeout=15,
            )
            if r.status_code != 200:
                break
            data = r.json().get("data", [])
            if not data:
                break
            for job in data:
                title = job.get("title", "")
                if not _matches(title):
                    continue
                location = job.get("location", "")
                remote = job.get("remote", False)
                if not remote and "US" not in location and "United States" not in location \
                        and "Remote" not in location:
                    continue
                jobs.append({
                    "title":       title,
                    "company":     job.get("company_name", ""),
                    "location":    location or ("Remote" if remote else "USA"),
                    "url":         job.get("url", ""),
                    "source":      "arbeitnow",
                    "description": job.get("description", "")[:5000],
                })
            time.sleep(1)
    except Exception as e:
        print(f"[Arbeitnow]: {e}")
    return jobs


def _scrape_jobicy_extra() -> list[dict]:
    """Additional Jobicy categories not covered by yc_scraper."""
    jobs = []
    for industry in JOBICY_INDUSTRIES:
        try:
            r = requests.get(
                f"https://jobicy.com/api/v2/remote-jobs?count=50&geo=usa&industry={industry}",
                headers=HEADERS, timeout=15
            )
            if r.status_code != 200:
                continue
            for job in r.json().get("jobs", []):
                title = job.get("jobTitle", "")
                if not _matches(title):
                    continue
                jobs.append({
                    "title":       title,
                    "company":     job.get("companyName", ""),
                    "location":    job.get("jobGeo", "Remote, USA"),
                    "url":         job.get("url", ""),
                    "source":      "jobicy",
                    "description": job.get("jobDescription", "")[:5000],
                })
            time.sleep(1)
        except Exception as e:
            print(f"[Jobicy] {industry}: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for job in _scrape_arbeitnow() + _scrape_jobicy_extra():
        key = job.get("url") or (job["title"] + job["company"])
        if key and key not in seen:
            seen.add(key)
            all_jobs.append(job)
    print(f"[Builtin/Arbeitnow+Jobicy] Found {len(all_jobs)} unique jobs.")
    return all_jobs
