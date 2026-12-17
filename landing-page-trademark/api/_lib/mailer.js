'use strict';
/* Sends the lead email through your own SMTP server (Gmail/Google Workspace, Zoho, cPanel mail, etc.). */
const nodemailer = require('nodemailer');
const { renderEmail } = require('./lead-core');

let transport = null;

function recipients() {
  return String(process.env.LEAD_EMAIL_TO || '').split(/[,;\s]+/).map(s => s.trim()).filter(Boolean);
}

function configured() {
  return !!(process.env.SMTP_HOST && process.env.SMTP_USER && process.env.SMTP_PASS && recipients().length);
}

function getTransport() {
  if (!transport) {
    const port = Number(process.env.SMTP_PORT || 465);
    transport = nodemailer.createTransport({
      host: process.env.SMTP_HOST,
      port,
      secure: process.env.SMTP_SECURE ? process.env.SMTP_SECURE === 'true' : port === 465,
      auth: { user: process.env.SMTP_USER, pass: process.env.SMTP_PASS },
      connectionTimeout: 10000,
      greetingTimeout: 10000,
      socketTimeout: 15000,
      tls: process.env.SMTP_TLS_INSECURE === 'true' ? { rejectUnauthorized: false } : undefined
    });
  }
  return transport;
}

async function sendLeadEmail(lead) {
  const { subject, text, html } = renderEmail(lead);
  const from = process.env.LEAD_EMAIL_FROM || `Orakser Website <${process.env.SMTP_USER}>`;
  return getTransport().sendMail({ from, to: recipients(), subject, text, html, headers: { 'X-Lead-Id': lead.id } });
}

module.exports = { configured, sendLeadEmail, recipients };
