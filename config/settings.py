import os

# ── Email (Gmail) ──────────────────────────────────────────────
GMAIL_USER     = "htrivedi1107@gmail.com"
GMAIL_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")   # Gmail App Password

# ── API Keys ───────────────────────────────────────────────────
HUNTER_API_KEY    = os.getenv("HUNTER_API_KEY", "")    # hunter.io
APOLLO_API_KEY    = os.getenv("APOLLO_API_KEY", "")    # apollo.io
RAPIDAPI_KEY      = os.getenv("RAPIDAPI_KEY", "")      # RapidAPI (LinkedIn jobs)
CRUNCHBASE_KEY    = os.getenv("CRUNCHBASE_API_KEY", "")

# ── Job Filter Criteria ────────────────────────────────────────
MIN_MATCH_SCORE   = 0.70          # match threshold (cosine similarity normalized to 0-1)
TARGET_COUNTRY    = "USA"
JOB_TYPES         = ["full-time", "full time"]
H1B_KEYWORDS      = ["h1b", "h-1b", "h1-b", "visa sponsorship", "sponsor visa",
                      "work authorization", "will sponsor"]

# Jobs with ANY of these keywords are rejected — they don't support H1B
NO_H1B_KEYWORDS = [
    # No sponsorship explicitly stated
    "no sponsorship", "not able to sponsor", "unable to sponsor",
    "cannot sponsor", "sponsorship is not available", "sponsorship not available",
    "does not sponsor", "will not sponsor", "we do not sponsor",
    "not provide sponsorship", "not offer sponsorship",
    "no visa sponsorship", "no work visa", "no h1b",
    "not support visa", "unable to provide visa",
    # Citizenship / green card required
    "must be a us citizen", "must be a u.s. citizen",
    "us citizenship required", "u.s. citizenship required",
    "united states citizenship required",
    "requires us citizenship", "requires u.s. citizenship",
    "citizen only", "citizens only",
    "green card required", "must have a green card",
    "permanent resident required", "must be a permanent resident",
    "gc required", "usc required", "usc/gc",
    "usc or gc", "us citizen or green card",
    # Security clearance (almost always requires citizenship)
    "security clearance required", "active security clearance",
    "secret clearance", "top secret", "ts/sci",
    "clearance required",
]
STAFFING_BLACKLIST = [
    "staffing", "consulting", "consultancy", "recruitment agency",
    "talent agency", "outsourcing", "staff augmentation",
    "body shop", "contract house", "it services and it consulting",
    "executive search", "search firm", "search group", "search partners",
    "recruiting firm", "recruiter", "headhunter", "placement firm",
    "howard-sloan", "sloan search",
]

# Large non-startup companies to exclude (public companies, big tech, enterprises)
NON_STARTUP_BLACKLIST = [
    "amazon", "aws", "google", "microsoft", "meta", "apple", "netflix",
    "uber", "lyft", "airbnb", "twitter", "linkedin", "salesforce", "oracle",
    "ibm", "intel", "nvidia", "qualcomm", "cisco", "dell", "hp ", "sap ",
    "accenture", "deloitte", "mckinsey", "pwc", "kpmg", "ey ", "ernst",
    "jpmorgan", "goldman sachs", "morgan stanley", "bank of america", "wells fargo",
    "capital one", "american express", "visa ", "mastercard",
    "walmart", "target ", "costco", "home depot", "cvs ", "walgreens",
    "general electric", "boeing", "lockheed", "raytheon",
    "palantir", "snowflake", "databricks",   # public/late-stage
    "coinbase", "robinhood",                  # public
    "stripe",                                 # late stage unicorn
    "toast ", "lyft ", "samsara",            # public
    "openai", "anthropic", "together ai", "figma",  # user excluded
]

MAX_COMPANY_SIZE  = 500           # startup = ≤500 employees

# ── Email Schedule (EST 24h) ───────────────────────────────────
EMAIL_SCHEDULE = ["10:00", "14:00", "16:30", "20:00", "22:00"]

# ── Target Roles ───────────────────────────────────────────────
TARGET_ROLES = [
    # Entry Level
    "junior data scientist",
    "associate data scientist",
    "entry level data scientist",
    "junior machine learning engineer",
    "associate machine learning engineer",
    "junior data engineer",
    "associate data engineer",
    "junior ai engineer",
    # Mid Level
    "data scientist",
    "machine learning engineer",
    "ml engineer",
    "ai engineer",
    "analytics engineer",
    "data engineer",
    "applied scientist",
    "nlp engineer",
]

# Titles to EXCLUDE — too senior for Het's level
EXCLUDE_TITLE_KEYWORDS = [
    "staff ", "principal ", "senior staff", "distinguished",
    "director", "vp ", "vice president", "head of",
    "chief ", "cto", "ceo", "manager", "lead ",
    "sr. ", "sr ", "senior ",
    "intern", "internship", "co-op", "coop", "co op",
]

# Description keywords that indicate overqualified role — PhD or 5+ yrs required
OVERQUALIFIED_KEYWORDS = [
    "phd required", "ph.d. required", "doctorate required",
    "phd preferred", "ph.d. preferred",
    "must have phd", "must have a phd",
    "5+ years", "5 or more years", "6+ years", "6 or more years",
    "7+ years", "7 or more years", "8+ years", "9+ years", "10+ years",
    "5 years of experience", "6 years of experience",
    "7 years of experience", "8 years of experience", "10 years of experience",
    "minimum 5 years", "minimum 6 years",
    "minimum 7 years", "minimum 8 years", "minimum 10 years",
    "at least 5 years", "at least 6 years", "at least 7 years",
]

# Only show jobs posted within this many days (freshness filter)
MAX_JOB_AGE_DAYS = 2

# ── Paths ──────────────────────────────────────────────────────
DB_PATH = "db/jobs.db"
RESUME_PATH = r"C:\Users\hetri\OneDrive\Desktop\JOB APPLICATIONS\Resume_Trivedi_H.pdf"
