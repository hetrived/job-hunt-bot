"""
LinkedIn Jobs — free public scraper, no API key needed.
Hits LinkedIn's public job search endpoint (no login required for listings).
"""
import requests
from bs4 import BeautifulSoup
import time
import re

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

QUERIES = [
    # Intern / New Grad
    "data scientist intern startup USA",
    "machine learning intern startup USA",
    "new grad data scientist startup USA",
    "entry level data scientist startup USA",
    "data engineer intern startup USA",
    "AI intern new grad startup USA",
    # Entry Level
    "junior data scientist startup USA",
    "associate data scientist startup USA",
    "junior machine learning engineer startup USA",
    "junior data engineer startup USA",
    "junior AI engineer startup USA",
    # Mid Level
    "data scientist startup USA",
    "machine learning engineer startup USA",
    "AI engineer startup USA",
    "analytics engineer startup USA",
    "data engineer startup USA",
    "NLP engineer startup USA",
    "applied scientist startup USA",
]


def scrape_linkedin_query(query: str, start: int = 0) -> list[dict]:
    jobs = []
    params = {
        "keywords":      query,
        "location":      "United States",
        "f_JT":          "F",          # Full-time only
        "f_TPR":         "r604800",    # Posted in last 7 days
        "start":         str(start),
    }
    url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    try:
        r = requests.get(url, headers=HEADERS, params=params, timeout=20)
        if r.status_code != 200:
            # Fallback: try the main search page
            r = requests.get(
                "https://www.linkedin.com/jobs/search/",
                headers=HEADERS, params=params, timeout=20
            )
        if r.status_code != 200:
            print(f"[LinkedIn] {r.status_code} for '{query}'")
            return jobs

        soup = BeautifulSoup(r.text, "html.parser")
        cards = soup.select("li.result-card") or \
                soup.select("div.job-search-card") or \
                soup.select("li[class*='jobs-search']") or \
                soup.select("div[class*='base-card']")

        for card in cards:
            try:
                title_el   = card.select_one("h3.base-search-card__title") or \
                             card.select_one("h3") or card.select_one("a[class*='title']")
                company_el = card.select_one("h4.base-search-card__subtitle") or \
                             card.select_one("h4") or card.select_one("a[class*='company']")
                location_el = card.select_one("span.job-search-card__location") or \
                              card.select_one("span[class*='location']")
                link_el    = card.select_one("a[href*='/jobs/view/']") or card.select_one("a")
                desc_el    = card.select_one("p") or card.select_one("div[class*='description']")

                title   = title_el.get_text(strip=True) if title_el else ""
                company = company_el.get_text(strip=True) if company_el else ""
                loc     = location_el.get_text(strip=True) if location_el else "USA"
                href    = link_el.get("href", "") if link_el else ""
                desc    = desc_el.get_text(strip=True) if desc_el else query

                if not title or not company:
                    continue

                jobs.append({
                    "title":       title,
                    "company":     company,
                    "location":    loc,
                    "url":         href.split("?")[0] if href else "",
                    "source":      "linkedin",
                    "description": f"{title} at {company}. {desc}",
                })
            except Exception:
                continue

    except Exception as e:
        print(f"[LinkedIn] Error '{query}': {e}")
    return jobs


def run() -> list[dict]:
    all_jobs = []
    seen = set()
    for q in QUERIES:
        print(f"[LinkedIn] Searching: {q}")
        for start in [0, 25]:
            jobs = scrape_linkedin_query(q, start)
            for j in jobs:
                key = j.get("url") or (j["title"] + j["company"])
                if key and key not in seen:
                    seen.add(key)
                    all_jobs.append(j)
            time.sleep(3)   # be polite to avoid blocks
    print(f"[LinkedIn] Found {len(all_jobs)} unique jobs.")
    return all_jobs
