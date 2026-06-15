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
MIN_MATCH_SCORE   = 0.75          # match threshold (cosine similarity normalized to 0-1)
TARGET_COUNTRY    = "USA"
JOB_TYPES         = ["full-time", "full time"]
H1B_KEYWORDS      = ["h1b", "h-1b", "h1-b", "visa sponsorship", "sponsor visa",
                      "work authorization", "will sponsor"]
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
]

MAX_COMPANY_SIZE  = 500           # startup = ≤500 employees

# ── Email Schedule (EST 24h) ───────────────────────────────────
EMAIL_SCHEDULE = ["10:00", "14:00", "16:30", "20:00", "22:00"]

# ── Target Roles ───────────────────────────────────────────────
TARGET_ROLES = [
    # Intern / New Grad
    "data scientist intern",
    "machine learning intern",
    "ai intern",
    "data engineer intern",
    "analytics intern",
    "new grad data scientist",
    "new graduate machine learning",
    "university grad data",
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
    "sr. ", "sr ", "senior "
]

# Description keywords that indicate overqualified role — PhD or 5+ yrs required
OVERQUALIFIED_KEYWORDS = [
    "phd required", "ph.d. required", "doctorate required",
    "phd preferred", "ph.d. preferred",
    "must have phd", "must have a phd",
    "7+ years", "7 or more years", "8+ years", "9+ years", "10+ years",
    "10 years of experience", "7 years of experience", "8 years of experience",
    "minimum 7 years", "minimum 8 years", "minimum 10 years",
    "5+ years of experience in machine learning",
    "5+ years of experience in data science",
    "6+ years",
]

# Only show jobs posted within this many days (freshness filter)
MAX_JOB_AGE_DAYS = 30

# ── Paths ──────────────────────────────────────────────────────
DB_PATH = "db/jobs.db"
RESUME_PATH = r"C:\Users\hetri\OneDrive\Desktop\JOB APPLICATIONS\Resume_Trivedi_H.pdf"
