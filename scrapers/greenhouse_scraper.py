"""
Greenhouse + Lever ATS public API scraper.
Many startups use these — jobs are publicly accessible without auth.
"""
import requests
import time
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0"}


def _strip_html(html: str) -> str:
    if not html:
        return ""
    return BeautifulSoup(html, "html.parser").get_text(" ", strip=True)

# Known startup companies using Greenhouse (add more as discovered)
GREENHOUSE_COMPANIES = [
    "openai", "anthropic", "cohere", "scale", "huggingface", "weights-biases",
    "databricks", "astronomer", "prefect", "dagster-labs", "qdrant", "weaviate",
    "pinecone", "chroma", "langchain", "llamaindex", "deepmind", "mistral",
    "together-ai", "anyscale", "modal-labs", "replicate", "fixie-ai",
    "hex", "metabase", "hightouch", "census", "fivetran", "airbyte",
    "dbt-labs", "monte-carlo-data", "datafold", "elementary-data",
    "superblocks", "retool", "brex", "rippling", "ramp", "mercury",
    "stripe", "plaid", "modern-treasury", "column-tax", "pilot-com",
    "instabase", "labelbox", "snorkel-ai", "clarifai",
]

# Known startups on Lever
LEVER_COMPANIES = [
    "scale-ai", "cohere", "together", "anyscale", "modal",
    "weights-biases", "neptune-ai", "truera", "arize", "whylabs",
    "fennel-ai", "tecton", "featurestore", "continual", "shaped",
    "recombee", "algolia", "typesense",
]

ROLE_KEYWORDS = ["data scientist", "machine learning", "ai", "data engineer",
                 "analytics", "mlops", "nlp", "applied scientist"]


def _matches_role(title: str) -> bool:
    t = title.lower()
    return any(k in t for k in ROLE_KEYWORDS)


def scrape_greenhouse(company_slug: str) -> list[dict]:
    jobs = []
    url = f"https://boards-api.greenhouse.io/v1/boards/{company_slug}/jobs?content=true"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return jobs
        data = r.json()
        for job in data.get("jobs", []):
            title = job.get("title", "")
            if not _matches_role(title):
                continue
            loc_raw  = job.get("location", {})
            location = loc_raw.get("name", "") if isinstance(loc_raw, dict) else str(loc_raw)
            US_TERMS = ["US", "USA", "United States", "Remote", "New York", "San Francisco",
                        "Chicago", "Austin", "Seattle", "Boston", "Los Angeles", "Denver",
                        "Miami", "Atlanta", "NY", ", CA", ", TX", ", WA", ", MA", ", IL",
                        ", CO", ", FL", ", GA", ", NC", ", VA", "Anywhere"]
            if location and not any(t in location for t in US_TERMS):
                continue
            desc_text = _strip_html(job.get("content", ""))
            jobs.append({
                "title":       title,
                "company":     company_slug.replace("-", " ").title(),
                "location":    location or "USA (Remote)",
                "url":         job.get("absolute_url", ""),
                "source":      "greenhouse",
                "description": (title + " " + desc_text)[:5000],
            })
    except Exception as e:
        print(f"[Greenhouse] {company_slug}: {e}")
    return jobs


def scrape_lever(company_slug: str) -> list[dict]:
    jobs = []
    url = f"https://api.lever.co/v0/postings/{company_slug}?mode=json"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return jobs
        for job in r.json():
            title = job.get("text", "")
            if not _matches_role(title):
                continue
            location = job.get("categories", {}).get("location", "")
            desc = job.get("descriptionPlain", "") or _strip_html(job.get("description", ""))
            jobs.append({
                "title":       title,
                "company":     company_slug.replace("-", " ").title(),
                "location":    location or "USA",
                "url":         job.get("hostedUrl", ""),
                "source":      "lever",
                "description": desc[:4000],
            })
    except Exception as e:
        print(f"[Lever] {company_slug}: {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    for slug in GREENHOUSE_COMPANIES:
        print(f"[Greenhouse] {slug}")
        all_jobs.extend(scrape_greenhouse(slug))
        time.sleep(0.5)
    for slug in LEVER_COMPANIES:
        print(f"[Lever] {slug}")
        all_jobs.extend(scrape_lever(slug))
        time.sleep(0.5)
    print(f"[Greenhouse+Lever] Found {len(all_jobs)} raw jobs.")
    return all_jobs
