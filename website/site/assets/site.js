/* Shadows of Ascension. Each block below looks for its own part of the page
   and does nothing on pages that don't have it. */
document.documentElement.classList.add('js');
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const ROOT = new URL('.', document.currentScript.src).href;      // the assets folder, wherever the site lives
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Menu button on phones ---------- */
{
  const b = $('.burger'), nav = $('#nav');
  const set = open => { nav.classList.toggle('open', open); b.setAttribute('aria-expanded', open); };
  b.addEventListener('click', () => set(!nav.classList.contains('open')));
  nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  // The lists under each heading. They open by themselves; this adds opening by pointing, and closing when you leave.
  const lists = [...nav.querySelectorAll('details')], wide = matchMedia('(min-width:901px)');
  const shut = but => lists.forEach(d => { if (d !== but) d.open = false; });
  b.addEventListener('click', () => { shut(); const here = nav.querySelector('details.here'); if (here && !wide.matches) here.open = true; });
  lists.forEach(d => {
    let later;
    const mouse = e => wide.matches && e.pointerType === 'mouse';
    d.addEventListener('pointerenter', e => { if (mouse(e)) { clearTimeout(later); shut(d); d.open = true; } });
    d.addEventListener('pointerleave', e => { if (mouse(e)) later = setTimeout(() => { if (!d.querySelector(':focus-visible')) d.open = false; }, 180); });
    // Pointing has already opened the list, so a mouse click on the heading must not shut it again.
    d.firstElementChild.addEventListener('click', e => { if (e.pointerType === 'mouse' && wide.matches) { e.preventDefault(); d.open = true; } else shut(d); });
    d.addEventListener('focusout', e => { if (wide.matches && e.relatedTarget && !d.contains(e.relatedTarget)) d.open = false; });
  });
  addEventListener('keydown', e => { const d = lists.find(d => d.open); if (e.key === 'Escape' && d) { d.open = false; if (d.contains(document.activeElement)) d.firstElementChild.focus(); } });
  addEventListener('pointerdown', e => { if (wide.matches && !nav.contains(e.target)) shut(); });
}

