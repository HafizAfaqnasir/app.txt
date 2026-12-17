'use strict';
/* Run: npm test
   Integration tests need a throwaway Postgres: set TEST_DATABASE_URL (they are skipped otherwise).
   Emails go to a local SMTP server started by the test, never to the internet. */
const test = require('node:test');
const assert = require('node:assert/strict');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { SMTPServer } = require('smtp-server');
const core = require('../api/_lib/lead-core');

const API = path.join(__dirname, '..', 'api');
const DBURL = process.env.TEST_DATABASE_URL;

/* ---------- Unit ---------- */
test('reference IDs: format and uniqueness', () => {
  const seen = new Set();
  for (let i = 0; i < 20000; i++) {
    const id = core.makeId();
    assert.match(id, /^ORK-\d{6}-[23456789ABCDEFGHJKMNPQRSTVWXYZ]{6}$/);
    seen.add(id);
  }
  assert.equal(seen.size, 20000);
  assert.ok(core.makeId(new Date('2026-12-17T10:00:00Z')).startsWith('ORK-261217-'));
  assert.equal(core.isId('ORK-261217-ABC123'), false); // 1 is not in the alphabet
  assert.equal(core.isId('ORK-261217-7KQ2MX'), true);
});

test('Pakistani mobile numbers are normalised', () => {
  for (const v of ['0300 1234567', '03001234567', '+92 300 1234567', '923001234567', '3001234567', '0300-123-4567'])
    assert.equal(core.normalizePhone(v), '+923001234567', v);
  for (const v of ['0300 123456', '0423 1234567', '12345', '', null, '+1 300 1234567'])
    assert.equal(core.normalizePhone(v), null, String(v));
});

test('validation: required fields, limits, unknown source, bad id', () => {
  assert.match(core.validateLead({ name: 'Ali', phone: '03001234567' }).error, /brand/);
  assert.match(core.validateLead({ brand: 'Crescent', phone: '03001234567' }).error, /name/);
  assert.match(core.validateLead({ brand: 'Crescent', name: 'Ali', phone: '123' }).error, /mobile/);
  const ok = core.validateLead({ brand: '  Crescent   Foods ', name: 'Ali\nKhan', phone: '0300 1234567', source: 'Evil', id: 'x', brandX: 1 });
  assert.equal(ok.lead.brand, 'Crescent Foods');
  assert.equal(ok.lead.name, 'Ali Khan');
  assert.equal(ok.lead.source, 'Website');
  assert.equal(ok.lead.id, null);
  assert.equal(core.validateLead({ brand: 'x'.repeat(500), name: 'Ali', phone: '03001234567' }).lead.brand.length, 120);
});

test('email escapes HTML and carries the reference', () => {
  const lead = core.validateLead({ id: 'ORK-261217-7KQ2MX', brand: '<script>alert(1)</script>', name: 'Ali "Khan"', phone: '03001234567', source: 'Hero form' }).lead;
  const m = core.renderEmail(lead);
  assert.ok(!m.html.includes('<script>'));
  assert.ok(m.html.includes('&lt;script&gt;'));
  assert.ok(m.subject.includes('ORK-261217-7KQ2MX'));
  assert.ok(m.text.includes('Reference ID: ORK-261217-7KQ2MX'));
  assert.ok(m.text.includes('https://wa.me/923001234567'));
});

test('db/schema.sql and the schema in api/_lib/db.js match', () => {
  const file = fs.readFileSync(path.join(__dirname, '..', 'db', 'schema.sql'), 'utf8').split('\n').slice(1).join('\n').trim();
  delete require.cache[require.resolve('../api/_lib/db')];
  assert.equal(require('../api/_lib/db').SCHEMA.trim(), file);
});

/* ---------- Integration: real Postgres + local SMTP ---------- */
function startSmtp() {
  const mails = [];
  const server = new SMTPServer({
    authOptional: true, allowInsecureAuth: true, disabledCommands: ['STARTTLS'], logger: false,
    onAuth(auth, s, cb) { cb(null, { user: auth.username }); },
    onData(stream, session, cb) {
      let raw = ''; stream.on('data', c => { raw += c; });
      stream.on('end', () => { mails.push({ to: session.envelope.rcptTo.map(r => r.address), raw }); cb(); });
    }
  });
  return new Promise(res => server.listen(0, '127.0.0.1', () => res({ server, mails, port: server.server.address().port })));
}

