'use strict';
/* POST /api/lead
   Body (JSON): { id, brand, name, phone, category?, plan?, source, page?, website? }
   Saves the lead in Postgres and emails it to LEAD_EMAIL_TO, both with the same reference ID.
   The browser opens WhatsApp itself with that ID, so a lead is never lost if one channel fails. */
const crypto = require('crypto');
const { makeId, validateLead } = require('./_lib/lead-core');
const db = require('./_lib/db');
const mailer = require('./_lib/mailer');

const RATE = { max: 5, minutes: 10 };

function ipOf(req) {
  const f = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();
  return f || req.headers['x-real-ip'] || (req.socket && req.socket.remoteAddress) || '';
}
function hashIp(ip) {
  return crypto.createHash('sha256').update((process.env.LEAD_IP_SALT || 'orakser-leads') + '|' + ip).digest('hex').slice(0, 32);
}
async function readBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') { try { return JSON.parse(req.body); } catch (e) { return null; } }
  const chunks = []; let size = 0;
  for await (const c of req) { size += c.length; if (size > 16384) return null; chunks.push(c); }
  try { return JSON.parse(Buffer.concat(chunks).toString('utf8') || '{}'); } catch (e) { return null; }
}
function send(res, code, obj) {
  res.statusCode = code;
  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'no-store');
  res.end(JSON.stringify(obj));
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return send(res, 405, { ok: false, error: 'Method not allowed' }); }

  const body = await readBody(req);
  // Honeypot: real visitors never fill the hidden "website" field.
  if (body && body.website) return send(res, 200, { ok: true, id: body.id || makeId() });

  const v = validateLead(body);
  if (v.error) return send(res, 400, { ok: false, error: v.error });
  const lead = v.lead;
  if (!lead.id) lead.id = makeId();

  const meta = { userAgent: String(req.headers['user-agent'] || '').slice(0, 300), ipHash: hashIp(ipOf(req)) };
  const out = { ok: true, id: lead.id, stored: false, emailed: false };

  // 1) Database
  if (db.configured()) {
    try {
      if (await db.recentCount(meta.ipHash, RATE.minutes) >= RATE.max) {
        return send(res, 429, { ok: false, id: lead.id, error: 'Too many requests. Please try again in a few minutes.' });
      }
      let r = await db.insertLead(lead, meta);
      if (r === 'taken') { lead.id = makeId(); out.id = lead.id; r = await db.insertLead(lead, meta); }
      if (r && r.duplicate) {
        // Same request sent twice (retry or double click): do not email again.
        return send(res, 200, Object.assign(out, { stored: true, emailed: r.emailStatus === 'sent', duplicate: true }));
      }
      out.stored = r === 'inserted';
    } catch (e) {
      console.error('[lead] db error', lead.id, e.message);
      out.dbError = true;
    }
  }

  // 2) Email
  if (mailer.configured()) {
    try {
      await mailer.sendLeadEmail(lead);
      out.emailed = true;
      if (out.stored) await db.setEmailStatus(lead.id, 'sent').catch(() => {});
    } catch (e) {
      console.error('[lead] email error', lead.id, e.message);
      if (out.stored) await db.setEmailStatus(lead.id, 'failed', e.message).catch(() => {});
    }
  } else if (out.stored) {
    await db.setEmailStatus(lead.id, 'skipped', 'SMTP not configured').catch(() => {});
  }

  if (!out.stored && !out.emailed) out.ok = false;
  return send(res, out.ok ? 200 : 502, out);
};