/* ---------- Embers and ash drifting up the screen ---------- */
if (!calm && !$('.map')) {
  const c = document.body.appendChild(document.createElement('canvas')), g = c.getContext('2d');
  c.className = 'embers'; c.setAttribute('aria-hidden', 'true');
  const size = () => { c.width = innerWidth; c.height = innerHeight; };
  size(); addEventListener('resize', size);
  const born = low => ({ x: Math.random(), y: low ? 1.03 : Math.random(), r: .6 + Math.random() * 1.5, up: .012 + Math.random() * .035,
    sway: Math.random() * 6.3, hot: Math.random() < .55 });
  const bits = Array.from({ length: innerWidth > 900 ? 46 : 22 }, () => born(false));
  let last = 0;
  const step = now => {
    const t = Math.min(.05, (now - last) / 1000); last = now;
    g.clearRect(0, 0, c.width, c.height);
    bits.forEach((b, i) => {
      b.y -= b.up * t; b.sway += t * .7; if (b.y < -.03) bits[i] = b = born(true);
      g.globalAlpha = (b.hot ? .45 + .4 * Math.sin(b.sway * 3) : .28) * Math.min(1, (1.03 - b.y) * 5);
      g.fillStyle = b.hot ? '#ffb45a' : '#aebdb2';
      g.beginPath(); g.arc((b.x + Math.sin(b.sway) * .012) * c.width, b.y * c.height, b.r, 0, 7); g.fill();
    });
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

/* ---------- Characters: pick one from the row, press an arrow, or slide with a thumb ---------- */
if ($('.stage')) {
  const stage = $('.stage'), people = $$('.person'), links = $$('.roster a');
  const at = () => people.findIndex(p => p.classList.contains('on'));
  const show = (id, focus) => {
    const i = people.findIndex(p => p.id === id);
    if (i < 0) return false;
    people.forEach((p, n) => { p.classList.toggle('on', n === i); $('.portrait', p).style.animation = ''; });
    links.forEach((a, n) => n === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    const li = links[i].parentElement, ul = li.parentElement;
    ul.scrollLeft = li.offsetLeft - ul.clientWidth / 2 + li.clientWidth / 2;
    return true;
  };
  // Each picture shows one view at a time: the whole figure, the face, or the back. Pressing one button lets go of the other.
  const views = [['.nearer:not(.flip)', 'near', 'Look closer', 'Step back'], ['.flip', 'around', 'See the back', 'See the front']];
  $$('.nearer').forEach(b => b.addEventListener('click', () => {
    const box = b.parentElement;
    views.forEach(([button, view, off, on]) => {
      const el = $(button, box);
      if (el) el.textContent = box.classList.toggle(view, el === b && !box.classList.contains(view)) ? on : off;
    });
  }));
  const fromAddress = () => show(location.hash.slice(1));
  if (!fromAddress()) show(people[0].id);
  addEventListener('hashchange', () => { if (fromAddress()) $('.stage').scrollIntoView(); });
  links.forEach(a => a.addEventListener('click', e => {
    e.preventDefault();
    const id = a.getAttribute('href').slice(1);
    show(id);
    ready();
    history.replaceState(null, '', '#' + id);
    if (innerWidth <= 900) stage.scrollIntoView();
  }));

  // Fetch the two people next door ahead of time, so the next one is there the moment you ask.
  const beside = n => people[(at() + n + people.length) % people.length];
  const ready = () => [1, -1].forEach(n => $$('.whole,.place', beside(n)).forEach(p => { new Image().src = p.src; }));
  // One step along the row: 1 is the next person, -1 the one before. After the last comes the first again.
  const step = n => {
    const id = beside(n).id;
    stage.style.setProperty('--from', n * 50 + 'px');       // the new person comes in from the side you are heading for
    show(id);
    history.replaceState(null, '', '#' + id);
    ready();
    if (stage.getBoundingClientRect().top < -innerHeight * .4) stage.scrollIntoView();   // reading far down: go back up to the picture
  };
  $('.turn.on', stage).addEventListener('click', () => step(1));
  $('.turn.back', stage).addEventListener('click', () => step(-1));
  if (document.readyState === 'complete') ready(); else addEventListener('load', ready);

  // Sliding. site.css lets the browser keep up-and-down scrolling and pinching on the stage, and hands sideways movement to us.
  let down = null, slid = false;
  const zoomed = () => !!window.visualViewport && visualViewport.scale > 1.02;
  const mark = () => document.documentElement.classList.toggle('zoomed', zoomed());
  if (window.visualViewport) { visualViewport.addEventListener('resize', mark); mark(); }
  const drop = () => { if (down) { down.el.style.translate = down.el.style.opacity = ''; down = null; } };
  stage.addEventListener('pointerdown', e => {
    if (!e.isPrimary || zoomed()) return drop();             // a second finger, or a zoomed page: leave it to the browser
    slid = false;
    if (e.pointerType !== 'mouse') down = { x: e.clientX, y: e.clientY, t: e.timeStamp, el: $('.portrait', people[at()]) };
  });
  stage.addEventListener('pointermove', e => {
    if (!down) return;
    const x = e.clientX - down.x;
    if (!slid && (Math.abs(x) < 10 || Math.abs(x) < Math.abs(e.clientY - down.y))) return;
    slid = true;
    down.el.style.animation = 'none';                        // stop the entrance, or it would hold the picture still
    down.el.style.translate = x + 'px 0';                    // the picture follows the thumb
    down.el.style.opacity = Math.max(.25, 1 - Math.abs(x) / innerWidth);
  });
  stage.addEventListener('pointerup', e => {
    if (!down) return;
    const x = e.clientX - down.x, quick = Math.abs(x) > 30 && Math.abs(x) / (e.timeStamp - down.t) > .4;
    drop();
    slid = slid && (Math.abs(x) > 70 || quick);              // a thumb that only wobbled still counts as a tap
    if (slid) step(x < 0 ? 1 : -1);
  });
  stage.addEventListener('pointercancel', drop);
  // A slide that starts on a button must not press it as well.
  stage.addEventListener('click', e => { if (slid && e.detail) { e.preventDefault(); e.stopPropagation(); } slid = false; }, true);

  addEventListener('keydown', e => {
    if (e.target.matches('input') || !$('.stage').offsetParent || !/^Arrow(Left|Right)$/.test(e.key)) return;
    const next = (at() + (e.key === 'ArrowRight' ? 1 : people.length - 1)) % people.length;
    links[next].click(); links[next].focus({ preventScroll: true });
  });
}

/* ---------- Map: drag, zoom, light up a country ---------- */
if ($('.map')) {
  const map = $('.map'), sheet = $('.sheet'), W = 1462, H = 2200;
  let x = 0, y = 0, k = 1;                         // position and zoom of the sheet
  const least = () => Math.min(map.clientWidth / W, map.clientHeight / H);
  const draw = () => {
    k = Math.min(2.4, Math.max(least(), k));
    const slack = (size, box) => size < box ? [(box - size) / 2, (box - size) / 2] : [box - size, 0];
    const [ax, bx] = slack(W * k, map.clientWidth), [ay, by] = slack(H * k, map.clientHeight);
    x = Math.min(bx, Math.max(ax, x)); y = Math.min(by, Math.max(ay, y));
    sheet.style.transform = `translate(${x}px,${y}px) scale(${k})`;
  };
  const zoom = (f, cx = map.clientWidth / 2, cy = map.clientHeight / 2) => {
    const n = Math.min(2.4, Math.max(least(), k * f));
    x = cx - (cx - x) * n / k; y = cy - (cy - y) * n / k; k = n; draw();
  };
  const glide = on => sheet.classList.toggle('glide', on);
  const home = () => {                              // open on Quandrum, close enough to read
    k = Math.max(map.clientWidth / W, least(), .62);
    x = map.clientWidth / 2 - W * k * (innerWidth > 900 ? .5 : .64); y = map.clientHeight / 2 - H * k * .31; draw();
  };

  const touches = new Map(); let moved = 0;
  map.addEventListener('pointerdown', e => {
    if (e.target.closest('.zoom')) return;
    glide(false); touches.set(e.pointerId, e); if (touches.size === 1) moved = 0;
  });
  addEventListener('pointermove', e => {
    const was = touches.get(e.pointerId); if (!was) return;
    const box = map.getBoundingClientRect();
    if (touches.size === 2) {                       // two fingers: pinch
      const other = [...touches.values()].find(t => t.pointerId !== e.pointerId);
      const d = t => Math.hypot(t.clientX - other.clientX, t.clientY - other.clientY);
      zoom(d(e) / Math.max(1, d(was)), (e.clientX + other.clientX) / 2 - box.left, (e.clientY + other.clientY) / 2 - box.top);
      moved = 99;
    } else {
      x += e.clientX - was.clientX; y += e.clientY - was.clientY;
      moved += Math.abs(e.clientX - was.clientX) + Math.abs(e.clientY - was.clientY); draw();
    }
    touches.set(e.pointerId, e);
  });
  for (const n of ['pointerup', 'pointercancel']) addEventListener(n, e => touches.delete(e.pointerId));
  map.addEventListener('wheel', e => {
    e.preventDefault(); glide(false);
    const box = map.getBoundingClientRect();
    zoom(Math.exp(-e.deltaY * .0015), e.clientX - box.left, e.clientY - box.top);
  }, { passive: false });
  map.addEventListener('keydown', e => {
    const step = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] }[e.key];
    if (step) { e.preventDefault(); glide(true); x += step[0]; y += step[1]; draw(); }
    if (e.key === '+' || e.key === '=') { glide(true); zoom(1.3); }
    if (e.key === '-') { glide(true); zoom(1 / 1.3); }
  });
  $$('[data-zoom]').forEach(b => b.addEventListener('click', () => {
    glide(true);
    if (b.dataset.zoom === 'all') { k = least(); draw(); } else zoom(b.dataset.zoom === 'in' ? 1.4 : 1 / 1.4);
  }));

  /* Lighting a country. "dusk" is one shape that covers the whole map except the lit country. */
  const lands = $$('.lands a'), dusk = $('.dusk'), card = $('.card');
  let lit = null, before = null, finger = false, tapped = null;   // tapped: the country a finger lit
  const light = (a, dock) => {
    tapped = null;
    if (!a) { $$('.gazetteer .on').forEach(l => l.classList.remove('on')); map.classList.remove('lighting'); lit?.classList.remove('lit'); card.hidden = true; lit = null; return; }
    if (a !== lit) {
      lit?.classList.remove('lit'); lit = a; a.classList.add('lit'); map.classList.add('lighting');
      dusk.setAttribute('d', `M0 0H${W}V${H}H0Z` + $('path', a).getAttribute('d'));
      $('h2', card).textContent = a.dataset.name; $('.line', card).textContent = a.dataset.power;
      $('.cities', card).textContent = a.dataset.cities; $('.go', card).href = a.getAttribute('href');
      $$('.index details').forEach(l => l.classList.toggle('on', l.dataset.for === a.dataset.land));
    }
    card.hidden = false; card.classList.toggle('dock', !!dock);
    if (dock) card.style.transform = '';
  };
  const follow = e => {                             // keep the card beside the mouse and inside the map
    const box = map.getBoundingClientRect(), mx = e.clientX - box.left, my = e.clientY - box.top;
    const cx = mx + 26 + card.offsetWidth > box.width ? mx - 26 - card.offsetWidth : mx + 26;
    card.style.transform = `translate(${Math.max(8, cx)}px,${Math.max(8, Math.min(my - 30, box.height - card.offsetHeight - 8))}px)`;
  };
  const fly = a => {                                // bring a country to the middle, large enough to read
    const b = $('path', a).getBBox();
    if (!b.width || !map.clientWidth) return;       // the map isn't on screen yet
    glide(true); k = Math.min(1.1, .8 * map.clientWidth / b.width, .8 * map.clientHeight / b.height);
    x = map.clientWidth / 2 - (b.x + b.width / 2) * k; y = map.clientHeight / 2 - (b.y + b.height / 2) * k; draw();
  };
  map.addEventListener('pointerdown', e => { before = tapped; finger = e.pointerType !== 'mouse'; }, true);
  map.addEventListener('dragstart', e => e.preventDefault());
  map.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' || touches.size) return;
    const a = e.target.closest('.lands a');
    light(a); if (a) follow(e);
  });
  map.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse' && !touches.size) light(null); });
  addEventListener('pointerup', e => { if (e.pointerType === 'mouse' && moved > 8 && !map.contains(e.target)) light(null); });
  map.addEventListener('click', e => {
    if (e.target.closest('.zoom')) return;
    const a = e.target.closest('.lands a');
    if (moved > 8 && e.detail) { e.preventDefault(); return; }       // that was a drag (a key press has detail 0)
    if (finger && e.detail && a !== before) { e.preventDefault(); light(a, true); tapped = a; }  // first tap lights, second opens
    else if (!a) light(null);
  });
  lands.forEach(a => {
    a.addEventListener('focus', () => { if (a.matches(':focus-visible')) { fly(a); light(a, true); } });
    a.addEventListener('blur', () => { if (lit === a && !finger) light(null); });
  });
  $$('.index details').forEach(d => {               // the list lights the map too
    const l = $('summary', d), a = lands.find(n => n.dataset.land === d.dataset.for); if (!a) return;
    const on = () => { if (innerWidth > 900) { fly(a); light(a, true); } };
    let wait;                                       // a short pause, so crossing the list doesn't send the map flying
    l.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') wait = setTimeout(on, 140); });
    l.addEventListener('pointerleave', () => clearTimeout(wait));
    l.addEventListener('focus', () => { if (l.matches(':focus-visible')) on(); });
    l.addEventListener('click', () => { clearTimeout(wait); if (!d.open) on(); });
    $('.show', d)?.addEventListener('click', e => {  // on a phone the map is further up, so go there first
      e.preventDefault(); fly(a); light(a, true); map.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
    });
  });
  const linked = () => {
    const a = lands.find(n => n.dataset.land === location.hash.slice(1));
    if (a) { fly(a); light(a, true); const d = $(`.index [data-for="${a.dataset.land}"]`); if (d) d.open = true; }
    return a;
  };
  const start = () => { home(); linked(); };
  start(); addEventListener('hashchange', linked);
  addEventListener('pageshow', e => { if (e.persisted && !linked()) light(null); });   // coming back with the Back button
  let wide = map.clientWidth;
  new ResizeObserver(() => { if (!wide && map.clientWidth) start(); else draw(); wide = map.clientWidth; }).observe(map);
}

