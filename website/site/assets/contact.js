/* The contact form. It hands the message to /api/contact, which emails it.
   The form stays hidden until /api/contact says it can deliver, so nobody writes a letter that goes nowhere. */
{
  const room = document.querySelector('.write'), form = room.querySelector('form'), notice = room.querySelector('.notice');
  const button = form.querySelector('[type=submit]'), wrong = form.querySelector('.wrong'), sent = room.querySelector('.sent');
  const label = button.textContent;

  fetch('/api/contact', { signal: AbortSignal.timeout(15000) }).then(a => a.json()).then(({ open }) => {
    form.hidden = !open; notice.hidden = open;
    if (!open) notice.textContent = 'The contact form isn’t open yet. Please come back soon.';
  }).catch(() => { notice.textContent = 'The form did not load. Please refresh the page to try again.'; });

  form.addEventListener('submit', async e => {
    e.preventDefault(); wrong.textContent = ''; button.disabled = true; button.textContent = 'Sending…';
    try {
      const answer = await fetch('/api/contact', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(form))), signal: AbortSignal.timeout(20000),
      });
      const data = await answer.json();
      if (!answer.ok) throw Object.assign(new Error(data.error), { told: true });
      form.reset(); form.hidden = true; sent.hidden = false; sent.focus();
    } catch (error) {
      wrong.textContent = error.told ? error.message : 'Your message did not go out. It is still here, so check your connection and try again.';
    }
    button.disabled = false; button.textContent = label;
  });
}
