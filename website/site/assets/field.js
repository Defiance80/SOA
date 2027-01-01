/* The force field on the weapons page. Five things can be sent at it, and each one has its own way of arriving.
   Everything here is drawn on one canvas that lies over the painted avenue. It only runs while it is on the screen. */
{
  const field = $('.field'), arena = $('.arena'), c = $('canvas', arena), g = c.getContext('2d'), far = $('.far', arena), report = $('.report', arena), bar = $('.shots', field), keys = $$('button', bar);
  const TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), rand = (a, b) => a + Math.random() * (b - a), mix = (a, b, t) => a + (b - a) * t;
  // color, when it meets the field, when it meets the guard (only if it gets through), and how hard it hits
  const KIND = {
    bullet: { rgb: '255,196,110', wall: .95, shake: 5 },
    steel: { rgb: '214,228,232', wall: .85, shake: 8 },
    laser: { rgb: '255,52,40', wall: .62, body: .64, shake: 3, push: 7 },
    plasma: { rgb: '74,162,255', wall: 1.05, body: 1.3, shake: 17, push: 30 },
    arrow: { rgb: '70,240,170', wall: .8, body: 1.12, shake: 7, push: 15 }
  };
  const REST = '150,214,190', TURN = 4.6;                 // the field at rest, and seconds before the next shot goes by itself
  let w, h, S, X, FLOOR, R, CY, Y, N, WALL, BODY, cells = [];
  let shot = 'bullet', t = 99, clock = 0, last = 0, going = false, seen = false, auto = !calm, odd = false, sharp = 1, slow = 0, done = {};
  let sparks = [], scraps = [], smoke = [], embers = [];

  /* ---- small pictures made once and used again, because drawing a blur on every frame is slow ---- */
  const sheet = (a, b, paint) => { const o = document.createElement('canvas'); o.width = a; o.height = b; paint(o.getContext('2d')); return o; };
  const glows = {}, glowOf = rgb => glows[rgb] ||= sheet(128, 128, q => { const f = q.createRadialGradient(64, 64, 0, 64, 64, 64); f.addColorStop(0, `rgba(${rgb},1)`); f.addColorStop(.18, `rgba(${rgb},.55)`); f.addColorStop(.5, `rgba(${rgb},.14)`); f.addColorStop(1, `rgba(${rgb},0)`); q.fillStyle = f; q.fillRect(0, 0, 128, 128); });
  const glow = (x, y, r, rgb, a = 1, flat = 1) => { if (a <= .004) return; g.globalAlpha = Math.min(1, a); g.drawImage(glowOf(rgb), x - r, y - r * flat, r * 2, r * 2 * flat); };
  const metal = (q, y0, y1, ...stops) => { const f = q.createLinearGradient(0, y0, 0, y1); stops.forEach((s, i) => f.addColorStop(i / (stops.length - 1), s)); return f; };
  const BULLET = sheet(120, 40, q => { q.fillStyle = metal(q, 4, 36, '#fff1c9', '#e2a851', '#8a5520', '#3d2209'); q.beginPath(); q.moveTo(118, 20); q.quadraticCurveTo(92, 4, 58, 4); q.lineTo(4, 4); q.lineTo(4, 36); q.lineTo(58, 36); q.quadraticCurveTo(92, 36, 118, 20); q.fill(); q.fillStyle = '#4a2a0c88'; q.fillRect(50, 4, 4, 32); q.fillRect(14, 4, 3, 32); });
  const SWORD = sheet(560, 110, q => {
    q.fillStyle = metal(q, 42, 68, '#f4fafb', '#9fb0b6', '#59686e', '#c2ced2'); q.beginPath(); q.moveTo(556, 55); q.lineTo(510, 42); q.lineTo(140, 42); q.lineTo(140, 68); q.lineTo(510, 68); q.fill();
    q.fillStyle = '#2e393d99'; q.fillRect(140, 52, 340, 6); q.fillStyle = metal(q, 8, 102, '#e0b765', '#7c5620', '#d9b25e'); q.fillRect(124, 8, 17, 94);
    q.fillStyle = metal(q, 44, 66, '#6d4630', '#2b170c'); q.fillRect(30, 45, 94, 20); q.strokeStyle = '#1a0d06'; q.lineWidth = 3; for (let i = 40; i < 124; i += 12) { q.beginPath(); q.moveTo(i, 45); q.lineTo(i + 7, 65); q.stroke(); }
    q.fillStyle = '#c99c48'; q.beginPath(); q.arc(20, 55, 14, 0, TAU); q.fill();
  });
  const ARROW = sheet(420, 70, q => { q.fillStyle = '#b08a55'; q.fillRect(30, 33, 340, 5); q.fillStyle = metal(q, 20, 50, '#f2fff9', '#8fd9bd', '#3c7c67'); q.beginPath(); q.moveTo(418, 35); q.lineTo(364, 20); q.lineTo(376, 35); q.lineTo(364, 50); q.fill(); q.fillStyle = '#4fd6a0'; for (const s of [-1, 1]) { q.beginPath(); q.moveTo(108, 35); q.lineTo(84, 35 + 24 * s); q.lineTo(10, 35 + 28 * s); q.lineTo(32, 35); q.fill(); } });
  const put = (pic, x, y, len, turn = 0, tip = 1) => { const k = len / pic.width; g.save(); g.translate(x, y); g.rotate(turn); g.drawImage(pic, -len * tip, -pic.height * k / 2, len, pic.height * k); g.restore(); };

  const guard = new Image(); let lit = {}, mirror;
  const ready = () => guard.complete && guard.naturalWidth;
  // the guard again, painted only with the light that falls on them from the left
  const litBy = rgb => lit[rgb] ||= sheet(guard.naturalWidth, guard.naturalHeight, q => { q.drawImage(guard, 0, 0); q.globalCompositeOperation = 'source-atop'; const f = q.createLinearGradient(0, 0, guard.naturalWidth, 0); f.addColorStop(0, `rgba(${rgb},.95)`); f.addColorStop(.45, `rgba(${rgb},.35)`); f.addColorStop(.8, `rgba(${rgb},0)`); q.globalCompositeOperation = 'source-in'; q.fillStyle = f; q.fillRect(0, 0, 9999, 9999); q.globalCompositeOperation = 'multiply'; q.drawImage(guard, 0, 0); q.globalCompositeOperation = 'destination-in'; q.drawImage(guard, 0, 0); });

  /* ---- sizes ---- */
  const fit = () => {
    w = arena.clientWidth; h = arena.clientHeight; const d = Math.min(devicePixelRatio || 1, w < 900 ? 2 : 1.5) * sharp, narrow = w <= 900;
    c.width = w * d; c.height = h * d; g.setTransform(d, 0, 0, d, 0, 0);
    FLOOR = narrow ? report.offsetTop - 6 : h - 62;
    S = narrow ? Math.min(w * .84, 400) : Math.min(h * .68, 590); X = w * (narrow ? .63 : .7); R = S * .58; CY = FLOOR - S * .48;
    const words = $('.title', arena), gap = (words.offsetTop + words.offsetHeight + report.offsetTop) / 2;       // shots fly between the two blocks of words
    Y = narrow ? FLOOR - S * .6 : clamp(gap, FLOOR - S * .74, FLOOR - S * .5);
    const ny = (Y - CY) / R, nx = -.84; N = [nx, ny, Math.sqrt(1 - nx * nx - ny * ny)]; WALL = X + nx * R; BODY = X - S * .05;
    // six-sided cells laid over a dome: near the rim they turn away and bunch up, as they would on a real one
    cells = []; const step = narrow ? .15 : .112, size = step / Math.sqrt(3), on = (a, b) => { const r = Math.hypot(a, b), k = r ? Math.sin(Math.min(r, 1.57)) / r : 1; return [a * k, b * k, Math.cos(Math.min(r, 1.57))]; };
    for (let j = -16; j <= 16; j++) for (let i = -16; i <= 16; i++) {
      const a = (i + (j & 1) / 2) * step, b = j * step * .866, r = Math.hypot(a, b); if (r > 1.53) continue;
      const m = on(a, b); if (CY + m[1] * R > FLOOR + 4) continue;
      const pts = []; for (let n = 0; n < 6; n++) { const q = Math.PI / 6 + n * Math.PI / 3, p = on(a + Math.cos(q) * size * .93, b + Math.sin(q) * size * .93); pts.push(X + p[0] * R, Math.min(FLOOR + 5, CY + p[1] * R)); }
      cells.push({ pts, rim: (r / 1.53) ** 4, off: Math.acos(clamp(m[0] * N[0] + m[1] * N[1] + m[2] * N[2], -1, 1)), y: m[1], odd: Math.random() });
    }
    embers = Array.from({ length: narrow ? 16 : 34 }, () => ({ x: rand(0, w), y: rand(h * .25, h), s: rand(1.5, 4), v: rand(8, 26), p: rand(0, TAU) }));
  };

  /* ---- things that fly off ---- */
  const burst = (x, y, n, rgb, { min = 80, max = 560, from = -Math.PI, to = Math.PI, life = .9, fall = 900 } = {}) => { if (w < 900) n = n * .6 | 0; for (let i = 0; i < n; i++) { const a = rand(from, to), v = rand(min, max) * S / 560; sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: rand(.35, 1) * life, age: 0, rgb, fall }); } };
  const puff = (x, y, n, size, tone) => { for (let i = 0; i < n; i++) smoke.push({ x: x + rand(-10, 10), y: y + rand(-10, 10), vx: rand(-40, 12), vy: rand(-46, -10), r: rand(.5, 1) * size, age: 0, life: rand(1.2, 2.4), tone }); };
  const ease = v => 1 - (1 - v) ** 3;

  /* ---- what happens once, and when ---- */
  const events = {
    bullet: [[.16, () => { burst(w * .01, Y, 26, '255,190,90', { from: -.5, to: .5, max: 900, life: .4, fall: 200 }); puff(w * .02, Y, 5, 40, '190,180,160'); }],
      [.95, () => { burst(WALL, Y, 70, '255,206,120', { from: Math.PI * .55, to: Math.PI * 1.45, max: 720 }); for (let i = 0; i < 9; i++) scraps.push({ x: WALL - 4, y: Y, vx: rand(-190, -20), vy: rand(-260, 60), a: rand(0, TAU), va: rand(-16, 16), s: rand(4, 9) }); }]],
    steel: [[.85, () => { burst(WALL, Y, 110, '255,238,200', { from: Math.PI * .5, to: Math.PI * 1.5, max: 900, life: 1.1 }); burst(WALL, Y, 20, '255,160,80', { max: 380 }); }],
      [1.72, () => burst(Math.max(S * .3, WALL - S * .34), FLOOR - 4, 24, '255,220,170', { from: -Math.PI, to: 0, max: 320, life: .5 })]],
    laser: [[.64, () => { burst(BODY, Y, 46, '255,110,70', { from: Math.PI * .6, to: Math.PI * 1.4, max: 480 }); puff(BODY, Y, 5, 34, '150,120,115'); }]],
    plasma: [[1.05, () => burst(WALL, Y, 60, '120,200,255', { max: 520 })],
      [1.3, () => { burst(BODY, Y, 130, '130,205,255', { max: 980, life: 1.3, fall: 500 }); puff(BODY, Y, 12, 80, '110,140,175'); }]],
    arrow: [[.8, () => burst(WALL, Y, 36, '130,255,205', { max: 260, fall: -60, life: 1.3 })],
      [1.12, () => { burst(BODY, Y, 64, '110,255,195', { max: 460, fall: -40, life: 1.6 }); }]]
  };

  const bolt = (x1, y1, x2, y2, rough) => { g.beginPath(); g.moveTo(x1, y1); for (let i = 1; i < 7; i++) g.lineTo(mix(x1, x2, i / 7) + rand(-rough, rough), mix(y1, y2, i / 7) + rand(-rough, rough)); g.lineTo(x2, y2); g.stroke(); };

  /* ---- the shot on its way, drawn with its point at x ---- */
  const flying = {
    bullet() {
      if (t < .16) return;
      const a = clamp((t - .16) / .2), b = clamp((t - .36) / .59), x = a < 1 ? mix(-60, WALL * .62, a) : mix(WALL * .62, WALL, b), slow = a >= 1;       // it slows just before the field, so you can see it
      g.globalCompositeOperation = 'lighter'; glow(0, Y, S * .5, '255,190,100', 1 - clamp((t - .16) / .22));
      const tail = g.createLinearGradient(x - S * .9, 0, x, 0); tail.addColorStop(0, 'rgba(255,196,110,0)'); tail.addColorStop(1, `rgba(255,214,150,${slow ? .5 : .9})`); g.globalAlpha = 1; g.fillStyle = tail; g.fillRect(x - S * .9, Y - 1.5, S * .9, 3); glow(x - 10, Y, S * .12, '255,196,110', .8);
      if (slow) { g.lineWidth = 1.2; for (let i = 0; i < 4; i++) { const p = (b * 2.2 + i / 4) % 1; g.strokeStyle = `rgba(220,240,235,${.34 * (1 - p)})`; g.beginPath(); g.ellipse(x - 12 - p * S * .34, Y, 4 + p * 10, 8 + p * S * .07, 0, 0, TAU); g.stroke(); } }
      g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; put(BULLET, x, Y, S * .11);
    },
    steel() { const f = t / .85, x = mix(-S * .4, WALL, f), turn = (1 - f) * -TAU * 2; g.globalAlpha = .14; for (let i = 5; i; i--) put(SWORD, mix(-S * .4, WALL, f - i * .016) - S * .25, Y - Math.sin(f * 3.14) * S * .12, S * .56, turn - i * .2, .5); g.globalAlpha = 1; put(SWORD, x - S * .25, Y - Math.sin(f * 3.14) * S * .12, S * .56, turn, .5); },
    laser() { const q = clamp(t / .6); g.globalCompositeOperation = 'lighter'; glow(0, Y, S * (.1 + .4 * q), '255,52,40', q); g.strokeStyle = `rgba(255,120,100,${q * .8})`; g.lineWidth = 1.5; for (let i = 0; i < 7; i++) { const p = (t * 2.6 + i / 7) % 1, a = (i * 2.4) % 1.6 - .8; g.globalAlpha = 1; g.beginPath(); g.moveTo(Math.cos(a) * S * .5 * (1 - p), Y + Math.sin(a) * S * .5 * (1 - p)); g.lineTo(Math.cos(a) * S * .42 * (1 - p), Y + Math.sin(a) * S * .42 * (1 - p)); g.stroke(); } },
    plasma() {
      const f = clamp((t - .2) / 1.1), x = mix(-80, BODY, f ** 1.25), r = S * .075; if (!f) return;
      g.globalCompositeOperation = 'lighter';
      for (let i = 9; i; i--) glow(x - i * S * .05, Y + Math.sin(t * 22 - i * .9) * i * 1.7, r * (2.1 - i * .15), '40,110,255', .34);
      glow(x, Y, r * 4.6, '60,140,255', .75); glow(x, FLOOR + 8, r * 7, '60,140,255', .5, .16); glow(x, Y, r * 1.7, '215,240,255', 1); glow(x, Y, r * 1.1, '255,255,255', 1);
      g.globalAlpha = 1; g.strokeStyle = 'rgba(190,228,255,.9)'; g.lineWidth = 1.6; for (let i = 0; i < 4; i++) { const a = rand(0, TAU), l = r * rand(1.6, 3.4); bolt(x, Y, x + Math.cos(a) * l, Y + Math.sin(a) * l, 7); } if (f > .3) bolt(x, Y, x + rand(-50, 20), FLOOR, 13);
      if (!calm && Math.random() < .6) sparks.push({ x, y: Y, vx: rand(-120, 20), vy: rand(-90, 90), life: .6, age: 0, rgb: '120,190,255', fall: 120 });
    },
    arrow() {
      const f = t < .8 ? t / .8 : 1 + (t - .8) / .32, x = f < 1 ? mix(-60, WALL, f) : mix(WALL, BODY, f - 1);
      g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
      for (const s of [0, 1, 2]) { g.beginPath(); for (let i = 0; i < 34; i++) { const d = i * S * .03, y = Y + Math.sin(i * .36 - t * 17 + s * TAU / 3) * (3 + i * S * .0022); i ? g.lineTo(x - d, y) : g.moveTo(x - d, y); } g.globalAlpha = 1; const f2 = g.createLinearGradient(x - S, 0, x, 0); f2.addColorStop(0, 'rgba(70,240,170,0)'); f2.addColorStop(1, 'rgba(140,255,210,.95)'); g.strokeStyle = f2; g.lineWidth = 2.2; g.stroke(); }
      glow(x - 14, Y, S * .2, '70,240,170', .9); glow(x, FLOOR + 8, S * .42, '70,240,170', .3, .16); g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; put(ARROW, x, Y, S * .4);
      if (!calm && Math.random() < .5) sparks.push({ x: x - 30, y: Y + rand(-6, 6), vx: rand(-60, 0), vy: rand(-30, 30), life: 1, age: 0, rgb: '130,255,205', fall: -30 });
    }
  };

  const paint = () => {
    const k = KIND[shot], through = !!k.body, gone = t - k.wall, hit = through ? t - k.body : -1;
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, w, h); g.save();
    const jolt = Math.max(0, gone > 0 ? k.shake * Math.exp(-5 * (through ? Math.max(0, hit) : gone)) * (through && hit < 0 ? .3 : 1) : 0), jx = calm ? 0 : rand(-jolt, jolt), jy = calm ? 0 : rand(-jolt, jolt);
    g.translate(jx, jy); far.style.translate = jolt > .3 ? `${-jx * .6}px ${-jy * .6}px` : '';

    // light behind the guard, so a dark figure stands out from a dark street
    const flare = gone > 0 ? Math.exp(-2.6 * gone) : 0, after = hit > 0 ? Math.exp(-1.9 * hit) : 0;
    g.globalCompositeOperation = 'lighter'; glow(X, CY, R * 1.75, REST, .2 + .03 * Math.sin(clock * 1.7)); glow(X, CY, R * 2.1, k.rgb, flare * .5); glow(X, FLOOR + 6, R * 1.5, flare > .1 ? k.rgb : REST, .24 + flare * .6, .13);

    // the guard, and the guard in the wet stone
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    if (ready()) {
      const gw = S * guard.naturalWidth / guard.naturalHeight, back = hit > 0 ? k.push * S / 560 * Math.exp(-2.3 * hit) * Math.min(1, hit * 14) : 0, breath = calm ? 0 : Math.sin(clock * 1.3) * .0025;
      g.save(); g.translate(X + back, FLOOR + 8); g.globalAlpha = .26; g.scale(1, -.2); g.drawImage(guard, -gw / 2, -S, gw, S); g.restore();
      g.save(); g.translate(X + back, FLOOR + 6); g.rotate(back * .0026); g.scale(1, 1 + breath); g.globalAlpha = 1; g.drawImage(guard, -gw / 2, -S, gw, S);
      g.globalCompositeOperation = 'lighter'; g.globalAlpha = .5; g.drawImage(litBy(REST), -gw / 2, -S, gw, S);
      const near = gone < 0 && shot !== 'bullet' ? .5 * clamp(t / k.wall) ** 3 : 0, sum = Math.min(1, flare + after + near); if (sum > .01) { g.globalAlpha = sum; g.drawImage(litBy(k.rgb), -gw / 2, -S, gw, S); }
      g.restore();
    }
    if (through && t < k.body && t > k.wall && shot !== 'laser') flying[shot]();          // already inside: it passes behind the front of the field
    if (hit > 0) { g.globalCompositeOperation = 'lighter'; glow(BODY, Y, S * (shot === 'plasma' ? .2 + 1.1 * ease(clamp(hit * 2.4)) : .34), k.rgb, after); glow(BODY, Y, S * .12, '255,255,255', Math.exp(-5 * hit)); glow(BODY, Y, S * .05, k.rgb, .85 * Math.exp(-.5 * hit)); }

    // the field: a slow wave at rest; a ring running out from the place it was struck
    g.globalCompositeOperation = 'lighter'; const rest = [[], [], [], [], [], [], [], []], hot = [[], [], [], [], [], [], [], []];
    const wide = { laser: .1, plasma: .62, arrow: .4 }[shot] || 0, hole = through && gone > 0 ? wide * ease(clamp(gone * 6)) * (1 - ease(clamp((gone - .9) / 1.1))) : 0;
    for (const e of cells) {
      if (e.off < hole) continue;
      const wave = calm ? 0 : Math.max(0, Math.sin(e.y * 3.4 + clock * 1.5 + e.odd * .7)) ** 6, ring = gone > 0 ? Math.exp(-(((e.off - gone * 2.5) / .2) ** 2)) * Math.max(0, 1 - gone / 1.5) + Math.exp(-(((e.off - (gone - .22) * 2.5) / .13) ** 2)) * Math.max(0, 1 - gone / 1.3) * .5 : 0;
      const edge = hole > .02 ? Math.exp(-(((e.off - hole) / .07) ** 2)) : 0, dent = !through && gone > 0 ? Math.exp(-((e.off / .32) ** 2)) * Math.exp(-2.2 * gone) : 0, near = gone < 0 ? Math.exp(-((e.off / .5) ** 2)) * clamp(t / k.wall) ** 6 * .5 : 0;
      const heat = ring + edge + dent + near, flick = gone > 0 && gone < .7 && shot === 'plasma' && Math.random() < .2 ? .3 : 1;
      if (heat > .1) hot[Math.min(7, heat * 8 | 0)].push(e); else rest[Math.min(7, (.09 + .5 * e.rim + .2 * wave) * flick * 8 | 0)].push(e);
    }
    const draw = (list, rgb, a, fill) => { if (!list.length) return; g.beginPath(); for (const { pts: p } of list) { g.moveTo(p[0], p[1]); for (let i = 2; i < 12; i += 2) g.lineTo(p[i], p[i + 1]); g.closePath(); } g.strokeStyle = `rgba(${rgb},${a})`; g.stroke(); if (fill) { g.fillStyle = `rgba(${rgb},${fill})`; g.fill(); } };
    g.globalAlpha = 1; g.lineWidth = 1.1; rest.forEach((l, i) => draw(l, REST, (i + .8) / 8 * .72, 0)); g.lineWidth = 1.9; hot.forEach((l, i) => draw(l, k.rgb, Math.min(1, (i + 2) / 8), (i + 1) / 8 * .42));
    if (gone > 0 && gone < 1) { glow(WALL, Y, S * (.16 + .5 * ease(clamp(gone * 3))), k.rgb, Math.exp(-5 * gone)); glow(WALL, Y, S * .14, '255,255,255', Math.exp(-9 * gone)); if (!through) { g.globalAlpha = 1; g.lineWidth = 2.4 * (1 - gone); g.strokeStyle = `rgba(${k.rgb},${.8 * (1 - gone) ** 2})`; for (const s of [1, .62]) { g.beginPath(); g.ellipse(WALL, Y, S * .2 * s * ease(gone) * 1.5, S * .62 * s * ease(gone), 0, 0, TAU); g.stroke(); } } }

    // the laser is simply there, all at once
    if (shot === 'laser' && t > .6 && t < 2.1) { const a = t < 1.5 ? .82 + .18 * Math.sin(t * 90) : 1 - (t - 1.5) / .6, len = BODY; g.globalAlpha = 1; for (const [wide, o, rgb] of [[26, .1, '255,40,30'], [12, .25, '255,50,40'], [5, .8, '255,90,76'], [1.8, 1, '255,240,235']]) { g.fillStyle = `rgba(${rgb},${o * a})`; g.fillRect(0, Y - wide * a / 2, len, wide * a); } glow(WALL, Y, S * .16, '255,70,50', a); glow(BODY, Y, S * .2, '255,70,50', a); glow(w * .3, FLOOR + 8, w * .42, '255,40,30', .22 * a, .05); if (!calm && Math.random() < .7) burst(BODY, Y, 2, '255,130,90', { from: Math.PI * .7, to: Math.PI * 1.3, max: 420 }); }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1;
    if (t < k.wall) flying[shot]();

    // the sword bounces off, tumbles and lies still
    if (shot === 'steel' && gone >= 0) { const f = gone / .87, lie = Math.max(S * .3, WALL - S * .34); if (f < 1) put(SWORD, mix(WALL - S * .25, lie, f), mix(Y, FLOOR - 6, f * f) - Math.sin(f * 3.14) * S * .16, S * .56, f * -TAU * 1.5 + f * .0, .5); else { const r = Math.max(0, 1 - (gone - .87) / .35); put(SWORD, lie - (1 - r) * S * .03, FLOOR - 3 - Math.abs(Math.sin(r * 6.28)) * 9 * r, S * .56, Math.PI + Math.sin(r * 9) * .12 * r, .5); } }
    for (const p of scraps) { g.save(); g.translate(p.x, p.y); g.rotate(p.a); g.fillStyle = '#e0a452'; g.fillRect(-p.s, -p.s * .35, p.s * 2, p.s * .7); g.fillStyle = '#fff0c4'; g.fillRect(-p.s, -p.s * .35, p.s * 2, 1); g.restore(); }
    for (const p of smoke) { const a = p.age / p.life; glow(p.x, p.y, p.r * (.5 + a * 1.6), p.tone, .3 * (1 - a) * Math.min(1, a * 8)); }
    g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; g.lineWidth = 1.8;
    for (const p of sparks) { const a = 1 - p.age / p.life; g.globalAlpha = a; g.strokeStyle = `rgb(${p.rgb})`; g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(p.x - p.vx * .022, p.y - p.vy * .022); g.stroke(); }
    for (const p of embers) glow(p.x, p.y, p.s * 2.2, '240,190,110', .35 + .3 * Math.sin(clock * 2 + p.p));
    if (shot === 'plasma' && hit > 0) { g.globalAlpha = .34 * Math.exp(-5 * hit); const sky = g.createLinearGradient(0, 0, 0, h); [[0, 0], [.3, 1], [.8, 1], [1, 0]].forEach(([at, a]) => sky.addColorStop(at, `rgba(${k.rgb},${a})`)); g.fillStyle = sky; g.fillRect(-40, 0, w + 80, h); }
    g.restore();
  };

  const move = d => {
    clock += d; t += d;
    events[shot].forEach(([when, what], i) => { if (t >= when && !done[i]) { done[i] = true; what(); } });
    for (const p of sparks) { p.age += d; p.vy += p.fall * d; p.vx *= 1 - 1.2 * d; p.x += p.vx * d; p.y += p.vy * d; if (p.y > FLOOR + 6 && p.vy > 0) { p.y = FLOOR + 6; p.vy *= -.35; p.vx *= .6; } }
    for (const p of scraps) { p.vy += 1100 * d; p.x += p.vx * d; p.y += p.vy * d; p.a += p.va * d; if (p.y > FLOOR && p.vy > 0) { p.y = FLOOR; p.vy *= -.38; p.vx *= .55; p.va *= .4; } }
    for (const p of smoke) { p.age += d; p.x += p.vx * d; p.y += p.vy * d; }
    for (const p of embers) { p.y -= p.v * d; p.x += Math.sin(clock + p.p) * 10 * d; if (p.y < h * .2) { p.y = h; p.x = rand(0, w); } }
    sparks = sparks.filter(p => p.age < p.life); smoke = smoke.filter(p => p.age < p.life);
    const k = KIND[shot]; if (t > (k.body || k.wall) + .12) report.classList.add('in');
    if (auto && t > TURN) { const next = keys[keys.findIndex(b => b.dataset.shot === shot) + 1]; if (next) fire(next); else { auto = false; bar.classList.remove('auto'); } }
  };

  const frame = now => {
    const gap = now - last, d = Math.min(.1, gap / 1000); odd = !odd;
    slow = t < 3 && gap > 34 ? slow + 1 : Math.max(0, slow - .25);
    if (slow > 10 && sharp > .5) { sharp *= .7; slow = 0; fit(); }        // an older phone gets a softer picture instead of a slower one
    if (t < 3.4 || odd) { last = now; move(d); paint(); }      // when nothing is flying, every other frame is enough
    going = seen && !document.hidden; if (going) requestAnimationFrame(frame);
  };
  const wake = () => { field.classList.toggle('live', seen); if (!calm && !going && seen && !document.hidden) { going = true; last = performance.now(); requestAnimationFrame(frame); } };

  const fire = b => {
    shot = b.dataset.shot; keys.forEach(k => k.setAttribute('aria-pressed', k === b));
    report.classList.remove('in'); report.classList.toggle('stopped', b.dataset.end === 'stopped'); $('b', report).textContent = $('i', b).textContent; $('p', report).textContent = $('span', b).textContent;
    scraps = []; done = {}; t = 0;
    if (calm) { t = KIND[shot].wall + .5; report.classList.add('in'); paint(); }        // less motion: one still picture of the moment
  };
  bar.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    auto = false; bar.classList.remove('auto'); report.setAttribute('aria-live', 'polite'); void report.offsetWidth; fire(b);
    const box = arena.getBoundingClientRect(); if (w <= 900 && report.getBoundingClientRect().top < 200) scrollBy({ top: box.bottom - innerHeight + bar.offsetHeight, behavior: calm ? 'auto' : 'smooth' });
  });

  report.hidden = false; fit(); if (auto) bar.classList.add('auto');
  guard.onload = () => { lit = {}; paint(); }; guard.src = ROOT + 'img/tech/guard.webp';
  let wait; new ResizeObserver(() => { clearTimeout(wait); wait = setTimeout(() => { if (arena.clientWidth !== w || arena.clientHeight !== h) { fit(); paint(); } }, 120); }).observe(arena);
  let begun = false;
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (e.intersectionRatio > .45 && !begun) { begun = true; fire(keys[0]); } wake(); }, { threshold: [0, .1, .46] }).observe(arena);
  document.addEventListener('visibilitychange', wake);
  if (calm) fire(keys[0]);
}
