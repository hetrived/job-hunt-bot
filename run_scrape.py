"""
Full scrape + match + store pipeline.
Order: company career pages FIRST, then aggregators.
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.environ["PYTHONIOENCODING"] = "utf-8"

# DB is kept across runs so already-emailed jobs are never re-sent.
# INSERT OR IGNORE on unique URL ensures no duplicates are added.

from db.database import init_db, insert_job, insert_contact
from matcher.resume_matcher import filter_and_score
from contacts.contact_finder import get_contacts

# 1st — company career pages directly
import scrapers.company_careers_scraper as company_careers

# 2nd — aggregators / portals
import scrapers.linkedin_free_scraper    as linkedin
import scrapers.dynamic_startups_scraper as dynamic_startups
import scrapers.yc_scraper               as yc
import scrapers.wellfound_scraper        as wellfound
import scrapers.builtin_scraper          as builtin_
import scrapers.dice_scraper             as dice


def main():
    init_db()
    raw = []

    print("\n=== STEP 1: COMPANY CAREER PAGES (priority) ===")
    raw.extend(company_careers.run())

    print("\n=== STEP 2: JOB PORTALS / AGGREGATORS ===")
    raw.extend(linkedin.run())
    raw.extend(dynamic_startups.run())
    raw.extend(yc.run())
    raw.extend(wellfound.run())
    raw.extend(builtin_.run())
    raw.extend(dice.run())

    # Deduplicate across all sources by URL
    seen = set()
    unique = []
    for j in raw:
        key = j.get("url") or (j.get("title","") + j.get("company",""))
        if key and key not in seen:
            seen.add(key)
            unique.append(j)

    print(f"\nTotal unique raw jobs: {len(unique)}")

    print("\n=== STEP 3: MATCHING AGAINST BOTH RESUMES ===")
    matched = filter_and_score(unique)

    print(f"\n=== STEP 4: STORING + FINDING CONTACTS ===")
    stored = 0
    for job in matched:
        jid = insert_job(
            title          = job["title"],
            company        = job["company"],
            location       = job["location"],
            url            = job["url"],
            source         = job["source"],
            description    = job.get("description", ""),
            match_score    = job["match_score"],
            h1b            = job["h1b_confirmed"],
            resume_version = job.get("resume_version", ""),
            score_aiml     = job.get("score_aiml", 0.0),
            score_da       = job.get("score_da", 0.0),
        )
        if jid:
            stored += 1
            contacts = get_contacts(job["company"], job["url"], job_title=job["title"], max_contacts=10)
            for c in contacts:
                insert_contact(jid, c.get("name",""), c.get("title",""),
                               c.get("email",""), c.get("linkedin",""), c.get("source",""))
            h1b_tag = "[H1B]" if job["h1b_confirmed"] else ""
            print(f"  [{job['match_score']*100:.0f}%] {h1b_tag} {job['company']} | "
                  f"{job['title']} | {job.get('resume_version','')} | {job['source']}")

    print(f"\nDone. {stored} jobs stored in db/jobs.db")


if __name__ == "__main__":
    main()
