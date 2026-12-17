# Handoff: lead backend go-live (read this first)

Branch: `claude/relaxed-ptolemy-zoat7s` (repo default branch is different; always work on this one).
Folder: `landing-page-trademark/` — static landing page + `api/lead.js` serverless function.
User writes Roman Urdu; reply in Roman Urdu.

## Already done and tested
- Every lead (hero form, bottom form, chatbot) gets one ID `ORK-YYMMDD-XXXXXX`, shared by the
  WhatsApp text, thank-you screen, lead email and Postgres row. See README.md "How a lead works".
- `npm test` passes 17/17 (with `TEST_DATABASE_URL` set, integration tests run against Postgres + a local SMTP capture).
- Browser E2E passed for all three lead sources.
- noindex is on (meta tags + `vercel.json` header). Keep it.

## Vercel state (done by the user through the Chrome extension)
- Two Vercel projects use this repo and Root Directory: `app.txt` (apptxt-eight.vercel.app) and
  `orakser-trademark` (orakser-trademark.vercel.app). Both have Production Branch = this branch.
- On `app.txt`: Neon database `orakser-leads` (Free) connected -> `DATABASE_URL` set;
  `SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=465`, `LEAD_IP_SALT` set (all environments).
- Do NOT touch the other existing Neon database `neon-cinnabar-drum`.
- No paid plans, no billing, no custom domains. Stop at any login / 2FA screen and let the user do it.

## Still to do
1. User saves `SMTP_PASS` (Gmail App Password) in Vercel themselves. Never ask for it in chat.
2. Ask the user for: `SMTP_USER` (Gmail address), `LEAD_EMAIL_TO` (1-3 emails, comma separated).
   Then set `SMTP_USER`, `LEAD_EMAIL_FROM="Orakser Leads <SMTP_USER>"`, `LEAD_EMAIL_TO`.
3. Ask which link clients get. If `orakser-trademark`: connect the SAME `orakser-leads` database
   and the same variables there too (user adds `SMTP_PASS` there separately).
4. Testing: ask the user for their own WhatsApp number (format 92XXXXXXXXXX). Put it in
   `index.html` -> `<meta name="orakser-whatsapp" content="...">`, commit, push. The real number is
   `923000091881`; restore it after testing when the user says so.
5. After push/redeploy, submit a test lead on the live site with the user and confirm:
   same ID in WhatsApp, thank-you screen, email inbox, and Neon (`select * from leads order by created_at desc;`).
   `email_status` should be `sent`. If `failed`, check `email_error` in that row.
