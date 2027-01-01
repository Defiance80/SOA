/* The mailbox. It takes a message from the contact page and emails it to Cory.

   WHY IT EXISTS
   A web page can't send email by itself. Something has to run on a server, and this file does, on Vercel.
   It also keeps two things out of sight that must never be in a page or on GitHub, where anyone could read them:
   the key that lets us send email, and the address the messages go to. Both live in Vercel's settings:

   RESEND_API_KEY   the key from Resend, the company that delivers the email
   CONTACT_TO       the address that receives the messages
   CONTACT_FROM     optional: who the email says it is from, once shadowsascended.com is set up at Resend

   Until then mail comes from Resend's own test address, which only delivers to the address that owns the Resend account.
   Nothing is stored here. The message is passed on and forgotten.

   GET  /api/contact   is the form working?
   POST /api/contact   {"name", "email", "topic", "message"} sends one message
*/
const crypto = require('node:crypto');
const TOPICS = require('../website/content/contact.json').topics;

const RESEND = process.env.RESEND_API || 'https://api.resend.com';   // only the tests change this
const EMAIL = /^[^\s@<>,;:"]+@[^\s@<>,;:"]+\.[^\s@<>,;:"]+$/;
const ready = () => Boolean(process.env.RESEND_API_KEY) && EMAIL.test(process.env.CONTACT_TO || '');

const line = (value, most) => typeof value === 'string' ? value.replace(/[\p{Cc}\p{Zl}\p{Zp}]+/gu, ' ').trim().slice(0, most + 1) : '';   // one line, no hidden characters

/* The cleaned message, or a sentence telling the visitor what to fix. */
function read(body) {
  const name = line(body?.name, 100), email = line(body?.email, 254), topic = line(body?.topic, 100);
  const message = typeof body?.message === 'string' ? body.message.replace(/\r\n?/g, '\n').trim() : '';
  if (!name || name.length > 100) return 'Please add your name.';
  if (email.length > 254 || !EMAIL.test(email)) return 'That email address doesn’t look right. Please check it.';
  if (!TOPICS.includes(topic)) return 'Please choose what your message is about.';
  if (!message) return 'Please write a message.';
  if (message.length > 5000) return 'That message is too long. Please keep it under 5,000 characters.';
  return { name, email, topic, message };
}

/* A brake on floods: 5 messages in 10 minutes from one visitor, 40 in an hour from everybody.
   Vercel may run several copies of this file, and each keeps its own count, so this only slows a flood down.
   The real limit is a rule in Vercel's Firewall: see website/README.md. */
const sentLately = [];
function tooMany(visitor) {
  const now = Date.now();
  while (sentLately.length && now - sentLately[0].at > 3600e3) sentLately.shift();
  if (sentLately.length >= 40 || sentLately.filter(s => s.visitor === visitor && now - s.at < 600e3).length >= 5) return true;
  sentLately.push({ visitor, at: now });
  return false;
}

async function send({ name, email, topic, message }) {
  const letter = JSON.stringify({
    from: process.env.CONTACT_FROM || 'Shadows of Ascension website <onboarding@resend.dev>',
    to: [process.env.CONTACT_TO],
    reply_to: email,                                          // so pressing Reply writes to the visitor
    subject: `${topic}: message from ${name}`,
    text: `${message}\n\n---\nFrom: ${name}\nEmail: ${email}\nAbout: ${topic}\n\nSent from the contact page of the Shadows of Ascension website. Press Reply to answer.`,
  });
  const answer = await fetch(`${RESEND}/emails`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${process.env.RESEND_API_KEY}`, 'Content-Type': 'application/json', 'User-Agent': 'contact-form',
      // The same message sent twice, by a double press or a retry, arrives once.
      'Idempotency-Key': crypto.createHash('sha256').update(letter).digest('hex'),
    },
    body: letter,
    signal: AbortSignal.timeout(15000),
  });
  if (!answer.ok) throw new Error(`Resend answered ${answer.status} ${(await answer.json().catch(() => ({}))).name || ''}`);
}

module.exports = async (req, res) => {
  const say = (status, data) => { res.statusCode = status; res.setHeader('Content-Type', 'application/json'); res.setHeader('Cache-Control', 'no-store'); res.end(JSON.stringify(data)); };
  try {
    if (req.method === 'GET') return say(200, { open: ready() });
    if (req.method !== 'POST') return say(405, { error: 'Not allowed.' });

    // Only our own page may send. Browsers always say which site a request comes from.
    const host = req.headers.host || '';
    let from = '';
    try { from = new URL(req.headers.origin).host; } catch {}
    if (!host || from !== host) return say(403, { error: 'Please write from the contact page.' });
    if (!ready()) return say(503, { error: 'The form is not open right now. Nothing was sent.' });

    let body;
    try { body = req.body; if (typeof body === 'string') body = JSON.parse(body); } catch { body = null; }
    // "website" is a box people can't see. Only a spam program fills it in, so it is told "sent" and nothing goes out.
    if (body?.website) return say(200, { sent: true });
    const letter = read(body);
    if (typeof letter === 'string') return say(400, { error: letter });
    const visitor = String(req.headers['x-forwarded-for'] || '').split(',')[0].trim();      // Vercel writes this itself, so it can't be faked
    if (tooMany(visitor)) return say(429, { error: 'Too many messages at once. Nothing was sent. Please try again later.' });
    await send(letter);
    return say(200, { sent: true });
  } catch (error) {
    console.error('contact:', error.message);                 // for Vercel's logs: the reason, never the message or who wrote it
    return say(502, { error: 'Your message did not go out. It is still here, so please try again in a minute.' });
  }
};
