"""The listening page: scenes from the books that visitors can play.

build.py asks this file for the page's HTML. The scenes live in content/listen.json,
and the recordings in site/assets/audio, one MP3 for each scene, named after its id.
A scene without a recording is left off the page, so nobody presses play on silence.

"starts" in listen.json says at which second each paragraph is spoken. That is how the
page knows which paragraph to light up. Leave it as [] and the page still plays the scene.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
AUDIO = HERE / "site" / "assets" / "audio"


def safe(text):
    return html.escape(text, quote=True)


def scenes():
    found = json.loads((HERE / "content" / "listen.json").read_text(encoding="utf-8"))
    seen = set()
    for s in found:
        if s["id"] in seen:
            raise SystemExit(f'listen.json: two scenes share the id "{s["id"]}". Each scene needs its own.')
        seen.add(s["id"])
        if not re.fullmatch(r"[a-z0-9-]+", s["id"]) or not re.fullmatch(r"[a-z]+/[a-z0-9-]+", s["picture"]):
            raise SystemExit(f'listen.json: check the id and picture of "{s["title"]}". Use small letters, digits and hyphens.')
        if s["starts"] and len(s["starts"]) != len(s["text"]):
            raise SystemExit(f'listen.json: "{s["title"]}" needs one start time for each paragraph, or none at all.')
        # Each start must be a plain number, later than the one before it, and inside the recording.
        if any(type(at) not in (int, float) for at in s["starts"]) or not all(
                a < b for a, b in zip([-1, *s["starts"]], [*s["starts"], s["seconds"]])) or s["starts"] and s["starts"][0] < 0:
            raise SystemExit(f'listen.json: the starts of "{s["title"]}" must be numbers that go up and end before the scene does.')
    return [s for s in found if (AUDIO / f'{s["id"]}.mp3').exists()]


def clock(seconds):
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def listen_stage():
    out = []
    for s in scenes():
        starts = s["starts"] or [None] * len(s["text"])
        words = "".join(f'<p{"" if at is None else f" data-at={at}"}>{safe(p)}</p>' for p, at in zip(s["text"], starts))
        warning = '<p class="strong">Strong language</p>' if s["strong_language"] else ""
        out.append(f'''
<article class="hear" id="{s["id"]}" tabindex="-1">
  <img class="behind" src="assets/img/{s["picture"]}.webp" alt="{safe(s["alt"])}" loading="lazy">
  <div class="deck">
    <h2>{safe(s["title"])}</h2>
    <p class="line">{safe(s["from"])}</p>
    <p>{safe(s["intro"])}</p>{warning}
    <audio controls preload="none" src="assets/audio/{s["id"]}.mp3" data-length="{s["seconds"]}"></audio>
    <p class="voice">{safe(s["voice"])}</p>
  </div>
  <div class="words" tabindex="0" role="region" aria-label="The words of {safe(s["title"])}">{words}</div>
</article>''')
    return "".join(out)


def listen_list():
    return "".join(
        f'<li><a href="#{s["id"]}"><img src="assets/img/{s["picture"]}.webp" alt="{safe(s["alt"])}" loading="lazy">'
        f'<b>{safe(s["title"])}</b><span>{clock(s["seconds"])}</span></a></li>' for s in scenes())
