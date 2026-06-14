"""
Finds role-relevant LinkedIn contacts for each job posting.
Maps job title → the exact people who hire for that role.
"""
import os
import requests
import time
import urllib.parse

HUNTER_KEY = os.getenv("HUNTER_API_KEY", "")

# Maps job category → ordered list of most relevant contacts to reach
ROLE_CONTACT_MAP = {
    "data_scientist": [
        "Head of Data Science",
        "Director of Data Science",
        "Data Science Manager",
        "VP of Data",
        "Chief Data Officer",
        "Data Science Recruiter",
        "Technical Recruiter Data",
        "Head of Analytics",
        "Director of Analytics",
        "Senior Data Scientist",        # peer who can refer
    ],
    "ml_engineer": [
        "Head of Machine Learning",
        "ML Engineering Manager",
        "Director of Machine Learning",
        "VP of Engineering",
        "Head of AI",
        "ML Recruiter",
        "Technical Recruiter Machine Learning",
        "Machine Learning Lead",
        "Director of AI",
        "Senior ML Engineer",           # peer who can refer
    ],
    "data_engineer": [
        "Head of Data Engineering",
        "Data Engineering Manager",
        "Director of Data Engineering",
        "VP of Data Engineering",
        "Head of Data Platform",
        "Data Infrastructure Manager",
        "Technical Recruiter Data Engineering",
        "Head of Data",
        "Director of Data",
        "Senior Data Engineer",         # peer who can refer
    ],
    "ai_engineer": [
        "Head of AI",
        "Director of AI Engineering",
        "AI Engineering Manager",
        "VP of AI",
        "Head of Applied AI",
        "AI Recruiter",
        "Technical Recruiter AI",
        "Director of Engineering AI",
        "Head of LLM",
        "Senior AI Engineer",
    ],
    "research_scientist": [
        "Research Lead",
        "Director of Research",
        "Head of Research",
        "Research Manager",
        "VP Research",
        "Research Recruiter",
        "Applied Science Manager",
        "Head of Applied Science",
        "Research Director",
        "Senior Research Scientist",
    ],
    "analytics_engineer": [
        "Head of Analytics Engineering",
        "Analytics Engineering Manager",
        "Director of Analytics",
        "Head of Data",
        "Analytics Manager",
        "Data Analytics Recruiter",
        "Technical Recruiter Analytics",
        "VP Analytics",
        "Head of Business Intelligence",
        "Senior Analytics Engineer",
    ],
    "intern_new_grad": [
        "University Recruiting Manager",
        "Campus Recruiter",
        "Early Career Recruiter",
        "Internship Program Manager",
        "New Grad Recruiter",
        "Technical Recruiter University",
        "Head of University Relations",
        "Data Science Manager",         # hiring manager for interns
        "ML Engineering Manager",
        "Engineering Recruiter",
    ],
}

# Fallback titles if no specific match
DEFAULT_CONTACTS = [
    "Head of Data Science",
    "Data Science Manager",
    "Technical Recruiter",
    "Engineering Recruiter",
    "VP of Engineering",
    "Head of AI",
    "Director of Data",
    "ML Engineering Manager",
    "Talent Acquisition",
    "Head of Talent",
]


def _classify_job(title: str) -> str:
    t = title.lower()
    if any(k in t for k in ["intern", "new grad", "new graduate", "university", "phd", "co-op"]):
        return "intern_new_grad"
    if any(k in t for k in ["research scientist", "research engineer", "applied scientist"]):
        return "research_scientist"
    if any(k in t for k in ["analytics engineer", "analytics"]):
        return "analytics_engineer"
    if any(k in t for k in ["data engineer", "data pipeline", "data platform"]):
        return "data_engineer"
    if any(k in t for k in ["machine learning", "ml engineer", "mlops"]):
        return "ml_engineer"
    if any(k in t for k in ["ai engineer", "llm", "nlp", "generative"]):
        return "ai_engineer"
    if any(k in t for k in ["data scientist", "data science"]):
        return "data_scientist"
    return "data_scientist"


def _build_linkedin_urls(company: str, job_title: str) -> list[dict]:
    category  = _classify_job(job_title)
    titles    = ROLE_CONTACT_MAP.get(category, DEFAULT_CONTACTS)
    company_q = urllib.parse.quote(company)
    contacts  = []

    for contact_title in titles:
        title_q = urllib.parse.quote(contact_title)
        li_url  = (
            f"https://www.linkedin.com/search/results/people/"
            f"?keywords={title_q}%20{company_q}"
            f"&origin=GLOBAL_SEARCH_HEADER"
        )
        contacts.append({
            "name":     f"Find: {contact_title} @ {company}",
            "title":    contact_title,
            "email":    "",
            "linkedin": li_url,
            "source":   "linkedin_search",
        })
    return contacts[:10]


def find_via_hunter(domain: str) -> list[dict]:
    if not HUNTER_KEY:
        return []
    contacts = []
    try:
        r = requests.get(
            "https://api.hunter.io/v2/domain-search",
            params={"domain": domain, "api_key": HUNTER_KEY, "limit": 20,
                    "seniority": "senior,executive", "department": "management,engineering,it"},
            timeout=10
        )
        if r.status_code == 200:
            for p in r.json().get("data", {}).get("emails", []):
                contacts.append({
                    "name":     f"{p.get('first_name','')} {p.get('last_name','')}".strip(),
                    "title":    p.get("position", ""),
                    "email":    p.get("value", ""),
                    "linkedin": p.get("linkedin", ""),
                    "source":   "hunter.io",
                })
    except Exception as e:
        print(f"[Hunter] {domain}: {e}")
    return contacts


def _extract_domain(url: str) -> str:
    try:
        from urllib.parse import urlparse
        host = urlparse(url).netloc.replace("www.", "")
        for board in ["greenhouse.io", "lever.co", "wellfound.com", "builtin.com",
                      "dice.com", "workatastartup.com", "linkedin.com"]:
            if board in host:
                return ""
        return host
    except Exception:
        return ""


def get_contacts(company: str, job_url: str, job_title: str = "", max_contacts: int = 10) -> list[dict]:
    contacts = []

    # Hunter.io if key available (real emails)
    if HUNTER_KEY:
        domain = _extract_domain(job_url)
        if domain:
            contacts.extend(find_via_hunter(domain))
            time.sleep(0.5)

    # Role-specific LinkedIn search URLs (always free)
    li_contacts = _build_linkedin_urls(company, job_title)
    contacts.extend(li_contacts)

    # Deduplicate
    seen, unique = set(), []
    for c in contacts:
        key = c.get("linkedin") or c.get("name")
        if key and key not in seen:
            seen.add(key)
            unique.append(c)

    return unique[:max_contacts]
