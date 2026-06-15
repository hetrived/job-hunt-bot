# Cloudflare Worker — Trigger Bridge

**URL:** `het-job-hunt.htrivedi1107.workers.dev`

## Purpose

cron-job.org cannot make authenticated POST requests (free tier restriction).
This worker acts as a bridge:

```
cron-job.org (GET, no auth)
      ↓
Cloudflare Worker (this file)
      ↓
GitHub Actions workflow_dispatch (POST with GitHub token)
      ↓
Scrape jobs + send email
```

## Schedule (via cron-job.org)

| Time EST | cron-job.org Job ID |
|----------|-------------------|
| 10:05 AM Mon–Fri | 7829954 |
| 2:05 PM Mon–Fri  | 7829955 |
| 4:35 PM Mon–Fri  | 7829956 |
| 8:05 PM Mon–Fri  | 7829957 |
| 10:05 PM Mon–Fri | 7829958 |

## Environment Variables

Set `GITHUB_TOKEN` as a Cloudflare Worker secret (not in code).
