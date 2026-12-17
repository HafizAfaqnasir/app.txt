'use strict';
/* Postgres storage for leads (works with Neon, Supabase, Vercel Postgres or any Postgres). */
const { Pool } = require('pg');

// Same as db/schema.sql (a test keeps the two in sync).
const SCHEMA = `
CREATE TABLE IF NOT EXISTS leads (
  id            text PRIMARY KEY,                 -- e.g. ORK-261217-7KQ2MX, same as in WhatsApp and email
  created_at    timestamptz NOT NULL DEFAULT now(),
  brand         text NOT NULL,
  client_name   text NOT NULL,
  phone         text NOT NULL,                    -- as typed
  phone_e164    text NOT NULL,                    -- +923001234567
  category      text,
  plan          text,
  source        text NOT NULL,                    -- Hero form, Bottom form, Website chat
  page_url      text,
  user_agent    text,
  ip_hash       text,                             -- salted hash, never the raw IP
  email_status  text NOT NULL DEFAULT 'pending',  -- pending, sent, failed, skipped
  email_error   text,
  emailed_at    timestamptz
);
CREATE INDEX IF NOT EXISTS leads_created_at_idx ON leads (created_at DESC);
CREATE INDEX IF NOT EXISTS leads_ip_recent_idx ON leads (ip_hash, created_at);
`;

let pool = null;
let schemaReady = null;

function configured() { return !!process.env.DATABASE_URL; }

function getPool() {
  if (!pool) {
    const url = process.env.DATABASE_URL;
    const local = /@(localhost|127\.0\.0\.1)[:/]/.test(url) || /host=\/|%2F/.test(url);
    pool = new Pool({
      connectionString: url,
      ssl: local || process.env.DATABASE_SSL === 'false' ? false : { rejectUnauthorized: false },
      max: 2,
      idleTimeoutMillis: 10000,
      connectionTimeoutMillis: 8000
    });
  }
  return pool;
}

function ensureSchema() {
  if (!schemaReady) {
    schemaReady = getPool().query(SCHEMA).catch(e => { schemaReady = null; throw e; });
  }
  return schemaReady;
}

async function recentCount(ipHash, minutes) {
  await ensureSchema();
  const r = await getPool().query(
    "SELECT count(*)::int AS n FROM leads WHERE ip_hash = $1 AND created_at > now() - ($2 || ' minutes')::interval",
    [ipHash, String(minutes)]
  );
  return r.rows[0].n;
}

/* Insert; returns 'inserted', 'duplicate' (same id + same phone, e.g. a retry) or 'taken'. */
async function insertLead(lead, meta) {
  await ensureSchema();
  const r = await getPool().query(
    `INSERT INTO leads (id, brand, client_name, phone, phone_e164, category, plan, source, page_url, user_agent, ip_hash)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11)
     ON CONFLICT (id) DO NOTHING RETURNING id`,
    [lead.id, lead.brand, lead.name, lead.phone, lead.phoneE164, lead.category, lead.plan, lead.source, lead.page, meta.userAgent, meta.ipHash]
  );
  if (r.rowCount === 1) return 'inserted';
  const ex = await getPool().query('SELECT phone_e164, email_status FROM leads WHERE id = $1', [lead.id]);
  if (ex.rows[0] && ex.rows[0].phone_e164 === lead.phoneE164) return { duplicate: true, emailStatus: ex.rows[0].email_status };
  return 'taken';
}

async function setEmailStatus(id, status, error) {
  await getPool().query(
    "UPDATE leads SET email_status = $2, email_error = $3, emailed_at = CASE WHEN $2 = 'sent' THEN now() ELSE emailed_at END WHERE id = $1",
    [id, status, error ? String(error).slice(0, 500) : null]
  );
}

module.exports = { configured, recentCount, insertLead, setEmailStatus, getPool, SCHEMA };
