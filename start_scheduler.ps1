# Run this once to start the daily email scheduler
# Emails go out at: 10am, 2pm, 4:30pm, 8pm, 10pm EST

$env:GMAIL_APP_PASSWORD = "qxewvqtuozhjdwpp"
$env:PYTHONIOENCODING   = "utf-8"

Write-Host "Starting job hunt scheduler..." -ForegroundColor Green
Write-Host "Emails scheduled: 10am | 2pm | 4:30pm | 8pm | 10pm EST" -ForegroundColor Cyan
Write-Host "Press Ctrl+C to stop." -ForegroundColor Yellow

# Re-scrape fresh jobs before starting scheduler
.\venv\Scripts\python run_scrape.py

# Start the email scheduler (runs indefinitely)
.\venv\Scripts\python -m emailer.scheduler
