-- Orakser landing page leads. The API also creates this table on first use.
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
