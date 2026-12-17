'use strict';
/* Lead rules shared by the API: reference IDs, validation and the email body.
   The browser makes the same kind of ID (see script.js), so WhatsApp, the email
   and the database row all carry one reference. */
const crypto = require('crypto');

// No 0/O, 1/I/L or U: easy to read out on a phone call.
const ALPHABET = '23456789ABCDEFGHJKMNPQRSTVWXYZ';
const ID_RE = /^ORK-\d{6}-[23456789ABCDEFGHJKMNPQRSTVWXYZ]{6}$/;

const SOURCES = ['Hero form', 'Bottom form', 'Website chat'];
const LIMITS = { brand: 120, name: 80, category: 60, plan: 60, page: 300 };

function makeId(now = new Date()) {
  const d = now.toISOString().slice(2, 10).replace(/-/g, ''); // YYMMDD (UTC)
  let r = '';
  const bytes = crypto.randomBytes(6);
  for (const b of bytes) r += ALPHABET[b % ALPHABET.length];
  return `ORK-${d}-${r}`;
}

function isId(v) { return typeof v === 'string' && ID_RE.test(v); }

function clean(v, max) {
  return String(v == null ? '' : v).replace(/[\u0000-\u001f\u007f]/g, ' ').trim().replace(/\s+/g, ' ').slice(0, max);
}

// Pakistani mobile: 03XXXXXXXXX, 3XXXXXXXXX, 923XXXXXXXXX or +923XXXXXXXXX
function normalizePhone(v) {
  const d = String(v == null ? '' : v).replace(/[^\d+]/g, '');
  const m = d.match(/^(?:\+?92|0)?(3\d{9})$/);
  return m ? '+92' + m[1] : null;
}

function validateLead(body) {
  if (!body || typeof body !== 'object') return { error: 'Invalid request.' };
  const lead = {
    brand: clean(body.brand, LIMITS.brand),
    name: clean(body.name, LIMITS.name),
    phone: clean(body.phone, 20),
    category: clean(body.category, LIMITS.category) || null,
    plan: clean(body.plan, LIMITS.plan) || null,
    source: SOURCES.includes(body.source) ? body.source : 'Website',
    page: clean(body.page, LIMITS.page) || null,
    id: isId(body.id) ? body.id : null
  };
  if (lead.brand.length < 2) return { error: 'Please enter your brand name.' };
  if (lead.name.length < 2) return { error: 'Please enter your name.' };
  lead.phoneE164 = normalizePhone(lead.phone);
  if (!lead.phoneE164) return { error: 'Please enter a valid Pakistani mobile number.' };
  return { lead };
}

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function renderEmail(lead, when = new Date()) {
  const waBack = 'https://wa.me/' + lead.phoneE164.replace('+', '');
  const time = when.toLocaleString('en-PK', { timeZone: 'Asia/Karachi', dateStyle: 'medium', timeStyle: 'short' });
  const rows = [
    ['Reference ID', lead.id],
    ['Brand', lead.brand],
    ['Name', lead.name],
    ['WhatsApp', lead.phoneE164],
    ['Category', lead.category],
    ['Interested in', lead.plan],
    ['Source', lead.source],
    ['Page', lead.page],
    ['Received', time + ' (PKT)']
  ].filter(r => r[1]);
  const subject = `New lead ${lead.id} | ${lead.brand} | ${lead.name}`;
  const text = rows.map(r => `${r[0]}: ${r[1]}`).join('\n') + `\n\nReply on WhatsApp: ${waBack}\n`;
  const html = `<!doctype html><html><body style="margin:0;background:#F5F8FC;font-family:Arial,Helvetica,sans-serif;color:#0F1B2D">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="padding:24px 12px"><tr><td align="center">
<table role="presentation" width="560" cellpadding="0" cellspacing="0" style="max-width:560px;background:#fff;border:1px solid #E1E7F0;border-top:4px solid #E11D2E;border-radius:8px">
<tr><td style="padding:22px 24px 6px"><div style="font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#E11D2E;font-weight:bold">New trademark lead</div>
<div style="font-size:22px;font-weight:bold;margin-top:6px">${esc(lead.brand)}</div>
<div style="display:inline-block;margin-top:10px;padding:6px 10px;background:#0B1A33;color:#fff;border-radius:4px;font-family:monospace;font-size:15px">${esc(lead.id)}</div></td></tr>
<tr><td style="padding:12px 24px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="font-size:15px">
${rows.map(r => `<tr><td style="padding:8px 0;border-bottom:1px solid #E1E7F0;color:#56637A;width:130px">${esc(r[0])}</td><td style="padding:8px 0;border-bottom:1px solid #E1E7F0;font-weight:bold">${esc(r[1])}</td></tr>`).join('\n')}
</table></td></tr>
<tr><td style="padding:8px 24px 24px"><a href="${esc(waBack)}" style="display:inline-block;background:#1FA855;color:#fff;text-decoration:none;font-weight:bold;padding:12px 18px;border-radius:6px">Reply on WhatsApp</a></td></tr>
</table></td></tr></table></body></html>`;
  return { subject, text, html };
}

module.exports = { makeId, isId, normalizePhone, validateLead, renderEmail, SOURCES };
