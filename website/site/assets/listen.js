/* The listening page. Without this file every scene still shows, with the browser's own player. */
(() => {
  const scenes = [...document.querySelectorAll('.hear')];
  const links = [...document.querySelectorAll('.tales a')];
  if (!scenes.length) return;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clock = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');

  scenes.forEach(scene => {
    const audio = scene.querySelector('audio'), words = scene.querySelector('.words');
    const lines = [...words.querySelectorAll('[data-at]')];
    // The file is only fetched on the first press, so its length comes from the page until then.
    const length = () => audio.duration || +audio.dataset.length;
    const box = document.createElement('div');
    box.innerHTML = '<button class="dial" type="button" aria-label="Play">' +
      '<svg class="play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4.5v15l12-7.5z"/></svg>' +
      '<svg class="pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg></button>' +
      '<div class="track"><span class="at">0:00</span><input type="range" min="0" step="1" value="0" aria-label="Place in the scene"><span class="full"></span></div>' +
      '<div class="keys"><button type="button" data-hop="-1">Previous paragraph</button><button type="button" data-hop="1">Next paragraph</button><button type="button" class="back">Back 15 seconds</button><button type="button" class="pace">Speed 1×</button></div>';
    box.querySelector('.full').textContent = clock(length());
    audio.controls = false; audio.after(box);
    const dial = box.querySelector('.dial'), bar = box.querySelector('input'), at = box.querySelector('.at'), pace = box.querySelector('.pace');
    bar.max = Math.floor(length());

    const show = () => {
      const now = audio.currentTime;
      dial.style.setProperty('--done', now / length() + 'turn');
      bar.value = now; bar.setAttribute('aria-valuetext', `${clock(now)} of ${clock(length())}`); at.textContent = clock(now);
      const line = lines.findLast(p => +p.dataset.at <= now + .05);
      if (!line || line.classList.contains('now-read')) return;
      lines.forEach(p => p.classList.toggle('now-read', p === line));
      // Scroll the words only, never the whole page.
      if (scene.classList.contains('playing')) words.scrollTo({top: line.offsetTop - words.offsetTop - 60, behavior: calm ? 'auto' : 'smooth'});
    };
    const go = seconds => { audio.currentTime = Math.max(0, Math.min(seconds, length() - .2)); scene.classList.add('started'); show(); };
    // Leaving a scene while it is still loading cancels the play. That is not a fault, so it stays quiet.
    const play = () => audio.play().catch(e => { if (e.name !== 'AbortError') box.querySelector('.at').textContent = 'No sound'; });

    dial.onclick = () => audio.paused ? play() : audio.pause();
    bar.oninput = () => go(+bar.value);
    box.querySelector('.back').onclick = () => go(audio.currentTime - 15);
    // The same jumps as clicking a paragraph, for people who use the keyboard.
    box.querySelectorAll('[data-hop]').forEach(b => {
      b.hidden = !lines.length;
      b.onclick = () => {
        const here = lines.findLastIndex(p => +p.dataset.at <= audio.currentTime + .05);
        const line = lines[Math.max(0, Math.min(here + +b.dataset.hop, lines.length - 1))];
        go(+line.dataset.at); play();
      };
    });
    pace.onclick = () => {
      const steps = [1, 1.25, 1.5, .85];
      audio.playbackRate = steps[(steps.indexOf(audio.playbackRate) + 1) % steps.length];
      pace.textContent = `Speed ${audio.playbackRate}×`;
    };
    lines.forEach(p => p.onclick = () => { if (!String(getSelection())) { go(+p.dataset.at); play(); } });
    audio.ontimeupdate = show;
    audio.onplay = () => {
      if (audio.paused || !scene.classList.contains('on')) return; // already stopped again
      scenes.forEach(s => s !== scene && s.querySelector('audio').pause());
      scene.classList.add('playing', 'started'); dial.setAttribute('aria-label', 'Pause'); show();
    };
    audio.onpause = () => { scene.classList.remove('playing'); dial.setAttribute('aria-label', 'Play'); };
    audio.onended = () => { audio.currentTime = 0; scene.classList.remove('started'); lines.forEach(p => p.classList.remove('now-read')); words.scrollTop = 0; };
  });

  const open = focus => {
    const scene = scenes.find(s => '#' + s.id === location.hash) || scenes[0];
    scenes.forEach(s => { s.classList.toggle('on', s === scene); if (s !== scene) s.querySelector('audio').pause(); });
    links.forEach(a => a.hash === '#' + scene.id ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
    if (focus) { scene.focus({preventScroll: true}); scene.scrollIntoView({behavior: calm ? 'auto' : 'smooth', block: 'start'}); }
  };
  addEventListener('hashchange', () => open(true));
  open(false);
  document.querySelector('.hall').classList.add('ready');
})();
