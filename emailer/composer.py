"""
Composes the daily digest email.
Shows: job title, company, location, apply link, match %, which resume matched, contact emails.
"""
from datetime import datetime


def build_email_html(jobs_with_contacts: list[dict]) -> str:
    now = datetime.now().strftime("%B %d, %Y %I:%M %p EST")
    job_rows = ""
    contact_sections = ""

    for idx, item in enumerate(jobs_with_contacts, 1):
        job      = item["job"]
        contacts = item["contacts"]

        s_aiml      = job.get("score_aiml", 0.0)
        s_da        = job.get("score_da", 0.0)
        best_resume = job.get("resume_version", "")
        h1b_badge   = "YES" if job.get("h1b_confirmed") else "Verify"
        h1b_color   = "#4CAF50" if job.get("h1b_confirmed") else "#FF9800"
        source      = job.get("source", "").replace("_", " ").upper()
        title       = job.get("title", "")
        company     = job.get("company", "")
        location    = job.get("location", "")
        url         = job.get("url", "#")

        aiml_pct  = f"{s_aiml*100:.0f}%"
        da_pct    = f"{s_da*100:.0f}%"
        aiml_bold = "font-weight:bold;" if "AI/ML" in best_resume else "opacity:0.7;"
        da_bold   = "font-weight:bold;" if "Analytics" in best_resume else "opacity:0.7;"
        aiml_bg   = "#4CAF50" if "AI/ML" in best_resume else "#e0e0e0"
        da_bg     = "#0077b5" if "Analytics" in best_resume else "#e0e0e0"
        aiml_fc   = "white" if "AI/ML" in best_resume else "#555"
        da_fc     = "white" if "Analytics" in best_resume else "#555"

        scores_html = f"""
          <div style="display:flex;gap:4px;justify-content:center;flex-wrap:wrap;">
            <span style="background:{aiml_bg};color:{aiml_fc};padding:3px 7px;border-radius:10px;
                         font-size:11px;{aiml_bold}">AI/ML: {aiml_pct}</span>
            <span style="background:{da_bg};color:{da_fc};padding:3px 7px;border-radius:10px;
                         font-size:11px;{da_bold}">DA: {da_pct}</span>
          </div>"""

        job_rows += f"""
        <tr style="border-bottom:1px solid #e8e8e8;background:{'#fff' if idx%2==0 else '#fafafa'}">
          <td style="padding:12px 10px;font-weight:600;color:#1a1a2e;font-size:14px;">
            {idx}. <a href="{url}" style="color:#0077b5;text-decoration:none;">{title}</a>
          </td>
          <td style="padding:12px 10px;font-size:14px;">{company}</td>
          <td style="padding:12px 10px;font-size:13px;color:#555;">{location}</td>
          <td style="padding:12px 10px;text-align:center;">{scores_html}</td>
          <td style="padding:12px 10px;text-align:center;">
            <span style="background:{h1b_color};color:white;padding:3px 8px;border-radius:10px;font-size:12px;">{h1b_badge}</span>
          </td>
          <td style="padding:12px 10px;font-size:13px;color:#888;">{source}</td>
          <td style="padding:12px 10px;text-align:center;">
            <a href="{url}" style="background:#0077b5;color:white;padding:6px 14px;border-radius:6px;text-decoration:none;font-size:13px;">Apply</a>
          </td>
        </tr>"""

        # Contact rows for this job — always shown, even if empty
        contact_rows = ""
        if contacts:
            for c in contacts:
                name     = c.get("name", "—")
                ctitle   = c.get("title", "—")
                linkedin = c.get("linkedin", "")
                li_display = (
                    f'<a href="{linkedin}" target="_blank" '
                    f'style="background:#0077b5;color:white;padding:4px 14px;border-radius:4px;'
                    f'text-decoration:none;font-size:12px;font-weight:bold;">View on LinkedIn</a>'
                ) if linkedin else '<span style="color:#bbb;font-size:12px;">Not found</span>'
                contact_rows += f"""
                <tr style="border-bottom:1px solid #f0f0f0;">
                  <td style="padding:8px 12px;font-size:13px;font-weight:500;">{name}</td>
                  <td style="padding:8px 12px;font-size:13px;color:#555;">{ctitle}</td>
                  <td style="padding:8px 12px;font-size:13px;">{li_display}</td>
                </tr>"""
        else:
            contact_rows = """
                <tr>
                  <td colspan="3" style="padding:12px 10px;font-size:13px;color:#999;font-style:italic;">
                    No contacts found for this company yet.
                  </td>
                </tr>"""

        contact_sections += f"""
            <div style="margin:16px 0;border:1px solid #e0e0e0;border-radius:8px;overflow:hidden;">
              <div style="background:#1a1a2e;padding:10px 16px;display:flex;justify-content:space-between;align-items:center;">
                <span style="color:white;font-weight:bold;font-size:14px;">{idx}. {company} — {title}</span>
                <span style="background:#4CAF50;color:white;padding:2px 10px;border-radius:10px;font-size:12px;">AI/ML: {aiml_pct} · DA: {da_pct}</span>
              </div>
              <div style="padding:0 0 8px;">
                <table width="100%" cellpadding="0" cellspacing="0" style="font-size:13px;">
                  <tr style="background:#f5f5f5;font-weight:bold;">
                    <th style="padding:8px 12px;text-align:left;font-size:12px;">Name</th>
                    <th style="padding:8px 12px;text-align:left;font-size:12px;">Title</th>
                    <th style="padding:8px 12px;text-align:left;font-size:12px;">LinkedIn</th>
                  </tr>
                  {contact_rows}
                </table>
              </div>
              <div style="padding:6px 16px 12px;">
                <a href="{url}" style="background:#0077b5;color:white;padding:7px 18px;border-radius:6px;text-decoration:none;font-size:13px;">
                  View Job Posting
                </a>
              </div>
            </div>"""

    no_contacts_note = ""
    if not any(item["contacts"] for item in jobs_with_contacts):
        no_contacts_note = """<div style="padding:14px;background:#fff3cd;border-radius:6px;font-size:13px;margin:10px 0;">
          <strong>Note:</strong> Add Hunter.io and Apollo.io API keys (both free tiers) to get contact emails automatically.
          Get Hunter.io key at <a href="https://hunter.io">hunter.io</a> (free 25/mo) and
          Apollo at <a href="https://apollo.io">apollo.io</a> (free 50/mo).
        </div>"""

    html = f"""<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f4f4f4;font-family:Arial,Helvetica,sans-serif;">
<div style="max-width:960px;margin:20px auto;background:white;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,0.1);">

  <!-- Header -->
  <div style="background:linear-gradient(135deg,#1a1a2e 0%,#16213e 50%,#0077b5 100%);padding:28px 32px;">
    <h1 style="margin:0;color:white;font-size:24px;">Het's Startup Job Hunt</h1>
    <p style="margin:8px 0 0;color:rgba(255,255,255,0.8);font-size:14px;">
      {now} &nbsp;·&nbsp; <strong style="color:#7ecff4;">{len(jobs_with_contacts)} new jobs</strong> matched to your resume
    </p>
  </div>

  <div style="padding:24px 28px;">

    <!-- Filter summary -->
    <div style="background:#e8f4fd;border-left:4px solid #0077b5;padding:10px 16px;border-radius:4px;margin-bottom:20px;font-size:13px;color:#333;">
      Filters active: <strong>USA only</strong> &middot; <strong>Full-time</strong> &middot;
      <strong>No staffing/consulting</strong> &middot; <strong>Startups only</strong> &middot;
      <strong>H1B sponsorship checked</strong>
    </div>

    <!-- Jobs table -->
    <h2 style="color:#1a1a2e;font-size:18px;margin:0 0 12px;">Matched Jobs</h2>
    <div style="overflow-x:auto;">
    <table width="100%" cellpadding="0" cellspacing="0"
           style="border-collapse:collapse;border:1px solid #e0e0e0;border-radius:8px;overflow:hidden;min-width:700px;">
      <thead>
        <tr style="background:#1a1a2e;">
          <th style="padding:12px 10px;color:white;text-align:left;font-size:13px;"># Title</th>
          <th style="padding:12px 10px;color:white;text-align:left;font-size:13px;">Company</th>
          <th style="padding:12px 10px;color:white;text-align:left;font-size:13px;">Location</th>
          <th style="padding:12px 10px;color:white;text-align:center;font-size:13px;">Resume Match %</th>
          <th style="padding:12px 10px;color:white;text-align:center;font-size:13px;">H1B</th>
          <th style="padding:12px 10px;color:white;text-align:left;font-size:13px;">Source</th>
          <th style="padding:12px 10px;color:white;text-align:center;font-size:13px;">Apply</th>
        </tr>
      </thead>
      <tbody>
        {job_rows}
      </tbody>
    </table>
    </div>

    <!-- Contacts section -->
    <h2 style="color:#1a1a2e;font-size:18px;margin:28px 0 12px;">Decision Maker Contacts</h2>
    <p style="font-size:13px;color:#666;margin:0 0 16px;">
      Up to 10 contacts per company — CEO, CTO, Head of Data, Hiring Manager, etc.
    </p>
    {no_contacts_note}
    {contact_sections if contact_sections else
     '<p style="color:#999;font-size:13px;">No contact emails found. Add Hunter.io/Apollo API keys.</p>'}

    <!-- Footer -->
    <div style="margin-top:28px;padding-top:16px;border-top:1px solid #eee;font-size:12px;color:#aaa;text-align:center;">
      Sent by Het's Job Hunt Bot &middot; htrivedi1107@gmail.com &middot; Jobs sourced from company career pages, LinkedIn, YC, Wellfound, Builtin
    </div>
  </div>
</div>
</body>
</html>"""
    return html