/* ---------- Glossary search ---------- */
if ($('#find')) {
  const box = $('#find'), entries = $$('.entry'), kinds = $$('.kinds button'), words = entries.map(e => e.textContent.toLowerCase());
  let kind = '';
  const sift = () => {
    const q = box.value.trim().toLowerCase(); let n = 0;
    entries.forEach((e, i) => { const hit = words[i].includes(q) && (!kind || e.dataset.kind === kind); e.hidden = !hit; n += hit; });
    $$('.part').forEach(p => p.hidden = !$('.entry:not([hidden])', p));
    $$('.letters a').forEach(a => a.classList.toggle('empty', $(a.hash).hidden));
    $('#found').textContent = !q && !kind ? '' : n === 1 ? '1 entry' : n ? `${n} entries` : 'Nothing by that name. The Chancery may have been here first.';
  };
  box.addEventListener('input', sift);
  kinds.forEach(b => b.addEventListener('click', () => {       // press a kind to see only that, press it again to see all
    kind = kind === b.dataset.kind ? '' : b.dataset.kind;
    kinds.forEach(o => o.setAttribute('aria-pressed', o.dataset.kind === kind)); sift();
  }));
}

/* ---------- Home: the sealed door ---------- */
if (document.documentElement.classList.contains('shut')) {
  const page = document.documentElement, gate = $('.gate');
  const others = [...$$('body > *'), ...$$('main > *')].filter(n => !n.contains(gate) && n.tagName !== 'SCRIPT');
  const hush = on => others.forEach(n => { n.inert = on; });      // while the door is shut, the keyboard stays on it
  let going = false;
  const open = () => {
    if (going) return; going = true;
    try { sessionStorage.opened = 1; } catch {}
    page.classList.add('opening'); hush(false);
    setTimeout(() => page.classList.remove('shut'), 2350);
    setTimeout(() => page.classList.remove('opening'), 4200);
  };
  hush(true);
  gate.addEventListener('click', open);
  for (const n of ['wheel', 'touchmove']) gate.addEventListener(n, open, { passive: true });
  addEventListener('keydown', e => { if (['Escape', 'ArrowDown', 'PageDown', 'End'].includes(e.key)) open(); });
  setTimeout(open, 2000);                             // it opens by itself after 2 seconds: Google advises against covering a page for long
}

