"""
Builtin.com — uses their public JSON API.
"""
import requests
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept":     "application/json, text/plain, */*",
    "Referer":    "https://builtin.com/",
}

ROLES = ["data scientist", "machine learning engineer", "data engineer", "ai engineer"]
CITIES = [
    ("", ""),
    ("new-york", "New York"),
    ("chicago", "Chicago"),
    ("austin", "Austin"),
    ("boston", "Boston"),
    ("seattle", "Seattle"),
    ("los-angeles", "Los Angeles"),
]


def search_builtin(role: str, city_slug: str, city_name: str) -> list[dict]:
    jobs = []
    params = {
        "search":        role,
        "country":       "united-states",
        "city":          city_slug,
        "page":          1,
        "perPage":       50,
        "jobType":       "full-time",
    }
    try:
        r = requests.get(
            "https://builtin.com/api/search/jobs",
            params=params, headers=HEADERS, timeout=15
        )
        if r.status_code != 200:
            return jobs
        data = r.json()
        for job in data.get("jobs", data.get("data", [])):
            title   = job.get("title", "")
            company = job.get("company", {})
            company_name = company.get("name", "") if isinstance(company, dict) else str(company)
            slug    = job.get("slug", "")
            desc    = job.get("description", "") or job.get("summary", "")
            jobs.append({
                "title":       title,
                "company":     company_name,
                "location":    city_name or job.get("city", "USA"),
                "url":         f"https://builtin.com/job/{slug}" if slug else job.get("url", ""),
                "source":      "builtin",
                "description": desc,
            })
    except Exception as e:
        print(f"[Builtin] Error {city_name}/{role}: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for role in ROLES:
        for city_slug, city_name in CITIES:
            print(f"[Builtin] {role} | {city_name or 'national'}")
            jobs = search_builtin(role, city_slug, city_name)
            for j in jobs:
                key = j.get("url") or (j["title"] + j["company"])
                if key and key not in seen:
                    seen.add(key)
                    all_jobs.append(j)
            time.sleep(1)
    print(f"[Builtin] Found {len(all_jobs)} unique jobs.")
    return all_jobs
