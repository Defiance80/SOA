/* Tests for the till. A pretend Stripe stands in for the real one, so nothing here touches the internet.
   Run from the top of the repository:  node --test api-tests/checkout.test.js */
const test = require('node:test'), assert = require('node:assert'), http = require('node:http');
const shop = require('../website/content/shop.json');
Object.assign(shop, { open: true, shipping_cents: 500, contact_email: 'shop@example.com', sales_tax: false });
shop.items = [                                                           // made-up items and numbers
  { id: 'book-1', name: 'One', format: 'hardcover', price_cents: 1234, mailed: true, ready_by: '2027-02-14', most: 10, picture: 'a.webp' },
  { id: 'audio', name: 'One', format: 'audiobook', price_cents: 700, mailed: false, ready_by: '2027-05-01', most: 1, picture: 'a.webp', tax_code: 'txcd_10301000' },
  { id: 'no-price', name: 'x', format: 'x', price_cents: null, mailed: true, ready_by: '2027-02-14', most: 10 },
  { id: 'no-date', name: 'x', format: 'x', price_cents: 500, mailed: false, ready_by: null, most: 10 },
  { id: 'undecided', name: 'x', format: 'x', price_cents: 500, mailed: null, ready_by: '2027-02-14', most: 10 },
];

let asked, reply;
const fakeStripe = http.createServer((q, r) => {
  let body = ''; q.on('data', d => body += d).on('end', () => {
    asked = { method: q.method, url: q.url, key: q.headers.authorization, form: Object.fromEntries(new URLSearchParams(body)) };
    r.statusCode = reply.code || 200; r.end(JSON.stringify(reply.data));
  });
});
let till, base;
test.before(async () => {
  await new Promise(ok => fakeStripe.listen(0, ok));
  process.env.STRIPE_API = `http://localhost:${fakeStripe.address().port}`;
  const handler = require('../api/checkout.js');
  till = http.createServer(async (q, r) => { let b = ''; for await (const d of q) b += d; q.body = b || undefined; handler(q, r); });
  await new Promise(ok => till.listen(0, ok));
  base = `http://localhost:${till.address().port}`;
});
test.after(() => { fakeStripe.close(); till.close(); });
test.beforeEach(() => {
  asked = null; reply = { data: { url: 'https://checkout.stripe.com/' + Math.random() } }; shop.open = true; shop.sales_tax = false;
  process.env.STRIPE_SECRET_KEY = 'sk_test_x'; process.env.VERCEL_ENV = 'preview';
});
const state = async () => (await (await fetch(base + '/api/checkout')).json()).shop;
const buy = (items, origin = base) => fetch(base + '/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json', ...(origin && { Origin: origin }) }, body: typeof items === 'string' ? items : JSON.stringify({ items }) });