/* ---------- Home: the opening film ---------- */
if ($('.hero')) {
  const film = $('.hero video'), b = $('.hero .still');
  const label = () => { b.textContent = film.paused ? 'Play the film' : 'Pause the film'; };
  const play = () => film.play().catch(() => {});      // some phones refuse until the visitor taps
  const pair = $('.brothers');
  if (!calm && matchMedia('(hover:hover) and (min-width:901px)').matches) $('.hero').addEventListener('pointermove', e => {
    pair.style.setProperty('--mx', (e.clientX / innerWidth - .5) * -26 + 'px');      // the brothers shift a little
    pair.style.setProperty('--my', (e.clientY / innerHeight - .5) * -12 + 'px');     // with the mouse, like layers of a stage
  });
  // The picture shows at once. The film comes after the page has loaded, in a smaller size on phones.
  const fetchFilm = () => { film.src = innerWidth < 901 ? film.dataset.small : film.dataset.film; if (!halted && !document.body.classList.contains('past-hero')) play(); };
  let halted = calm;                                  // visitors who asked for less motion get the still picture
  if (calm) film.preload = 'none';
  if (document.readyState === 'complete') fetchFilm(); else addEventListener('load', fetchFilm);
  film.addEventListener('play', label); film.addEventListener('pause', label); label();
  b.addEventListener('click', () => { halted = !film.paused; halted ? film.pause() : play(); });
  new IntersectionObserver(([e]) => {
    document.body.classList.toggle('past-hero', e.intersectionRatio < .25 && $('.hero').clientHeight > 0);
    if (!halted) e.isIntersecting ? play() : film.pause();
  }, { threshold: [0, .25] }).observe($('.hero'));
}

/* ---------- Home: choose who to follow ---------- */
if ($('.party')) {
  const tabs = $$('.party [role=tab]'), who = $$('.who');
  const show = (i, focus) => {
    tabs.forEach((t, n) => { t.setAttribute('aria-selected', n === i); t.tabIndex = n === i ? 0 : -1; });
    who.forEach((w, n) => w.classList.toggle('on', n === i));
    if (focus) tabs[i].focus();
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => show(i));
    t.addEventListener('keydown', e => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
      if (step) { e.preventDefault(); show((i + step + tabs.length) % tabs.length, true); }
    });
  });
  show(0);
}

/* ---------- Cookies and the newsletter window ----------
   localStorage is the browser's own notebook for this site. It can be switched
   off, so every read and write is wrapped: the page must work without it. */
const recall = key => { try { return localStorage.getItem(key); } catch { return null; } };
const remember = (key, value) => { try { localStorage.setItem(key, value); } catch {} };
{
  const bar = $('.cookies'), letter = $('.letter');
  let chosen = recall('cookies');
  bar.hidden = !!chosen;
  $$('[data-choice]').forEach(b => b.addEventListener('click', () => { chosen = b.dataset.choice; remember('cookies', chosen); bar.hidden = true; }));
  document.addEventListener('click', e => { if (e.target.closest('[data-cookies]')) { bar.hidden = false; $('button', bar).focus(); } });

  // The newsletter asks once, then stays quiet for 60 days, or for good after a signup.
  const asked = recall('letter'), rest = 60 * 24 * 3600e3;
  const legal = /on-(terms|privacy|disclaimer|copyright|cart|thanks)\b/.test(document.body.className);
  if (letter && !legal && asked !== 'joined' && !(Date.now() - asked < rest)) {
    const began = Date.now();
    const busy = () => !chosen || !bar.hidden || document.documentElement.matches('.shut,.opening') || $('.player iframe, .player video, audio') || document.activeElement.matches('input');
    const look = setInterval(() => {
      const read = (scrollY + innerHeight) / document.documentElement.scrollHeight;
      if (Date.now() - began < 25000 || (read < .5 && Date.now() - began < 60000) || busy()) return;
      clearInterval(look); remember('letter', Date.now()); letter.showModal();
    }, 1000);
  }
  if (letter) {
    $('.shut-it', letter).addEventListener('click', () => letter.close());
    letter.addEventListener('click', e => { if (e.target === letter) letter.close(); }); // a press outside the window
  }
  $$('.signup').forEach(f => f.addEventListener('submit', () => { remember('letter', 'joined'); if (letter && letter.open) letter.close(); }));
}

/* ---------- The theme music ----------
   The song loops for as long as the visitor stays, and the logo on the home page
   glows with its drums. Browsers refuse to make sound until the visitor touches
   the page, so the song waits for the first press, and is not even downloaded before it.
   The four bars in the header turn it off, and that choice is remembered. */