let current = null;
async function loadApi(env) {
  if (current && current.db) await current.db.getPool().end().catch(() => {});
  for (const k of ['DATABASE_URL', 'SMTP_HOST', 'SMTP_PORT', 'SMTP_USER', 'SMTP_PASS', 'SMTP_SECURE', 'LEAD_EMAIL_TO', 'LEAD_EMAIL_FROM']) delete process.env[k];
  Object.assign(process.env, env);
  for (const k of Object.keys(require.cache)) if (k.startsWith(API)) delete require.cache[k];
  current = { handler: require('../api/lead'), db: require('../api/_lib/db') };
  return current.handler;
}

function call(server, body, { method = 'POST', ip = '10.0.0.1' } = {}) {
  return new Promise((resolve, reject) => {
    const data = body == null ? '' : JSON.stringify(body);
    const req = http.request({ host: '127.0.0.1', port: server.address().port, path: '/api/lead', method,
      headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': ip, 'User-Agent': 'lead-test' } }, res => {
      let out = ''; res.on('data', c => { out += c; });
      res.on('end', () => resolve({ status: res.statusCode, body: out ? JSON.parse(out) : null }));
    });
    req.on('error', reject); req.end(data);
  });
}

const lead = (o = {}) => Object.assign({ id: core.makeId(), brand: 'Crescent Foods', name: 'Ali Khan', phone: '0300 1234567', source: 'Hero form', page: 'http://localhost/' }, o);

