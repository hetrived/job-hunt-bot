"""
Wellfound (AngelList) — uses their public GraphQL API.
No auth required for basic job listings.
"""
import requests
import time

HEADERS = {
    "Content-Type": "application/json",
    "User-Agent":   "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}

ROLE_SLUGS = [
    "data-scientist",
    "machine-learning-engineer",
    "ai-engineer",
    "data-engineer",
    "analytics-engineer",
    "nlp-engineer",
    "applied-scientist",
]


def scrape_wellfound_role(role_slug: str, page: int = 1) -> list[dict]:
    """Uses Wellfound's public job listing API."""
    jobs = []
    url = f"https://wellfound.com/role/l/{role_slug}?utm_source=public_jobs"
    # Try their JSON endpoint
    try:
        r = requests.get(
            f"https://wellfound.com/api/jobs?role={role_slug}&location=united-states&page={page}",
            headers=HEADERS, timeout=15
        )
        if r.status_code == 200:
            data = r.json()
            for job in data.get("jobs", data.get("data", [])):
                jobs.append({
                    "title":       job.get("title", ""),
                    "company":     job.get("company_name", job.get("startup", {}).get("name", "")),
                    "location":    job.get("location", "USA"),
                    "url":         job.get("url", job.get("apply_url", "")),
                    "source":      "wellfound",
                    "description": job.get("description", ""),
                })
            return jobs
    except Exception:
        pass

    # Fallback: scrape the remote-friendly listing via their RSS or sitemap proxy
    try:
        rss_url = f"https://wellfound.com/jobs.json?role_type={role_slug}&remote=true"
        r2 = requests.get(rss_url, headers=HEADERS, timeout=10)
        if r2.status_code == 200:
            for job in r2.json().get("jobs", []):
                jobs.append({
                    "title":       job.get("title", ""),
                    "company":     job.get("company", {}).get("name", ""),
                    "location":    "USA (Remote)",
                    "url":         job.get("url", ""),
                    "source":      "wellfound",
                    "description": job.get("description", ""),
                })
    except Exception as e:
        print(f"[Wellfound] {role_slug} fallback error: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for slug in ROLE_SLUGS:
        print(f"[Wellfound] Scraping: {slug}")
        jobs = scrape_wellfound_role(slug)
        for j in jobs:
            key = j.get("url") or (j["title"] + j["company"])
            if key and key not in seen:
                seen.add(key)
                all_jobs.append(j)
        time.sleep(1.5)
    print(f"[Wellfound] Found {len(all_jobs)} unique jobs.")
    return all_jobs
