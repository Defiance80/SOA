/* Tests for the contact form. A pretend Resend stands in for the real one, so no email is sent.
   Run from the top of the repository:  node --test api-tests/contact.test.js */
const test = require('node:test'), assert = require('node:assert'), http = require('node:http');

let asked, code, base, resend, site, visitor = 0;
test.before(async () => {
  resend = http.createServer((q, r) => { let b = ''; q.on('data', d => b += d).on('end', () => { asked.push({ url: q.url, headers: q.headers, mail: JSON.parse(b) }); r.statusCode = code; r.end('{"name":"validation_error","message":"secret detail"}'); }); });
  await new Promise(ok => resend.listen(0, ok));
  process.env.RESEND_API = `http://localhost:${resend.address().port}`;
  const handler = require('../api/contact.js');
  site = http.createServer(async (q, r) => { let b = ''; for await (const d of q) b += d; q.body = b || undefined; handler(q, r); });
  await new Promise(ok => site.listen(0, ok));
  base = `http://localhost:${site.address().port}`;
});
test.after(() => { resend.close(); site.close(); });
test.beforeEach(() => { asked = []; code = 200; visitor++; process.env.RESEND_API_KEY = 're_test'; process.env.CONTACT_TO = 'inbox@example.com'; });

const good = { name: 'Ada', email: 'ada@example.com', topic: 'The books', message: 'Hello.\nSecond line.' };
const post = (body, origin = base) => fetch(base + '/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Forwarded-For': `10.0.0.${visitor}`, ...(origin && { Origin: origin }) }, body: typeof body === 'string' ? body : JSON.stringify(body) });

test('closed until the key and the address are both set', async () => {
  const open = async () => (await (await fetch(base + '/api/contact')).json()).open;
  assert.equal(await open(), true);
  for (const name of ['RESEND_API_KEY', 'CONTACT_TO']) {
    const was = process.env[name]; delete process.env[name];
    assert.equal(await open(), false); assert.equal((await post(good)).status, 503); process.env[name] = was;
  }
  assert.equal(asked.length, 0);
});
test('a message reaches the inbox, and Reply goes to the visitor', async () => {
  assert.deepEqual(await (await post(good)).json(), { sent: true });
  const { url, headers, mail } = asked[0];
  assert.equal(url, '/emails'); assert.equal(headers.authorization, 'Bearer re_test');
  assert.deepEqual(mail.to, ['inbox@example.com']); assert.equal(mail.reply_to, 'ada@example.com');
  assert.equal(mail.subject, 'The books: message from Ada'); assert.match(mail.text, /^Hello\.\nSecond line\./);
});
test('the same message twice carries the same stamp, a new one does not', async () => {
  await post(good); await post(good); await post({ ...good, message: 'Other' });
  const [a, b, c] = asked.map(x => x.headers['idempotency-key']);
  assert.equal(a, b); assert.notEqual(a, c);
});
test('a line break in the name cannot add a line to the subject', async () => {
  await post({ ...good, name: 'Ada\r\nBcc: x@example.com' });
  assert.doesNotMatch(asked[0].mail.subject, /[\r\n]/); assert.deepEqual(asked[0].mail.to, ['inbox@example.com']);
});
test('unfinished or odd messages are refused', async () => {
  for (const bad of [{ name: ' ' }, { name: 'x'.repeat(101) }, { email: 'ada' }, { email: 'a@b.co, c@d.co' }, { email: ['a@b.co'] }, { topic: 'Made up' }, { message: '' }, { message: 'x'.repeat(5001) }, { message: {} }])
    assert.equal((await post({ ...good, ...bad })).status, 400, JSON.stringify(bad).slice(0, 60));
  for (const bad of ['not json', '[]', 'null']) assert.equal((await post(bad)).status, 400);
  assert.equal(asked.length, 0);
});
test('spam programs and other websites send nothing', async () => {
  assert.equal((await post({ ...good, website: 'http://spam.example' })).status, 200);
  assert.equal((await post(good, 'https://elsewhere.example')).status, 403);
  assert.equal((await post(good, null)).status, 403);
  assert.equal(asked.length, 0);
});
test('a failure is admitted, and its details stay private', async () => {
  code = 403; const answer = await post(good);
  assert.equal(answer.status, 502);
  assert.deepEqual(await answer.json(), { error: 'Your message did not go out. It is still here, so please try again in a minute.' });
});
test('a flood is slowed, and other visitors still get through', async () => {
  for (let n = 0; n < 5; n++) assert.equal((await post({ ...good, message: `Hi ${n}` })).status, 200);
  assert.equal((await post(good)).status, 429); assert.equal(asked.length, 5);
  visitor++; assert.equal((await post(good)).status, 200);
});
