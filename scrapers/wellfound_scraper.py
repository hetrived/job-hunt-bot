"""
The Muse public API — free, no auth, covers US startup & tech jobs at entry/mid level.
"""
import requests
import time

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept":     "application/json",
}

CATEGORIES = [
    "Data Science",
    "Data Analytics",
    "Machine Learning",
    "Software Engineer",
]

LEVELS = ["Entry Level", "Mid Level"]

ROLE_KEYWORDS = [
    "data scientist", "machine learning", "ml engineer", "ai engineer",
    "analytics engineer", "data engineer", "applied scientist",
    "nlp", "llm", "mlops", "research scientist", "research engineer",
    "junior", "associate",
]


def _matches(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def _scrape_muse(category: str, level: str, page: int = 0) -> list[dict]:
    jobs = []
    try:
        r = requests.get(
            "https://www.themuse.com/api/public/jobs",
            params={
                "category": category,
                "level":    level,
                "location": "United States",
                "page":     page,
                "descending": "true",
            },
            headers=HEADERS,
            timeout=15,
        )
        if r.status_code != 200:
            return jobs
        for job in r.json().get("results", []):
            title = job.get("name", "")
            if not _matches(title):
                continue
            company = job.get("company", {}).get("name", "")
            locations = job.get("locations", [])
            location = locations[0].get("name", "USA") if locations else "USA"
            if "US" not in location and "Remote" not in location and "United States" not in location:
                continue
            refs = job.get("refs", {})
            url = refs.get("landing_page", "")
            desc = job.get("contents", "")
            jobs.append({
                "title":       title,
                "company":     company,
                "location":    location,
                "url":         url,
                "source":      "themuse",
                "description": desc[:5000],
            })
    except Exception as e:
        print(f"[TheMuse] {category}/{level}: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for cat in CATEGORIES:
        for level in LEVELS:
            jobs = _scrape_muse(cat, level, page=0)
            for j in jobs:
                key = j.get("url") or (j["title"] + j["company"])
                if key and key not in seen:
                    seen.add(key)
                    all_jobs.append(j)
            time.sleep(1)
    print(f"[TheMuse] Found {len(all_jobs)} unique jobs.")
    return all_jobs
