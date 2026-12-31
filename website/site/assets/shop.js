/* The cart. It remembers what a visitor picked in their own browser (localStorage),
   and hands the list to /api/checkout when they go to pay.
   Prices shown here are only for display. api/checkout.js looks up the real ones. */
{
  const one = (s, el = document) => el.querySelector(s), all = (s, el = document) => [...el.querySelectorAll(s)];
  const SHELF = 'soa-cart';
  const read = () => {
    try {
      const kept = JSON.parse(localStorage.getItem(SHELF)) || {};
      return Object.fromEntries(Object.entries(kept).filter(([, n]) => Number.isInteger(n) && n > 0));
    } catch { return {}; }
  };
  let cart = read();
  const keep = () => { try { localStorage.setItem(SHELF, JSON.stringify(cart)); } catch {} count(); };
  const money = cents => (cents / 100).toLocaleString('en-US', { style: 'currency', currency: 'USD' });

  const purse = one('.purse');
  const count = () => {
    const n = Object.values(cart).reduce((a, b) => a + b, 0);
    purse.hidden = !n; purse.textContent = `Cart (${n})`;
  };
  count();
  addEventListener('storage', () => { cart = read(); count(); });     // changed in another tab

  const ask = async (address, options) => {
    const answer = await fetch(address, { signal: AbortSignal.timeout(20000), ...options });
    const data = await answer.json();
    if (!answer.ok) throw Object.assign(new Error(data.error), { told: true });
    return data;
  };
  const shop = () => ask('/api/checkout').then(d => d.shop, () => 'closed');

  /* ---------- Books and map pages: everything marked data-shop stays hidden until the shop is open ---------- */
  const offers = all('.offer'), veiled = all('[data-shop]');
  if (veiled.length) shop().then(state => {
    if (state === 'closed') return;
    veiled.forEach(part => part.hidden = false);
    if (location.hash === '#map') one('#map')?.scrollIntoView();     // it was hidden when the browser looked for it
    offers.forEach(offer => {
      const button = one('button', offer), id = offer.dataset.item, most = +offer.dataset.most, said = one('[role=status]', offer);
      button.addEventListener('click', () => {
        cart = read();                                 // another tab may have changed it
        const had = cart[id] || 0;
        cart[id] = Math.min(most, had + 1); keep();
        said.innerHTML = '<a href="/cart">See your cart</a>';
        said.prepend(had >= most ? (most === 1 ? 'Already in your cart. ' : `The most per order is ${most}. `) : cart[id] === 1 ? 'Added. ' : `You have ${cart[id]}. `);
      });
    });
  });

  /* ---------- Cart page ---------- */
  const basket = one('.basket');
  if (basket) {
    const notice = one('.notice'), rows = all('li', basket), pay = one('[type=submit]', basket), wrong = one('.wrong', basket);
    const shipping = +basket.querySelector('[data-sum=shipping]').dataset.cents || 0;
    let state;
    const draw = () => {
      let sum = 0, mailed = false;
      rows.forEach(row => {
        const n = cart[row.dataset.item] || 0, price = +row.dataset.cents;
        row.hidden = !n; sum += n * price; mailed ||= n > 0 && 'mailed' in row.dataset;
        one('.line-cost', row).textContent = money(n * price);
        if (!one('output', row)) return;
        one('output', row).textContent = n; one('[data-step="1"]', row).disabled = n >= +row.dataset.most; one('[data-step="-1"]', row).disabled = n <= 1;
      });
      one('[data-sum=items]').textContent = money(sum);
      const post = mailed ? shipping : 0;
      one('.post').hidden = !mailed;                   // nothing to mail, nothing to charge
      one('[data-sum=shipping]').textContent = shipping ? money(shipping) : 'Free';
      one('[data-sum=total]').textContent = money(sum + post);
      basket.hidden = state === 'closed' || !sum; notice.hidden = !basket.hidden;
      one('.till .answers').hidden = state === 'closed';
      notice.innerHTML = state === 'closed' ? 'Pre-orders aren’t open right now.' : 'Your cart is empty. <a href="/books">See the books</a>';
    };
    rows.forEach(row => row.addEventListener('click', e => {
      const b = e.target.closest('button'), id = row.dataset.item; if (!b) return;
      cart = read(); if (!cart[id]) return draw();
      cart[id] = b.dataset.step ? cart[id] + +b.dataset.step : 0;
      if (!cart[id]) delete cart[id];
      wrong.textContent = ''; keep(); draw();
      if (row.hidden) { notice.tabIndex = -1; (basket.hidden ? notice : pay).focus(); }
    }));
    basket.addEventListener('submit', async e => {
      e.preventDefault(); wrong.textContent = ''; pay.disabled = true; pay.textContent = 'Opening payment…';
      try {
        const { url } = await ask('/api/checkout', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ items: cart }) });
        location.href = url;
      } catch (error) {
        wrong.textContent = error.told ? error.message : 'The payment page did not open. Nothing was charged. Check your connection and try again.';
        ready();
      }
    });
    const ready = () => { pay.disabled = false; pay.textContent = 'Go to payment'; };
    addEventListener('pageshow', e => { if (e.persisted) { cart = read(); count(); ready(); draw(); } });   // back from Stripe
    addEventListener('storage', () => { if (state) draw(); });
    shop().then(s => {
      state = s; one('.trial').hidden = s !== 'test';
      const sold = rows.map(r => r.dataset.item);
      if (s !== 'closed') { for (const id in cart) if (!sold.includes(id)) delete cart[id]; keep(); }
      draw();
    });
  }

  /* ---------- After paying ---------- */
  if (one('.thanks')) (async () => {
    const id = new URLSearchParams(location.search).get('order'), head = one('.thanks h1'), text = one('.thanks [role=status]');
    const say = (h, t) => { head.textContent = h; text.textContent = t; };
    if (!id) return say('No order here', 'This page opens after you place a pre-order.');
    try {
      const { status, promised } = await ask('/api/checkout?order=' + encodeURIComponent(id));
      if (status === 'unpaid') return say('This order isn’t paid yet', 'Your card was not charged. Your cart is still there if you want to try again.');
      cart = {}; keep(); one('.trial').hidden = !id.startsWith('cs_test_');
      say(status === 'paid' ? 'Your order is placed' : 'Your order is in', status === 'paid'
        ? `Thank you. ${promised}`
        : 'Your bank is still confirming the payment. You don’t need to do anything else.');
    } catch {
      say('We couldn’t check your order', 'Please don’t order again yet. Refresh this page in a minute, or look for the charge in your bank app.');
    }
  })();
}
