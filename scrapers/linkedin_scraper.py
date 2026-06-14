"""
LinkedIn Jobs scraper via RapidAPI (JSearch or LinkedIn Jobs Search API).
Set RAPIDAPI_KEY in environment.
Falls back to zero results gracefully if key is missing.
"""
import os
import requests
import time

RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY", "")

JSEARCH_HOST = "jsearch.p.rapidapi.com"

QUERIES = [
    "data scientist startup",
    "machine learning engineer startup",
    "AI engineer startup",
    "MLOps engineer startup",
    "data engineer startup LLM",
    "applied scientist NLP startup",
    "analytics engineer startup",
]

USA_STATES = ["New York", "San Francisco", "Austin", "Seattle", "Boston",
              "Chicago", "Los Angeles", "Denver", "Miami", "Atlanta"]


def search_jsearch(query: str, location: str) -> list[dict]:
    if not RAPIDAPI_KEY:
        print("[LinkedIn/JSearch] No RAPIDAPI_KEY set — skipping.")
        return []
    jobs = []
    url = "https://jsearch.p.rapidapi.com/search"
    headers = {
        "X-RapidAPI-Key":  RAPIDAPI_KEY,
        "X-RapidAPI-Host": JSEARCH_HOST,
    }
    params = {
        "query":           f"{query} {location} USA",
        "page":            "1",
        "num_pages":       "3",
        "employment_types": "FULLTIME",
        "job_requirements": "under_3_years_experience,more_than_3_years_experience",
    }
    try:
        r = requests.get(url, headers=headers, params=params, timeout=20)
        data = r.json()
        for job in data.get("data", []):
            desc = job.get("job_description", "")
            jobs.append({
                "title":       job.get("job_title", ""),
                "company":     job.get("employer_name", ""),
                "location":    job.get("job_city", "") + ", " + job.get("job_state", ""),
                "url":         job.get("job_apply_link", ""),
                "source":      "linkedin/jsearch",
                "description": desc,
            })
    except Exception as e:
        print(f"[JSearch] Error: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    for q in QUERIES:
        for loc in USA_STATES[:5]:  # top 5 hubs to avoid rate limits
            print(f"[LinkedIn/JSearch] {q} | {loc}")
            all_jobs.extend(search_jsearch(q, loc))
            time.sleep(1)
    print(f"[LinkedIn/JSearch] Found {len(all_jobs)} raw jobs.")
    return all_jobs
