import sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.environ["PYTHONIOENCODING"] = "utf-8"
# GMAIL_APP_PASSWORD is set via environment (GitHub secret or local .bat file)

from db.database import get_unnotified_jobs, get_contacts_for_job, mark_emailed
from emailer.composer import build_email_html
from emailer.sender import send_digest
from datetime import datetime
import pytz

EST = pytz.timezone("America/New_York")
jobs = get_unnotified_jobs(limit=50)
print(f"Jobs to send: {len(jobs)}")

jobs_with_contacts = []
for row in jobs:
    job_id, title, company, location, url, match_score, h1b, resume_version, source, score_aiml, score_da = row
    contacts = get_contacts_for_job(job_id)
    jobs_with_contacts.append({
        "job": {
            "id":             job_id,
            "title":          title,
            "company":        company,
            "location":       location,
            "url":            url,
            "match_score":    match_score,
            "h1b_confirmed":  h1b,
            "resume_version": resume_version or "General Resume",
            "source":         source or "mixed",
            "score_aiml":     score_aiml or 0.0,
            "score_da":       score_da or 0.0,
        },
        "contacts": [
            {"name": c[0], "title": c[1], "email": c[2], "linkedin": c[3]}
            for c in contacts
        ],
    })

now = datetime.now(EST).strftime("%b %d, %I:%M %p EST")
subject = f"Your Startup Job Matches — {len(jobs_with_contacts)} Jobs Found ({now})"
html = build_email_html(jobs_with_contacts)
ok = send_digest(subject, html)

if ok:
    mark_emailed([item["job"]["id"] for item in jobs_with_contacts])
    print(f"Sent digest with {len(jobs_with_contacts)} jobs.")
else:
    print("Send failed.")