test('real money only on the public site, with a live key, once open', async () => {
  for (const [env, key, open, want] of [
    ['preview', 'sk_test_x', false, 'test'], ['production', 'sk_test_x', true, 'closed'],
    ['preview', 'sk_live_x', true, 'closed'], ['production', 'rk_live_x', false, 'closed'],
    ['production', 'rk_live_x', true, 'live'], ['production', '', true, 'closed']]) {
    process.env.VERCEL_ENV = env; process.env.STRIPE_SECRET_KEY = key; shop.open = open;
    assert.equal(await state(), want, `${env} ${key} ${open}`);
  }
});
test('closed while a detail is missing', async () => {
  for (const [name, gap] of [['shipping_cents', null], ['contact_email', null]]) {
    const was = shop[name]; shop[name] = gap; assert.equal(await state(), 'closed'); assert.equal((await buy({ 'book-1': 1 })).status, 503); shop[name] = was;
  }
  assert.equal(asked, null);
});
test('the price comes from shop.json and the order carries the promise', async () => {
  const answer = await buy({ 'book-1': 2 });
  assert.deepEqual(await answer.json(), reply.data);
  const f = asked.form;
  assert.equal(asked.url, '/v1/checkout/sessions'); assert.equal(asked.key, 'Bearer sk_test_x');
  assert.equal(f['line_items[0][price_data][unit_amount]'], '1234'); assert.equal(f['line_items[0][quantity]'], '2');
  assert.equal(f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'], '500');
  assert.equal(f['shipping_address_collection[allowed_countries][0]'], 'US');
  assert.match(f['custom_text[submit][message]'], /Ships by February 14, 2027: One \(hardcover\)\..*shop@example\.com/);
  assert.equal(f['payment_intent_data[metadata][promised]'], 'Ships by February 14, 2027: One (hardcover).');
  assert.equal(f.success_url, base + '/cart/thanks?order={CHECKOUT_SESSION_ID}');
  assert.equal(f['automatic_tax[enabled]'], undefined);
});
test('a download alone pays no shipping and gives no shipping address', async () => {
  await buy({ audio: 1 }); const f = asked.form;
  assert.ok(!Object.keys(f).some(k => k.startsWith('shipping')), 'no shipping fields');
  assert.equal(f.billing_address_collection, 'required');
  assert.equal(f['line_items[0][price_data][product_data][tax_code]'], 'txcd_10301000');
  assert.match(f['custom_text[submit][message]'], /Download link emailed by May 1, 2027: One \(audiobook\)\./);
});
test('a mixed order pays shipping once and keeps both dates', async () => {
  await buy({ 'book-1': 1, audio: 1 }); const f = asked.form;
  assert.equal(f['shipping_options[0][shipping_rate_data][fixed_amount][amount]'], '500'); assert.equal(f['shipping_options[1][shipping_rate_data][type]'], undefined);
  assert.equal(f['metadata[promised]'], 'Ships by February 14, 2027: One (hardcover). Download link emailed by May 1, 2027: One (audiobook).');
});
test('sales tax is asked for only when switched on', async () => {
  shop.sales_tax = true; await buy({ 'book-1': 1 });
  assert.equal(asked.form['automatic_tax[enabled]'], 'true'); assert.equal(asked.form['line_items[0][price_data][tax_behavior]'], 'exclusive');
});
test('odd carts are refused before Stripe hears of them', async () => {
  for (const bad of [{}, { 'book-1': 0 }, { 'book-1': -1 }, { 'book-1': 1.5 }, { 'book-1': '1' }, { 'book-1': 11 }, { audio: 2 }, { 'no-price': 1 }, { 'no-date': 1 }, { undecided: 1 }, { 'book-9': 1 }, { __proto__x: 1 }, [1], null, 'not json'])
    assert.equal((await buy(bad)).status, 400, JSON.stringify(bad));
  assert.equal(asked, null);
});
test('other websites cannot start an order', async () => {
  assert.equal((await buy({ 'book-1': 1 }, 'https://elsewhere.example')).status, 403);
  assert.equal((await buy({ 'book-1': 1 }, null)).status, 403); assert.equal(asked, null);
});
test('a Stripe failure stays private', async () => {
  reply = { code: 401, data: { error: { message: 'Invalid API Key sk_test_x' } } };
  const answer = await buy({ 'book-1': 1 }); assert.equal(answer.status, 502);
  assert.doesNotMatch(await answer.text(), /sk_|Invalid/);
});
test('an order can be checked, and nothing personal comes back', async () => {
  const check = async id => { const a = await fetch(`${base}/api/checkout?order=${encodeURIComponent(id)}`); return [a.status, await a.json()]; };
  for (const [session, want] of [[{ status: 'complete', payment_status: 'paid' }, 'paid'], [{ status: 'complete', payment_status: 'unpaid' }, 'waiting'], [{ status: 'open', payment_status: 'unpaid' }, 'unpaid']]) {
    reply = { data: { ...session, metadata: { promised: 'Soon.' }, customer_details: { email: 'reader@example.com' } } };
    assert.deepEqual(await check('cs_test_abc'), [200, { status: want, promised: 'Soon.' }]);
    assert.deepEqual([asked.method, asked.url, asked.key], ['GET', '/v1/checkout/sessions/cs_test_abc', 'Bearer sk_test_x']);
  }
  asked = null; assert.equal((await check('../customers'))[0], 404); assert.equal(asked, null);
});
