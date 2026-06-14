# 🤖 Automated Startup Job Hunt Bot

An end-to-end automated job search pipeline that scrapes startup job postings, matches them against my resumes using NLP, finds relevant contacts, and emails me a daily digest — fully automated on GitHub Actions, no laptop needed.

---

## What It Does

- Scrapes **117+ startup career pages** directly via Greenhouse & Lever APIs
- Also searches **LinkedIn** for additional postings
- Filters jobs: **USA only · Full-time · Startups only · No staffing/consulting · No senior roles**
- Matches every job against **two resumes** using NLP (sentence-transformers) and shows match % for each
- Checks for **H1B visa sponsorship** mentions
- Finds **10 role-specific LinkedIn contacts** per job (hiring managers, recruiters, heads of data)
- Sends a formatted **HTML email digest** automatically — 5 times per day, Mon–Fri

---

## Email Schedule (EST)

| Time | Days |
|------|------|
| 10:00 AM | Mon – Fri |
| 2:00 PM | Mon – Fri |
| 4:30 PM | Mon – Fri |
| 8:00 PM | Mon – Fri |
| 10:00 PM | Mon – Fri |

---

## Tech Stack

| Layer | Tools |
|-------|-------|
| Scraping | Python, Requests, BeautifulSoup, Greenhouse API, Lever API |
| NLP Matching | sentence-transformers (`all-MiniLM-L6-v2`), cosine similarity |
| Database | SQLite |
| Email | Gmail SMTP, HTML email composer |
| Scheduling | GitHub Actions (cron) |
| Contacts | LinkedIn search URL generation (role-specific, no API needed) |

---

## Project Structure

```
job-hunt-bot/
├── .github/workflows/job_hunt.yml   # GitHub Actions schedule
├── scrapers/
│   ├── company_careers_scraper.py   # 117+ startup career pages (priority)
│   ├── linkedin_free_scraper.py     # LinkedIn public job search
│   └── ...                          # YC, Wellfound, Builtin, Dice
├── matcher/
│   └── resume_matcher.py            # NLP resume-job matching (both resumes)
├── contacts/
│   └── contact_finder.py            # Role-specific LinkedIn contact finder
├── emailer/
│   ├── composer.py                  # HTML email builder
│   └── sender.py                    # Gmail SMTP sender
├── db/
│   └── database.py                  # SQLite job/contact storage
├── config/
│   └── settings.py                  # Filters, schedule, keywords
├── run_scrape.py                    # Full scrape + match + store pipeline
└── send_now.py                      # Send digest email immediately
```

---

## How It Works

```
GitHub Actions (cron)
       ↓
run_scrape.py
  → Scrape 117+ career pages + LinkedIn
  → Filter (USA, startup, no staffing, no senior)
  → NLP match against AI/ML Resume + DA Resume
  → Store matched jobs in SQLite
  → Find 10 LinkedIn contacts per job
       ↓
send_now.py
  → Build HTML email with job table + contact table
  → Send via Gmail SMTP → htrivedi1107@gmail.com
```

---

## Sample Email Output

Each email includes:
- **Job title** with apply link
- **Company**, location, source
- **AI/ML Resume %** and **Data Analytics Resume %** side by side
- **H1B sponsorship** status badge
- **10 LinkedIn contacts** with "View on LinkedIn" button (Name + Title only)

---

## Setup (Self-Hosting)

1. Clone the repo
2. Install dependencies: `pip install -r requirements.txt`
3. Add GitHub secret: `GMAIL_APP_PASSWORD` (Gmail App Password)
4. Push to `main` — GitHub Actions handles the rest

---

*Built by [Het Trivedi](https://github.com/hetrived) · Data Scientist · Automated with GitHub Actions*
