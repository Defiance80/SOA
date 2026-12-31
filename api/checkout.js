/* The till. This is the one part of the site that runs on Vercel's computer instead of the visitor's.

   WHY IT EXISTS
   Anything in a web page can be read and changed by the person looking at it. If the page itself
   told Stripe the price, someone could change $50 to $1. So the page only sends "2 of book-1",
   and this file looks up the real price in website/content/shop.json.
   It also holds the secret Stripe key, which must never be in a page or on GitHub. The key lives
   in Vercel's settings under the name STRIPE_SECRET_KEY, and this file reads it from there.

   Card numbers never come here. Visitors type them on Stripe's own page.

   GET  /api/checkout             is the shop open?
   GET  /api/checkout?order=cs_…  was this order paid?
   POST /api/checkout             {"items": {"book-1": 2}} answers with the address of Stripe's payment page
*/
const shop = require('../website/content/shop.json');

const STRIPE = process.env.STRIPE_API || 'https://api.stripe.com';   // only the tests change this
const STRIPE_VERSION = '2026-12-16.endive';                          // fixed, so a Stripe update can't change how this behaves

const forSale = shop.books.filter(b => Number.isInteger(b.price_cents) && b.price_cents > 0);

/* "closed", "test" (pretend cards only) or "live" (real money).
   The public site only ever takes real orders, and only once shop.json says "open": true.
   Vercel's preview copies only ever take pretend ones. */
function state() {
  const key = process.env.STRIPE_SECRET_KEY || '';
  const filledIn = forSale.length && Number.isInteger(shop.shipping_cents) && shop.shipping_cents >= 0 && shop.contact_email;
  if (!filledIn) return 'closed';
  const isPublicSite = process.env.VERCEL_ENV === 'production';
  if (/^(sk|rk)_test_/.test(key)) return isPublicSite ? 'closed' : 'test';
  if (/^(sk|rk)_live_/.test(key)) return isPublicSite && shop.open === true ? 'live' : 'closed';
  return 'closed';
}

/* Stripe wants its questions as a flat form: line_items[0][quantity]=2 */
function flatten(value, name, form) {
  if (value !== null && typeof value === 'object') {
    for (const [k, v] of Object.entries(value)) flatten(v, name ? `${name}[${k}]` : k, form);
  } else form.append(name, value);
  return form;
}

async function stripe(path, fields) {
  const answer = await fetch(STRIPE + path, {
    method: fields ? 'POST' : 'GET',
    headers: { Authorization: `Bearer ${process.env.STRIPE_SECRET_KEY}`, 'Stripe-Version': STRIPE_VERSION },
    body: fields && flatten(fields, '', new URLSearchParams()),
    signal: AbortSignal.timeout(15000),
  });
  const data = await answer.json();
  if (!answer.ok) throw Object.assign(new Error(data.error?.message || 'Stripe refused the request'), { status: answer.status });
  return data;
}

/* Turn {"book-1": 2} into a clean list, or null if anything about it is off. */
function readCart(items) {
  if (!items || typeof items !== 'object' || Array.isArray(items)) return null;
  const lines = [];
  for (const [id, count] of Object.entries(items)) {
    const book = forSale.find(b => b.id === id);
    if (!book || !Number.isInteger(count) || count < 1 || count > shop.most_per_book) return null;
    lines.push({ book, count });
  }
  return lines.length ? lines : null;
}

const longDate = iso => new Date(iso + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric', timeZone: 'UTC' });

function order(lines, site) {
  const promise = `This is a pre-order. Your card is charged today and your books ship by ${longDate(shop.ship_by)}. `
    + `You can cancel for a full refund any time before they ship: ${shop.contact_email}`;
  // Written on the payment too, so the promised date and the books show beside each order in Stripe.
  const note = { ship_by: shop.ship_by, books: lines.map(l => `${l.count} x ${l.book.name}`).join(', ') };
  return {
    mode: 'payment',
    payment_method_types: ['card'],                    // cards, Apple Pay and Google Pay: they succeed or fail on the spot
    line_items: lines.map(({ book, count }) => ({
      quantity: count,
      price_data: {
        currency: 'usd',
        unit_amount: book.price_cents,
        ...(shop.sales_tax && { tax_behavior: 'exclusive' }),
        product_data: { name: book.name, description: `${book.format}. Pre-order, ships by ${longDate(shop.ship_by)}.`, images: [`${site}/assets/img/${book.id}.webp`] },
      },
    })),
    shipping_address_collection: { allowed_countries: shop.countries },
    shipping_options: [{ shipping_rate_data: { type: 'fixed_amount', display_name: 'Standard shipping', fixed_amount: { amount: shop.shipping_cents, currency: 'usd' }, ...(shop.sales_tax && { tax_behavior: 'exclusive' }) } }],
    ...(shop.sales_tax && { automatic_tax: { enabled: true } }),
    custom_text: { submit: { message: promise } },
    metadata: note,
    payment_intent_data: { description: `Pre-order: ${note.books}`, metadata: note },
    success_url: `${site}/thanks.html?order={CHECKOUT_SESSION_ID}`,
    cancel_url: `${site}/cart.html`,
  };
}

module.exports = async (req, res) => {
  const say = (status, data) => { res.statusCode = status; res.setHeader('Content-Type', 'application/json'); res.setHeader('Cache-Control', 'no-store'); res.end(JSON.stringify(data)); };
  const now = state();
  const host = req.headers.host || '';
  try {
    if (req.method === 'GET') {
      const id = new URL(req.url, 'http://x').searchParams.get('order');
      if (id === null) return say(200, { shop: now });
      if (now === 'closed' && !process.env.STRIPE_SECRET_KEY) return say(404, { error: 'No such order.' });
      if (!/^cs_(test|live)_[A-Za-z0-9]+$/.test(id)) return say(404, { error: 'No such order.' });
      const session = await stripe(`/v1/checkout/sessions/${id}`);
      return say(200, { status: session.payment_status === 'paid' ? 'paid' : session.status === 'complete' ? 'waiting' : 'unpaid' });
    }
    if (req.method !== 'POST') return say(405, { error: 'Not allowed.' });

    // Only our own cart page may start an order. Browsers always say which site a request comes from.
    let from = '';
    try { from = new URL(req.headers.origin).host; } catch {}
    if (!host || from !== host) return say(403, { error: 'Please order from the cart page.' });
    if (now === 'closed') return say(503, { error: 'Pre-orders are not open right now.' });

    let body;
    try { body = req.body; if (typeof body === 'string') body = JSON.parse(body); } catch { body = null; }
    const lines = readCart(body?.items);
    if (!lines) return say(400, { error: 'Something in the cart is no longer for sale. Please refresh the page and try again.' });

    const site = `${/^(localhost|127\.0\.0\.1)(:|$)/.test(host) ? 'http' : 'https'}://${host}`;
    const session = await stripe('/v1/checkout/sessions', order(lines, site));
    return say(200, { url: session.url });
  } catch (error) {
    console.error('checkout:', error.message.replace(/\b(sk|rk)_\w+\S*/g, '[key]'));         // shows in Vercel's logs, never to the visitor
    if (error.status === 404) return say(404, { error: 'No such order.' });
    return say(502, { error: 'The payment page did not open. Nothing was charged. Please try again in a minute.' });
  }
};