if (window.AudioContext) {
  const b = $('.sound'), logo = $('.hero h1'), LOOP = 62.5;
  const VOLUME = matchMedia('(hover: none) and (pointer: coarse)').matches ? .75 : .32;   // a phone's small speaker loses the deep notes, so it needs more
  let want = recall('music') !== 'off', film = false, ctx, level, ear, song, began = 0, loading, sleep;
  if (navigator.connection && navigator.connection.saveData && recall('music') !== 'on') want = false;
  b.hidden = false;
  const heard = () => !!song && ctx.state === 'running' && want && !film;
  const label = () => { b.setAttribute('aria-pressed', heard()); b.title = heard() ? 'Turn the music off' : 'Turn the music on'; };
  const load = async () => {
    const bytes = await (await fetch(ROOT + 'audio/theme.mp3')).arrayBuffer(), sound = await ctx.decodeAudioData(bytes);
    song = ctx.createBufferSource(); song.buffer = sound;
    song.loop = true; song.loopStart = .1; song.loopEnd = .1 + LOOP;       // the file runs a little past the loop at both ends, so no gap is heard
    let at = 0; try { at = +sessionStorage.songAt || 0; } catch {}          // carry on from the page before
    song.connect(level); song.start(0, .1 + at % LOOP); began = ctx.currentTime - at % LOOP;
  };
  const update = () => {
    clearTimeout(sleep);
    if (want && !film && !document.hidden) {
      if (!ctx) {
        // An iPhone on silent mutes a page's own sound but not a film's. This asks it to treat the song like a film.
        try { if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch {}
        ctx = new AudioContext(); level = ctx.createGain(); ear = ctx.createAnalyser(); level.gain.value = 0;
        ear.fftSize = 1024; ear.smoothingTimeConstant = .5; level.connect(ear); ear.connect(ctx.destination);
        ctx.onstatechange = () => { label(); pulse(); };
      }
      ctx.resume().catch(() => {});
      loading = loading || load().then(() => { label(); pulse(); }, () => { b.hidden = true; });
      level.gain.setTargetAtTime(VOLUME, ctx.currentTime, .5);
    } else if (ctx) {
      level.gain.setTargetAtTime(0, ctx.currentTime, .12);
      sleep = setTimeout(() => ctx.suspend(), 700);
    }
    label();
  };
  b.addEventListener('click', () => {
    if (heard()) want = false; else { want = true; film = false; }
    remember('music', want ? 'on' : 'off'); update();
  });
  const first = e => { if (want && !heard() && !e.target.closest('.sound,.cue,[data-watch],video,audio')) update(); };
  for (const n of ['click', 'touchend', 'keydown']) document.addEventListener(n, first, { passive: true });

  // A film or a reading always wins. The music comes back when it stops.
  const loud = () => $$('video,audio').some(m => !m.paused && !m.muted) || !!$('.player iframe');
  film = loud();                                                          // a film's own page has the player there from the start
  const giveWay = () => { const now = loud(); if (now !== film) { film = now; update(); } };
  for (const n of ['play', 'pause', 'ended', 'volumechange']) document.addEventListener(n, giveWay, true);
  $$('.player').forEach(p => new MutationObserver(giveWay).observe(p, { childList: true }));
  document.addEventListener('visibilitychange', update);
  addEventListener('pagehide', () => { if (song) try { sessionStorage.songAt = (ctx.currentTime - began) % LOOP; } catch {} });

  // The logo listens to the low notes only: that is where the drums are.
  let beating = false, usual = 0, glow = 0;
  const pulse = () => {
    if (!logo || calm || beating || !heard()) return;
    beating = true; const bins = new Uint8Array(ear.frequencyBinCount);
    const step = () => {
      ear.getByteFrequencyData(bins);
      const drum = (bins[1] + bins[2] + bins[3]) / 3;
      usual += (drum - usual) * .03;                                        // how loud the drums have been lately
      const hit = Math.min(1, Math.max(0, (drum - usual - 4) / 22));        // so only a sudden hit counts, not a loud stretch
      glow += (hit - glow) * (hit > glow ? .4 : .06);                      // quick to light, slow to fade, so it never flickers
      if (heard() || glow > .01) requestAnimationFrame(step); else { beating = false; glow = 0; }
      logo.style.setProperty('--beat', glow.toFixed(3));
    };
    step();
  };
  // The song is a big file, so it is only fetched once the visitor has pressed something (see "first" above),
  // or straight away if it was already playing on the page before this one.
  const begin = () => { let going = false; try { going = !!sessionStorage.songAt; } catch {} if (want && going) update(); };
  if (document.readyState === 'complete') begin(); else addEventListener('load', begin);
}

/* ---------- Films ----------
   A film is a picture until someone presses it. Then the picture is swapped for
   the real player, with sound. Vimeo is only contacted at that moment. */
const play = cue => {
  const { player, title } = cue.dataset, far = player.startsWith('https');
  const box = document.createElement(far ? 'iframe' : 'video');
  if (far) {
    box.allow = 'autoplay; fullscreen; picture-in-picture'; box.allowFullscreen = true;
    box.referrerPolicy = 'strict-origin-when-cross-origin'; box.title = title;
    box.src = player + (player.includes('?') ? '&' : '?') + 'autoplay=1' + (recall('cookies') === 'all' ? '' : '&dnt=1') + '&title=0&byline=0&portrait=0&color=d9b25e';
  } else { box.controls = box.autoplay = box.playsInline = true; box.src = player; box.setAttribute('aria-label', title); }
  cue.replaceWith(box); box.focus({ preventScroll: true });
};
document.addEventListener('click', e => {
  if (e.ctrlKey || e.metaKey || e.shiftKey) return; // these mean "open it somewhere else"
  const cue = e.target.closest('.cue'), watch = e.target.closest('[data-watch]');
  if (cue && cue.dataset.player) { e.preventDefault(); play(cue); }
  if (watch) {
    e.preventDefault(); $('#watch .player').scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' });
    const waiting = $('#watch .cue'); if (waiting && waiting.dataset.player) play(waiting);
  }
});

/* ---------- Gallery: the small pictures change the large frame ---------- */
if ($('.reels')) {
  const frame = $('.reels').parentNode.querySelector('.player'), now = $('.now[aria-live]'), all = $$('.reels a[id]');
  const choose = a => {
    const [box, words] = a.nextElementSibling.content.cloneNode(true).children;
    frame.replaceChildren(...box.childNodes); now.replaceChildren(...words.childNodes);
    all.forEach(x => x === a ? x.setAttribute('aria-current', 'true') : x.removeAttribute('aria-current'));
  };
  const toFrame = () => { const r = frame.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight) frame.scrollIntoView({ block: 'center', behavior: calm ? 'auto' : 'smooth' }); };
  const linked = () => { const a = all.find(x => x.hash === location.hash); if (a) { choose(a); toFrame(); } return a; };
  all.forEach(a => a.addEventListener('click', e => { e.preventDefault(); history.replaceState(null, '', a.hash); choose(a); toFrame(); }));
  if (!linked()) all[0].setAttribute('aria-current', 'true');
  addEventListener('hashchange', linked);
}

/* ---------- Home: the Starborn chart ----------
   The chart is one flat picture that stores which way every point of the
   metal faces. This small program (a "shader") runs on the graphics chip and
   works out, for each dot on screen, how the light would strike it. That's why
   the gold answers when the mouse moves. If a browser can't run it, a finished
   still picture is shown in its place. */
