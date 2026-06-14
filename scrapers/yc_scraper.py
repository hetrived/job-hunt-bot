"""
Y Combinator 'Work at a Startup' — uses their public Algolia search API.
No auth required.
"""
import requests
import time

ALGOLIA_APP = "45MWBP7PDE"
ALGOLIA_KEY = "MjE4NjA2NzZmMjJkOGJiZTE2NWQxNzNiYWNhNjBkMGIxOTI0ZWIwMmZiMGZiYjZjNGM2ZWQ5ZmY2N2VlNDIzaW5kZXhOYW1lPVdBQVNfcHJvZHVjdGlvbl9qb2JzJnJlc3RyaWN0SW5kaWNlcz1XQUFTJTNBcHJvZHVjdGlvbl9qb2Jz"

HEADERS = {
    "Content-Type":                  "application/json",
    "X-Algolia-Application-Id":      ALGOLIA_APP,
    "X-Algolia-API-Key":             ALGOLIA_KEY,
}

ROLE_QUERIES = [
    "data scientist",
    "machine learning engineer",
    "AI engineer",
    "data engineer",
    "analytics engineer",
    "MLOps",
    "applied scientist",
]

ROLE_KEYWORDS = ["data", "machine learning", "ai", "ml", "analytics", "scientist",
                 "engineer", "nlp", "llm", "python"]


def _matches(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def scrape_yc_algolia(query: str) -> list[dict]:
    jobs = []
    payload = {
        "requests": [{
            "indexName": "WAAScore_production_jobs",
            "params":    f"query={requests.utils.quote(query)}&hitsPerPage=50&page=0"
                         f"&facetFilters=%5B%5B%22job_type%3AFull-Time%22%5D%2C%5B%22visa%3Ayes%22%5D%5D",
        }]
    }
    try:
        r = requests.post(
            f"https://{ALGOLIA_APP}-dsn.algolia.net/1/indexes/*/queries",
            json=payload, headers=HEADERS, timeout=15
        )
        results = r.json().get("results", [{}])[0]
        for hit in results.get("hits", []):
            title = hit.get("title", "")
            if not _matches(title):
                continue
            company = hit.get("company", {})
            company_name = company.get("name", "") if isinstance(company, dict) else str(company)
            location = hit.get("job_or_company_location", "")
            if location and "US" not in location and "Remote" not in location \
               and "New York" not in location and "San Francisco" not in location \
               and "United States" not in location:
                continue
            slug = hit.get("slug", "")
            jobs.append({
                "title":       title,
                "company":     company_name,
                "location":    location or "USA",
                "url":         f"https://www.workatastartup.com/jobs/{slug}" if slug else "",
                "source":      "yc",
                "description": hit.get("short_description", "") + " " + hit.get("description", ""),
            })
    except Exception as e:
        print(f"[YC] Error for '{query}': {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for q in ROLE_QUERIES:
        print(f"[YC] Searching: {q}")
        jobs = scrape_yc_algolia(q)
        for j in jobs:
            key = j["url"] or j["title"] + j["company"]
            if key not in seen:
                seen.add(key)
                all_jobs.append(j)
        time.sleep(1)
    print(f"[YC] Found {len(all_jobs)} unique jobs.")
    return all_jobs
