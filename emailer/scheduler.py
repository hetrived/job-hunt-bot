"""
Schedules 5 email digests per day at:
  10:00 AM, 2:00 PM, 4:30 PM, 8:00 PM, 10:00 PM  EST

Uses APScheduler. Run this as a persistent process (or Windows Task Scheduler).
"""
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
import datetime

from db.database import get_unnotified_jobs, get_contacts_for_job, mark_emailed
from emailer.composer import build_email_html
from emailer.sender import send_digest

EST = pytz.timezone("America/New_York")

SCHEDULE = [
    {"hour": 10, "minute": 0,  "label": "Morning"},
    {"hour": 14, "minute": 0,  "label": "Afternoon"},
    {"hour": 16, "minute": 30, "label": "Late Afternoon"},
    {"hour": 20, "minute": 0,  "label": "Evening"},
    {"hour": 22, "minute": 0,  "label": "Night"},
]

# Mon=0 … Fri=4
WEEKDAYS = {0, 1, 2, 3, 4}


def send_job_digest():
    # Skip weekends
    if datetime.now(EST).weekday() not in WEEKDAYS:
        print("[Scheduler] Weekend — skipping.")
        return

    jobs = get_unnotified_jobs(limit=30)
    if not jobs:
        print("[Scheduler] No new jobs to report.")
        return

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

    now_est = datetime.datetime.now(EST)
    subject = f"🎯 {len(jobs_with_contacts)} Startup Jobs Matched — {now_est.strftime('%b %d, %I:%M %p EST')}"
    html    = build_email_html(jobs_with_contacts)
    ok      = send_digest(subject, html)

    if ok:
        mark_emailed([item["job"]["id"] for item in jobs_with_contacts])


def start():
    scheduler = BlockingScheduler(timezone=EST)
    for slot in SCHEDULE:
        scheduler.add_job(
            send_job_digest,
            CronTrigger(day_of_week="mon-fri", hour=slot["hour"], minute=slot["minute"], timezone=EST),
            id=f"digest_{slot['label'].lower().replace(' ','_')}",
            name=f"Digest — {slot['label']}",
            misfire_grace_time=300,
        )
        print(f"[Scheduler] Queued: {slot['label']} at {slot['hour']:02d}:{slot['minute']:02d} EST (Mon-Fri)")

    print("[Scheduler] Running. Press Ctrl+C to stop.")
    scheduler.start()


if __name__ == "__main__":
    start()