if ($('.orbit')) (async () => {
  const screen = $('.orbit'), canvas = $('canvas', screen), disc = $('.disc', screen);
  let lost = false;
  const still = () => { lost = true; canvas.remove(); disc.classList.add('still'); };
  const picture = async name => createImageBitmap(await (await fetch(ROOT + 'img/' + name, { signal: AbortSignal.timeout(15000) })).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  // The chart's pictures are heavy, so they wait until the visitor is nearly there.
  await new Promise(near => { const w = new IntersectionObserver(([e]) => { if (e.isIntersecting) { w.disconnect(); near(); } }, { rootMargin: '900px' }); w.observe(screen); });
  let relief, stone, gl;
  try {
    gl = canvas.getContext('webgl2', { alpha: false, antialias: false }); if (!gl) throw 0;
    [relief, stone] = await Promise.all([picture('relief.webp'), picture('stone.webp')]);
  } catch { return still(); }

  const vertex = `#version 300 es
  layout(location = 0) in vec2 a; void main(){ gl_Position = vec4(a, 0., 1.); }`;
  const fragment = `#version 300 es
  precision highp float;
  uniform sampler2D relief, stone; uniform vec2 size, centre, light; uniform float radius, turn[10], lit; out vec4 o;
  const vec2 HERE = vec2(.8912, -.4536);              // where the fourth world sits on its ring
  vec2 rot(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c*p.x - s*p.y, s*p.x + c*p.y); }
  vec3 ramp(float v){
    vec3 c = mix(vec3(.086,.051,.02), vec3(.29,.18,.055), smoothstep(0.,.18,v));
    c = mix(c, vec3(.59,.41,.14), smoothstep(.18,.38,v)); c = mix(c, vec3(.83,.64,.29), smoothstep(.38,.58,v));
    c = mix(c, vec3(.97,.86,.59), smoothstep(.58,.82,v)); return mix(c, vec3(1.,.97,.84), smoothstep(.82,1.05,v)); }
  void main(){
    vec2 px = vec2(gl_FragCoord.x, size.y - gl_FragCoord.y), p = (px - centre)/radius;
    float r = length(p); int band = 0;
    float edge[8] = float[8](.2355,.2875,.3525,.42,.49,.56,.63,.6975);
    for(int i=0;i<8;i++) if(r > edge[i]) band = i+1;
    float ang = r > .7525 ? 0. : turn[band];
    if(r > .869 && r < .949) ang = turn[9];
    vec3 s = texture(stone, (px - centre)/radius*.4925 + .5).rgb;
    vec3 col = pow(s, vec3(1.35))*.5;
    if(r < 1.02){
      vec4 t = texture(relief, .5 + rot(p, -ang)*.4925);
      vec2 toward = normalize(light - p + 1e-4);
      float shade = 0.;
      for(int i=1;i<4;i++) shade += texture(relief, .5 + rot(p + toward*.0045*float(i), -ang)*.4925).b/3.;
      col *= 1. - .62*shade;
      float f = 1.5/radius, q = length(rot(p, -turn[4]) - .455*HERE);
      float ink = max(1. - smoothstep(.006-f, .006+f, abs(r-.455)), 1. - smoothstep(.025-f, .025+f, q));
      if(lit > .0 && int(lit) == 4 && band == 4) ink *= .55;
      col = mix(col, vec3(.02,.035,.03), ink);
      vec3 n = vec3(rot(t.xy*2.-1.004, ang), 0.); n.z = sqrt(max(0., 1.-dot(n.xy,n.xy)));
      vec3 L = normalize(vec3(light - p, .85));
      float d = dot(n, L), spec = pow(clamp(2.*d*n.z - L.z, 0., 1.), 14.);
      float env = .5 + .5*sin(n.x*3.1 + n.y*4.4 + .8 + light.x*.6);
      vec3 g = ramp(.34*clamp(d,0.,1.) + .22*env + .62*spec + .04 + (int(lit) == band && r < .7525 ? .3 : 0.));
      float worn = smoothstep(.36,.62, texture(stone, p*.21+.3).g)*(1.-pow(n.z,3.))*.6;
      col = mix(col, mix(g, vec3(.17,.5,.38), worn), t.b);
    }
    vec3 dark = vec3(.0196,.0431,.0353);
    o = vec4(mix(col, dark, smoothstep(.988, 1.002, r)), 1.);
  }`;
  const shader = (type, text) => { const s = gl.createShader(type); gl.shaderSource(s, text); gl.compileShader(s); return s; };
  const prog = gl.createProgram();
  gl.attachShader(prog, shader(gl.VERTEX_SHADER, vertex)); gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { console.warn(gl.getProgramInfoLog(prog)); return still(); }
  gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const u = n => gl.getUniformLocation(prog, n);
  [relief, stone].forEach((img, i) => {
    gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    for (const [k, v] of [['MIN_FILTER', 'LINEAR'], ['MAG_FILTER', 'LINEAR'], ['WRAP_S', 'MIRRORED_REPEAT'], ['WRAP_T', 'MIRRORED_REPEAT']])
      gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl[v]);
    gl.uniform1i(u(i ? 'stone' : 'relief'), i);
  });
  const at = Object.fromEntries(['size', 'centre', 'light', 'radius', 'turn', 'lit'].map(n => [n, u(n)]));

  let C = [0, 0], R = 1, lit = 0, seen = true;
  const light = [-.7, -.8], aim = [-.7, -.8], turn = new Float32Array(10), goal = new Float32Array(10);
  const speed = [0, .021, -.017, .014, .011, -.009, .0075, -.006, .005, -.004];   // each ring at its own pace
  const measure = () => {
    const q = Math.min(1.5, devicePixelRatio || 1), s = canvas.getBoundingClientRect(), d = disc.getBoundingClientRect();
    canvas.width = s.width * q; canvas.height = s.height * q;
    R = d.width / 2 * q * .985; C = [(d.left - s.left + d.width / 2) * q, (d.top - s.top + d.height / 2) * q];
    gl.viewport(0, 0, canvas.width, canvas.height);
  };
  canvas.addEventListener('webglcontextlost', still);   // the graphics chip gave up: show the still picture
  const paint = () => {
    if (lost) return;
    gl.uniform2f(at.size, canvas.width, canvas.height); gl.uniform2f(at.centre, ...C); gl.uniform1f(at.radius, R);
    gl.uniform2f(at.light, ...light); gl.uniform1fv(at.turn, turn); gl.uniform1f(at.lit, lit);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  screen.addEventListener('pointermove', e => {
    const d = disc.getBoundingClientRect();
    aim[0] = (e.clientX - d.left - d.width / 2) / d.width * 2; aim[1] = (e.clientY - d.top - d.height / 2) / d.height * 2;
    if (calm) { light[0] = aim[0]; light[1] = aim[1]; paint(); }
  });
  $$('[data-ring]').forEach(a => {
    const n = +a.dataset.ring;
    const on = () => { if (lit !== n) { lit = n; if (!calm) goal[n] += .9; } if (calm) paint(); };
    const off = () => { lit = 0; if (calm) paint(); };
    a.addEventListener('pointerenter', on); a.addEventListener('focus', on);
    a.addEventListener('pointerleave', off); a.addEventListener('blur', off);
  });
  measure(); paint();
  new ResizeObserver(() => { if (screen.offsetParent !== null || screen.clientWidth) { measure(); paint(); } }).observe(screen);
  if (calm) return;
  let last = performance.now(), going = false;
  const frame = now => {
    going = seen && !lost && !document.hidden; if (!going) return;
    const t = Math.min(.05, (now - last) / 1000); last = now;
    for (let i = 0; i < 10; i++) { goal[i] += speed[i] * t; turn[i] += (goal[i] - turn[i]) * Math.min(1, t * 3.5); }
    for (const i of [0, 1]) light[i] += (aim[i] - light[i]) * Math.min(1, t * 4);
    paint(); requestAnimationFrame(frame);
  };
  const wake = () => { if (!going && seen && !lost && !document.hidden) { going = true; last = performance.now(); requestAnimationFrame(frame); } };
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; wake(); }).observe(screen);
  document.addEventListener('visibilitychange', wake); wake();
})();

