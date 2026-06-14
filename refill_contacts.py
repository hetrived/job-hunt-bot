"""Re-fill contacts table with LinkedIn search URLs for all stored jobs."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
os.environ["PYTHONIOENCODING"] = "utf-8"

from db.database import get_conn, insert_contact
from contacts.contact_finder import get_contacts

conn = get_conn()
jobs = conn.execute("SELECT id, title, company, url FROM jobs").fetchall()
conn.close()

print(f"Filling contacts for {len(jobs)} jobs...")
for job_id, title, company, url in jobs:
    contacts = get_contacts(company, url, job_title=title, max_contacts=10)
    for c in contacts:
        insert_contact(job_id, c.get("name",""), c.get("title",""),
                       c.get("email",""), c.get("linkedin",""), c.get("source",""))
    print(f"  {company} — {len(contacts)} contacts added")

print("Done.")