test('integration', { skip: !DBURL && 'set TEST_DATABASE_URL to run' }, async t => {
  const smtp = await startSmtp();
  let handler;
  const server = http.createServer((req, res) => handler(req, res));
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const { Client } = require('pg');
  const pg = new Client({ connectionString: DBURL }); await pg.connect();
  await pg.query('DROP TABLE IF EXISTS leads');
  const row = async id => (await pg.query('SELECT * FROM leads WHERE id = $1', [id])).rows[0];
  const smtpEnv = { SMTP_HOST: '127.0.0.1', SMTP_PORT: String(smtp.port), SMTP_SECURE: 'false', SMTP_USER: 'website@orakser.test', SMTP_PASS: 'x',
    LEAD_EMAIL_TO: 'leads1@orakser.test, leads2@orakser.test;leads3@orakser.test' };

  handler = await loadApi(Object.assign({ DATABASE_URL: DBURL }, smtpEnv));

  await t.test('valid lead: stored and emailed to all recipients with the same ID', async () => {
    const l = lead();
    const r = await call(server, l);
    assert.equal(r.status, 200); assert.deepEqual([r.body.ok, r.body.id, r.body.stored, r.body.emailed], [true, l.id, true, true]);
    const db = await row(l.id);
    assert.equal(db.brand, 'Crescent Foods'); assert.equal(db.phone_e164, '+923001234567'); assert.equal(db.email_status, 'sent');
    assert.equal(db.source, 'Hero form'); assert.ok(db.emailed_at); assert.ok(db.ip_hash && !db.ip_hash.includes('10.0.0.1'));
    const mail = smtp.mails.at(-1);
    assert.deepEqual(mail.to, ['leads1@orakser.test', 'leads2@orakser.test', 'leads3@orakser.test']);
    assert.ok(mail.raw.includes(`New lead ${l.id}`)); assert.match(mail.raw, new RegExp(`X-Lead-Id: ${l.id}`, "i"));
  });

  await t.test('same request twice (retry / double click): one row, one email', async () => {
    const l = lead({ phone: '0321 7654321' });
    const before = smtp.mails.length;
    const a = await call(server, l, { ip: '10.0.0.2' }), b = await call(server, l, { ip: '10.0.0.2' });
    assert.equal(a.body.stored, true); assert.equal(b.body.duplicate, true); assert.equal(b.body.id, l.id);
    assert.equal(smtp.mails.length, before + 1);
  });

  await t.test('ID already used by another person: server gives a new one', async () => {
    const first = lead({ phone: '0333 1111111' });
    await call(server, first, { ip: '10.0.0.3' });
    const r = await call(server, lead({ id: first.id, phone: '0345 2222222', name: 'Sara' }), { ip: '10.0.0.3' });
    assert.equal(r.status, 200); assert.notEqual(r.body.id, first.id); assert.equal(r.body.stored, true);
    assert.equal((await row(r.body.id)).client_name, 'Sara');
  });

  await t.test('chatbot lead keeps its category; missing ID is created by the server', async () => {
    const r = await call(server, { brand: 'Pak Chai', name: 'Usman', phone: '+92 312 3456789', category: 'Food and restaurants', source: 'Website chat' }, { ip: '10.0.0.4' });
    assert.ok(core.isId(r.body.id));
    const db = await row(r.body.id);
    assert.equal(db.category, 'Food and restaurants'); assert.equal(db.source, 'Website chat');
  });

  await t.test('bad input is refused and not stored', async () => {
    const n = (await pg.query('SELECT count(*)::int n FROM leads')).rows[0].n;
    assert.equal((await call(server, lead({ phone: '123' }), { ip: '10.0.0.5' })).status, 400);
    assert.equal((await call(server, lead({ brand: '' }), { ip: '10.0.0.5' })).status, 400);
    assert.equal((await call(server, null, { method: 'GET' })).status, 405);
    assert.equal((await pg.query('SELECT count(*)::int n FROM leads')).rows[0].n, n);
  });

  await t.test('bots filling the hidden field are ignored silently', async () => {
    const l = lead({ website: 'http://spam.example' });
    const before = smtp.mails.length;
    const r = await call(server, l, { ip: '10.0.0.6' });
    assert.equal(r.status, 200); assert.equal(await row(l.id), undefined); assert.equal(smtp.mails.length, before);
  });

  await t.test('rate limit: 6th lead from one IP in 10 minutes is refused', async () => {
    const codes = [];
    for (let i = 0; i < 6; i++) codes.push((await call(server, lead({ phone: '0300 98765' + String(i).padStart(2, '0') }), { ip: '10.0.0.7' })).status);
    assert.deepEqual(codes, [200, 200, 200, 200, 200, 429]);
  });

  await t.test('SMTP down: lead still stored, marked failed', async () => {
    handler = await loadApi(Object.assign({ DATABASE_URL: DBURL }, smtpEnv, { SMTP_PORT: '1' }));
    const l = lead();
    const r = await call(server, l, { ip: '10.0.0.8' });
    assert.equal(r.status, 200); assert.equal(r.body.stored, true); assert.equal(r.body.emailed, false);
    const db = await row(l.id); assert.equal(db.email_status, 'failed'); assert.ok(db.email_error);
  });

  await t.test('database down: email still sent with the ID', async () => {
    handler = await loadApi(Object.assign({ DATABASE_URL: 'postgresql://nobody@127.0.0.1:1/none' }, smtpEnv));
    const l = lead();
    const r = await call(server, l, { ip: '10.0.0.9' });
    assert.equal(r.status, 200); assert.equal(r.body.stored, false); assert.equal(r.body.emailed, true);
    assert.ok(smtp.mails.at(-1).raw.includes(l.id));
  });

  await t.test('SMTP not configured: stored and marked skipped', async () => {
    handler = await loadApi({ DATABASE_URL: DBURL });
    const l = lead();
    const r = await call(server, l, { ip: '10.0.0.10' });
    assert.equal(r.body.stored, true); assert.equal((await row(l.id)).email_status, 'skipped');
  });

  await t.test('nothing configured: 502 so the problem is visible', async () => {
    handler = await loadApi({});
    const r = await call(server, lead(), { ip: '10.0.0.11' });
    assert.equal(r.status, 502); assert.equal(r.body.ok, false);
  });

  if (current && current.db) await current.db.getPool().end().catch(() => {});
  await pg.end(); server.close(); smtp.server.close();
});