/* ---------- The force field on the weapons page: send something at it ---------- */
if ($('.range')) {
  const box = $('.range'), c = $('canvas', box), g = c.getContext('2d'), W = c.width, H = c.height;
  const X = 850, Y = 262, R = 205, START = 60;          // the middle of the field, its size, and where shots begin
  const guard = new Image(); guard.src = ROOT + 'img/tech/guard.webp';
  const kind = {
    bullet: { color: '#ffd08a', time: .55 }, steel: { color: '#cfd8dc', time: .8 },
    laser: { color: '#ff3b30', time: .12 }, plasma: { color: '#4aaeff', time: .6 }, arrow: { color: '#57f0b4', time: .7 }
  };
  // the field is a wall of six-sided cells, kept as a list of middles
  const cells = [];
  for (let y = -11; y <= 11; y++) for (let x = -11; x <= 11; x++) {
    const px = (x + (y & 1) / 2) * 25, py = y * 21.6, d = Math.hypot(px, py);
    if (d < R - 8) cells.push([px, py, d]);
  }
  let shot = 'bullet', since = 99, last = 0, going = false, seen = false;
  const cell = (x, y, r) => { g.beginPath(); for (let i = 0; i < 6; i++) g.lineTo(x + r * Math.cos(Math.PI / 6 + i * Math.PI / 3), y + r * Math.sin(Math.PI / 6 + i * Math.PI / 3)); g.closePath(); };
  const glow = (color, size) => { g.shadowColor = color; g.shadowBlur = size; };
  // each thing that flies, drawn with its point at x
  const draw = {
    bullet(x) { glow('#ffb347', 14); g.fillStyle = '#e8b770'; g.beginPath(); g.moveTo(x, Y); g.quadraticCurveTo(x - 8, Y - 6, x - 24, Y - 6); g.lineTo(x - 24, Y + 6); g.quadraticCurveTo(x - 8, Y + 6, x, Y); g.fill(); g.fillStyle = '#ffd08a33'; g.fillRect(x - 170, Y - 2, 146, 4); },
    steel(x) { glow('#cfd8dc', 6); g.fillStyle = '#aab6bb'; g.beginPath(); g.moveTo(x, Y); g.lineTo(x - 26, Y - 9); g.lineTo(x - 170, Y - 9); g.lineTo(x - 170, Y + 9); g.lineTo(x - 26, Y + 9); g.fill(); g.fillStyle = '#eef3f4'; g.fillRect(x - 170, Y - 2, 150, 3); g.fillStyle = '#b98c3c'; g.fillRect(x - 180, Y - 30, 11, 60); g.fillStyle = '#4a2c1c'; g.fillRect(x - 232, Y - 6, 52, 12); },
    plasma(x) { glow('#2f8dff', 44); g.fillStyle = '#bfe4ff'; g.beginPath(); g.ellipse(x - 22, Y, 26, 15, 0, 0, 7); g.fill(); g.fillStyle = '#4aaeff66'; g.beginPath(); g.moveTo(x - 20, Y - 14); g.lineTo(x - 190, Y); g.lineTo(x - 20, Y + 14); g.fill(); },
    arrow(x) { glow('#2be8a0', 26); g.fillStyle = '#d6ffec'; g.beginPath(); g.moveTo(x, Y); g.lineTo(x - 26, Y - 9); g.lineTo(x - 18, Y); g.lineTo(x - 26, Y + 9); g.fill(); g.fillStyle = '#c9a26a'; g.fillRect(x - 150, Y - 2, 132, 4); g.fillStyle = '#57f0b4'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(x - 118, Y); g.lineTo(x - 158, Y + 13 * s); g.lineTo(x - 146, Y); g.fill(); } }
  };
  const paint = () => {
    const k = kind[shot], stops = $(`[data-shot=${shot}]`, box).dataset.end === 'stopped';
    const wall = X - R, body = X - 42, f = Math.min(1, since / k.time), hitAt = shot === 'laser' ? 0 : k.time * (wall - START) / ((stops ? wall : body) - START), after = since - hitAt;
    g.shadowBlur = 0; g.globalAlpha = 1; g.fillStyle = '#030807'; g.fillRect(0, 0, W, H);
    const floor = g.createLinearGradient(0, H - 70, 0, H); floor.addColorStop(0, '#0d2a2000'); floor.addColorStop(1, '#0d2a20'); g.fillStyle = floor; g.fillRect(0, H - 70, W, 70);
    if (guard.complete && guard.naturalWidth) { const h = 410, w = h * guard.naturalWidth / guard.naturalHeight; g.globalAlpha = 1; g.drawImage(guard, X - w / 2, H - h - 14, w, h); }
    const struck = !stops && since > k.time;
    if (struck) { const e = Math.max(0, 1 - (since - k.time) / 1.4); g.globalAlpha = .25 + .75 * e; const size = 40 + 110 * e, burst = g.createRadialGradient(body + 14, Y, 0, body + 14, Y, size); burst.addColorStop(0, '#ffffff'); burst.addColorStop(.12, k.color); burst.addColorStop(1, k.color + '00'); g.fillStyle = burst; g.fillRect(body + 14 - size, Y - size, size * 2, size * 2); g.globalAlpha = 1; g.shadowBlur = 0; }
    // the field: faint at rest, bright in a ring that spreads from the place it was hit
    for (const [px, py, d] of cells) {
      const far = Math.hypot(px + R, py), ring = after > 0 ? Math.exp(-(((far - after * 420) / 46) ** 2)) * Math.max(0, 1 - after / 1.3) : 0;
      const hole = !stops && after > 0 && far < 46;
      const a = Math.min(1, .05 + .3 * (d / R) ** 5 + ring * (stops ? .95 : .4));
      if (hole) continue;
      cell(X + px, Y + py, 12.6); g.strokeStyle = `rgba(${stops ? '255,217,138' : '87,240,180'},${a})`; g.lineWidth = 1.4; g.stroke();
      if (ring > .12 && stops) { g.fillStyle = `rgba(255,217,138,${ring * .3})`; g.fill(); }
    }
    if (shot === 'laser') {
      const e = since < 1.1 ? 1 : Math.max(0, 1 - (since - 1.1) / .5);
      if (e) { g.globalAlpha = e; glow('#ff2a1c', 24); g.fillStyle = '#ff8d84'; g.fillRect(START, Y - 1.5, (body - START) * Math.min(1, since / .12), 3); }
    } else if (stops && after > 0) {
      // what is left of it: scraps of metal falling at the foot of the field
      glow(k.color, 8); g.fillStyle = k.color;
      for (let i = 0; i < 9; i++) { const t = Math.min(after, 1.2), a = i * 2.4, px = wall - 6 - (30 + 60 * Math.abs(Math.sin(a * 3))) * t, py = Math.min(H - 26, Y + Math.sin(a) * 70 * t + 260 * t * t); g.save(); g.translate(px, py); g.rotate(a + t * 5); const s = shot === 'steel' ? 15 : 5; g.fillRect(-s, -2, s * 2, 4); g.restore(); }
    } else if (f < 1 || !stops && since < k.time + .05) {
      draw[shot](START + ((stops ? wall : body) - START) * f);
    }
    g.globalAlpha = 1; g.shadowBlur = 0;
    if (since > k.time + .1) { g.font = '800 92px Street, sans-serif'; g.textBaseline = 'top'; g.fillStyle = stops ? '#ff9a86' : '#8fd6b4'; g.fillText(stops ? 'STOPPED' : 'THROUGH', 300, 40); }
  };
  const frame = now => { since += Math.min(.05, (now - last) / 1000); last = now; paint(); going = since < 3.2 && seen; if (going) requestAnimationFrame(frame); };
  const fire = id => {
    shot = id; $$('[data-shot]', box).forEach(b => b.setAttribute('aria-pressed', b.dataset.shot === id));
    if (calm) { since = 1.2; paint(); return; }
    since = 0; last = performance.now(); if (!going) { going = true; requestAnimationFrame(frame); }
  };
  $$('[data-shot]', box).forEach(b => b.addEventListener('click', () => fire(b.dataset.shot)));
  guard.onload = paint;
  new IntersectionObserver(([e]) => { const first = e.isIntersecting && !seen; seen = e.isIntersecting; if (first) fire(shot); }, { threshold: .35 }).observe(c);
  fire('bullet');
}

