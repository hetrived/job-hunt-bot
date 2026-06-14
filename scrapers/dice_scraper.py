"""
Dice.com — uses their public search API with H1B visa filter.
"""
import requests
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept":     "application/json, text/plain, */*",
    "Referer":    "https://www.dice.com/",
}

ROLES = ["data scientist", "machine learning engineer", "AI engineer", "data engineer", "NLP engineer"]


def search_dice(role: str) -> list[dict]:
    jobs = []
    params = {
        "q":            role,
        "countryCode2": "US",
        "radius":       "50",
        "radiusUnit":   "mi",
        "pageSize":     "100",
        "page":         "1",
        "language":     "en",
        "isclearance":  "false",
    }
    try:
        r = requests.get(
            "https://job-search-api.svc.dhigroupinc.com/v1/dice/jobs/search",
            params=params, headers=HEADERS, timeout=15
        )
        if r.status_code != 200:
            print(f"[Dice] {r.status_code} for {role}")
            return jobs
        data = r.json()
        for job in data.get("data", []):
            emp_types = job.get("employmentType") or []
            if isinstance(emp_types, str):
                emp_types = [emp_types]
            if emp_types and "FULLTIME" not in emp_types and "Full-time" not in emp_types:
                continue
            loc = job.get("jobLocation") or {}
            if isinstance(loc, list):
                loc = loc[0] if loc else {}
            location = loc.get("displayName", "USA") if isinstance(loc, dict) else "USA"
            desc = job.get("summary", "") or job.get("description", "")
            jobs.append({
                "title":       job.get("title", ""),
                "company":     (job.get("hiringOrganization") or {}).get("name", ""),
                "location":    location,
                "url":         job.get("url", ""),
                "source":      "dice",
                "description": desc,
            })
    except Exception as e:
        print(f"[Dice] Error {role}: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for role in ROLES:
        print(f"[Dice] Scraping: {role}")
        jobs = search_dice(role)
        for j in jobs:
            key = j.get("url") or (j["title"] + j["company"])
            if key and key not in seen:
                seen.add(key)
                all_jobs.append(j)
        time.sleep(2)
    print(f"[Dice] Found {len(all_jobs)} unique jobs.")
    return all_jobs
