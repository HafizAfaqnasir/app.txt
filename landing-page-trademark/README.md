# Orakser — Trademark Registration Landing Page

Static site (HTML + CSS + JS) plus one serverless function, `api/lead.js`, for leads.

## How a lead works
Every form submit (hero form, bottom form, chatbot) gets one reference ID like `ORK-261217-5T8FGC`.
The same ID appears in:
1. the WhatsApp message the visitor sends,
2. the thank-you screen,
3. the lead email sent to `LEAD_EMAIL_TO`,
4. the `leads` table in Postgres.

If WhatsApp is never sent, the email and the database row still arrive with the ID.
If the database is down, the email is still sent. If email fails, the row is saved with `email_status = failed`.

## Run locally (VS Code)

    npm install
    cp .env.example .env.local   # fill in real values
    node scripts/dev-server.js   # http://localhost:3000

## Deploy on Vercel
1. vercel.com → Add New → Project → import this GitHub repo.
2. Root Directory: `landing-page-trademark`
3. Framework Preset: Other. Leave the build command and output directory empty.
4. Settings → Environment Variables: add every variable from `.env.example` with real values.
5. Database: Storage tab → create a Neon Postgres database. It sets `DATABASE_URL` for you.
6. Redeploy.

Gmail / Google Workspace: use `smtp.gmail.com`, port 465, and an App Password (Google Account → Security → App passwords), not the normal password.

## WhatsApp number
Change it in one place, `index.html`:

    <meta name="orakser-whatsapp" content="923000091881">

For testing, put your own number there, test, then put the real number back.

## See the leads
Open the database dashboard (Neon / Supabase SQL editor) and run:

    select id, created_at, brand, client_name, phone, source, email_status
    from leads order by created_at desc;

## Tests

    npm test                                         # unit tests
    TEST_DATABASE_URL=postgresql://... npm test      # plus database + email integration tests
