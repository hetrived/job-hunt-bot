@echo off
set GMAIL_APP_PASSWORD=qxewvqtuozhjdwpp
set PYTHONIOENCODING=utf-8
cd /d "C:\Users\hetri\Job Application"
"C:\Users\hetri\Job Application\venv\Scripts\python.exe" run_scrape.py
"C:\Users\hetri\Job Application\venv\Scripts\python.exe" send_now.py