// vehicles: the arrows, the small pictures and the height gauge all follow the row of painted scenes
const scenes = $('.scenes');
if (scenes) {
  const each = [...scenes.children], links = $$('.hangar a'), gauge = $('.gauge i'), turns = $$('.turn'), row = $('.hangar');
  let here = 0;
  const go = n => scenes.scrollTo({ left: each[Math.max(0, Math.min(each.length - 1, n))].offsetLeft, behavior: calm ? 'auto' : 'smooth' });
  const mark = n => {
    here = n; gauge.style.setProperty('--up', each[n].dataset.up);
    links.forEach((a, i) => i === n ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    row.scrollTo({ left: links[n].offsetLeft - row.offsetLeft - (row.clientWidth - links[n].offsetWidth) / 2, behavior: calm ? 'auto' : 'smooth' });
    turns[0].disabled = n === 0; turns[1].disabled = n === each.length - 1;
    for (const i of [n - 1, n + 1]) if (each[i]) $$('img', each[i]).forEach(p => p.loading = 'eager');   // have the neighbors ready
  };
  turns.forEach((b, i) => { b.hidden = false; b.addEventListener('click', () => go(here + (i ? 1 : -1))); });
  links.forEach((a, i) => a.addEventListener('click', e => { e.preventDefault(); go(i); }));
  scenes.addEventListener('keydown', e => { if (e.target === scenes && /^Arrow(Left|Right)$/.test(e.key)) { e.preventDefault(); go(here + (e.key === 'ArrowRight' ? 1 : -1)); } });
  const watch = new IntersectionObserver(seen => seen.forEach(s => { if (s.isIntersecting) mark(each.indexOf(s.target)); }), { root: scenes, threshold: .6 });
  each.forEach(s => watch.observe(s));
}

/* ---------- Family trees ----------
   Pressing a house opens a window with its history and tree. The address gets #altheron-tree,
   so the open window can be shared, and the Back button closes it. */
if ($('.lineage')) {
  const shown = () => $('.lineage[open]');
  const fromAddress = () => {
    const wanted = $$('.lineage').find(d => d.id === location.hash.slice(1)), open = shown();
    if (open && open !== wanted) { open.left = true; open.close(); }     // the address has already moved on
    if (!wanted || wanted.open) return;
    wanted.showModal(); wanted.scrollTop = 0;
    const branches = $('.branches', wanted), over = branches.scrollWidth - branches.clientWidth;
    branches.scrollLeft = over / 2; $('.slide', wanted).hidden = over < 2;
  };
  $$('[data-tree]').forEach(a => a.addEventListener('click', e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;     // the visitor asked for a new tab
    e.preventDefault(); history.pushState({ tree: true }, '', a.hash); fromAddress();
  }));
  $$('.lineage').forEach(d => {
    $('.shut-tree', d).addEventListener('click', () => d.close());
    d.addEventListener('click', e => { if (e.target === d) d.close(); });     // a press outside the window
    d.addEventListener('close', () => {
      if (d.left) { d.left = false; return; }
      if (location.hash !== '#' + d.id) return;
      if (history.state && history.state.tree) history.back(); else history.replaceState(null, '', location.pathname + location.search);
    });
  });
  addEventListener('popstate', fromAddress); addEventListener('hashchange', fromAddress); fromAddress();
}
