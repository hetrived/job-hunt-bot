# ── Setup Script for Job Hunt Project ──────────────────────────────────────
# Run once in PowerShell from C:\Users\hetri\Job Application\
# > .\setup_env.ps1

Write-Host "Creating virtual environment..." -ForegroundColor Cyan
python -m venv venv
.\venv\Scripts\Activate.ps1

Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

Write-Host ""
Write-Host "═══ SET YOUR API KEYS (required for contacts + LinkedIn) ═══" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Gmail App Password (for sending emails):"
Write-Host "   Google Account → Security → 2-Step Verification → App Passwords"
Write-Host "   [setx GMAIL_APP_PASSWORD 'your_16_char_password']"
Write-Host ""
Write-Host "2. Hunter.io (free 25 searches/mo):"
Write-Host "   https://hunter.io → API → copy key"
Write-Host "   [setx HUNTER_API_KEY 'your_key']"
Write-Host ""
Write-Host "3. Apollo.io (free 50 exports/mo):"
Write-Host "   https://app.apollo.io → Settings → Integrations → API"
Write-Host "   [setx APOLLO_API_KEY 'your_key']"
Write-Host ""
Write-Host "4. RapidAPI (LinkedIn jobs via JSearch — ~$10/mo):"
Write-Host "   https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch"
Write-Host "   [setx RAPIDAPI_KEY 'your_key']"
Write-Host ""
Write-Host "After setting keys, run:" -ForegroundColor Green
Write-Host "   python main.py              # full run + start 5x/day scheduler"
Write-Host "   python main.py --scrape     # scrape + store only"
Write-Host "   python main.py --email-now  # test by sending digest immediately"
