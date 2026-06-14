"""
main.py — Orchestrator
Run this to:
  1. Scrape all job sources
  2. Filter + score against Het's resume
  3. Find contacts for matched jobs
  4. Store everything in SQLite
  5. Start the email scheduler (5x/day)

Usage:
    python main.py              # full run + start scheduler
    python main.py --scrape     # scrape + store only (no scheduler)
    python main.py --email-now  # send digest immediately
    python main.py --schedule   # start scheduler only
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from db.database import init_db, insert_job, insert_contact
from matcher.resume_matcher import filter_and_score
from contacts.contact_finder import get_contacts

import scrapers.wellfound_scraper  as wellfound
import scrapers.yc_scraper         as yc
import scrapers.builtin_scraper    as builtin_
import scrapers.linkedin_scraper   as linkedin
import scrapers.greenhouse_scraper as greenhouse
import scrapers.dice_scraper       as dice


def scrape_all() -> list[dict]:
    print("\n═══ SCRAPING ALL SOURCES ═══")
    raw = []
    raw.extend(wellfound.run())
    raw.extend(yc.run())
    raw.extend(builtin_.run())
    raw.extend(linkedin.run())
    raw.extend(greenhouse.run())
    raw.extend(dice.run())
    print(f"\n[Main] Total raw jobs collected: {len(raw)}")
    return raw


def run_pipeline(send_email_now: bool = False):
    init_db()

    # 1. Scrape
    raw_jobs = scrape_all()

    # 2. Filter + score
    print("\n═══ MATCHING AGAINST RESUME ═══")
    matched = filter_and_score(raw_jobs)

    # 3. Store + find contacts
    print("\n═══ FINDING CONTACTS ═══")
    for job in matched:
        job_id = insert_job(
            title       = job["title"],
            company     = job["company"],
            location    = job["location"],
            url         = job["url"],
            source      = job["source"],
            description = job.get("description", ""),
            match_score = job["match_score"],
            h1b         = job["h1b_confirmed"],
        )
        if job_id:
            contacts = get_contacts(job["company"], job["url"], max_contacts=10)
            for c in contacts:
                insert_contact(
                    job_id   = job_id,
                    name     = c.get("name", ""),
                    title    = c.get("title", ""),
                    email    = c.get("email", ""),
                    linkedin = c.get("linkedin", ""),
                    source   = c.get("source", ""),
                )
            print(f"  ✓ {job['company']} — {job['title']} ({job['match_score']*100:.0f}%) | {len(contacts)} contacts")

    print(f"\n[Main] Pipeline complete. {len(matched)} jobs stored.")

    if send_email_now:
        print("\n═══ SENDING IMMEDIATE DIGEST ═══")
        from emailer.scheduler import send_job_digest
        send_job_digest()


def main():
    args = sys.argv[1:]

    if "--schedule" in args:
        from emailer.scheduler import start
        start()
        return

    if "--email-now" in args:
        init_db()
        from emailer.scheduler import send_job_digest
        send_job_digest()
        return

    scrape_only = "--scrape" in args
    run_pipeline(send_email_now=False)

    if not scrape_only:
        print("\n═══ STARTING SCHEDULER (5 emails/day) ═══")
        from emailer.scheduler import start
        start()


if __name__ == "__main__":
    main()
