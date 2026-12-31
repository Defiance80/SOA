"""Builds the Shadows of Ascension website.

Run it from this folder with:   python build.py

WHY THIS FILE EXISTS
A website with six pages repeats a lot: the same menu, the same footer, the
same layout for every character. If you wrote each page by hand, changing one
menu link would mean editing six files. So the words live in "content", the
page layouts live in "pages", and this script joins them into finished HTML
in the "site" folder. "site" is the only folder that goes on the internet.

It uses only what comes with Python, so there is nothing to install.
"""
import html
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
CONTENT = HERE / "content"
PAGES = HERE / "pages"
SITE = HERE / "site"

# file name, menu label, browser title, description for Google and link previews
MENU = [
    ("index", "", "Shadows of Ascension",
     "The world of Eloquence, from the dark science-fantasy novels by Cory Austin."),
    ("world", "The known world", "The known world of Eloquence",
     "Explore the map of Eloquence: Utilta, Uwell, Faint, Rindon, Damascus and the sealed south."),
    ("characters", "Characters", "Characters of Shadows of Ascension",
     "Meet Aesir, Raijeen and the people around them."),
    ("houses", "Houses and factions", "Houses and factions of Eloquence",
     "The hawk, the bear, the lion, the cobra and the dragon, and the powers that move between them."),
    ("lore", "Lore", "Lore of Eloquence",
     "A short history of Eloquence and a glossary of its peoples, places and powers."),
    ("books", "The books", "The books of Shadows of Ascension",
     "Genesis of Two Sons and Parasites & Prophecies, by Cory Austin."),
]


def load(name):
    """Read one content file and turn it into Python lists and dictionaries."""
    return json.loads((CONTENT / f"{name}.json").read_text(encoding="utf-8"))


def safe(text):
    """Escape characters such as & and < so the browser shows them as text."""
    return html.escape(text, quote=True)


def paragraphs(lines):
    return "".join(f"<p>{safe(line)}</p>" for line in lines)


characters = load("characters")
houses = load("houses")
places = load("places")
glossary = load("glossary")
factions = load("factions")


def check_content():
    """Stop with a plain message if a content file has a slip in it.

    Text always goes through safe(), but an id, a picture name or a map position
    is written straight into the HTML. So those must be exactly what we expect:
    ids and picture names in small letters, digits and hyphens, positions as numbers.
    """
    for group in (characters, houses, places):
        for item in group:
            for key in ("id", "image"):
                value = item.get(key, "")
                if not re.fullmatch(r"[a-z0-9-]+", value) and not (key == "image" and value == ""):
                    raise SystemExit(f'"{value}" cannot be used as the {key} of {item["name"]}: use small letters, digits and hyphens.')
    for place in places:
        for key in "xywh":
            if type(place[key]) not in (int, float):
                raise SystemExit(f'The "{key}" of {place["name"]} must be a number without quotes.')
    terms = {entry["term"] for part in glossary for entry in part["entries"]}
    for group in factions:
        for name in group["items"]:
            if name not in terms:
                raise SystemExit(f'factions.json lists "{name}", but glossary.json has no entry with exactly that name.')


check_content()
house_by_id = {house["id"]: house for house in houses}


def character_stage():
    out = []
    for c in characters:
        house = house_by_id.get(c["house"])
        seal = (f'<a class="seal" href="houses.html#{house["id"]}"><img src="assets/img/seal-{house["id"]}.webp" '
                f'alt="{safe(house["name"])}, {safe(house["beast"].lower())}" width="520" height="520"></a>') if house else ""
        house_row = f'<div><dt>House</dt><dd><a href="houses.html#{house["id"]}">{safe(house["name"][6:])}</a></dd></div>' if house else ""
        by = f'<cite>{safe(c["quote_by"])}</cite>' if c["quote_by"] else ""
        quote = safe(c["quote"]) if c["quote_by"] else f"“{safe(c['quote'])}”"
        out.append(f'''
<article class="person" id="{c["id"]}" tabindex="-1">
  <div class="portrait"><img src="assets/img/people/{c["id"]}.webp" alt="Portrait of {safe(c["name"])}"></div>
  <div class="about">
    <h2>{safe(c["name"])}</h2>
    <p class="line">{safe(c["line"])}</p>
    {paragraphs(c["bio"])}
    <blockquote>{quote}{by}</blockquote>
    <dl>{house_row}<div><dt>Home</dt><dd>{safe(c["home"])}</dd></div><div><dt>Carries</dt><dd>{safe(c["carries"])}</dd></div></dl>
  </div>
  {seal}
</article>''')
    return "".join(out)


def character_roster():
    items = [f'<li><a href="#{c["id"]}"><img src="assets/img/people/{c["id"]}.webp" alt=""><span>{safe(c["name"].split()[0])}</span></a></li>'
             for c in characters]
    items += [f'<li class="sealed"><div><img src="assets/img/people/sealed-{n}.webp" alt=""><span>Sealed</span></div></li>' for n in (1, 2, 3)]
    return "".join(items)


def house_list():
    out = []
    for h in houses:
        members = [c for c in characters if c["house"] == h["id"]]
        links = "".join(f'<a href="characters.html#{c["id"]}"><img src="assets/img/people/{c["id"]}.webp" alt="">{safe(c["name"].split()[0])}</a>' for c in members)
        words = f'<blockquote>“{safe(h["words"])}”<cite>{safe(h["by"])}</cite></blockquote>' if h["words"] else ""
        out.append(f'''
<section class="house" id="{h["id"]}">
  <img class="coin" src="assets/img/seal-{h["id"]}.webp" alt="Gold seal: {safe(h["beast"].lower())}" width="520" height="520">
  <div><h2>{safe(h["name"])}</h2><p class="line">{safe(h["beast"])}. Seat: {safe(h["seat"])}.</p>{paragraphs(h["text"])}</div>
  <div class="kin">{words}<div class="members">{links}</div></div>
</section>''')
    return "".join(out)


def faction_list():
    words = {e["term"]: e["text"] for part in glossary for e in part["entries"]}
    out = []
    for g in factions:
        rows = "".join(f"<div><dt>{safe(tidy(name))}</dt><dd>{safe(words[name])}</dd></div>" for name in g["items"])
        out.append(f'<section><h3>{safe(g["group"])}</h3><dl>{rows}</dl></section>')
    return "".join(out)


def tidy(term):
    """The glossary files 'Spire, the' under S. On its own it reads 'The Spire'."""
    return "The " + term[:-5] if term.endswith(", the") else term


def map_spots():
    return "".join(
        f'<button class="spot" type="button" data-place="{p["id"]}" aria-label="{safe(p["name"])}" '
        f'style="left:{p["x"]}%;top:{p["y"]}%;width:{p["w"]}%;height:{p["h"]}%"></button>' for p in places)


def place_list():
    out = []
    for p in places:
        picture = f'<img src="assets/img/places/{p["image"]}.webp" alt="{safe(p["alt"])}" loading="lazy">' if p["image"] else ""
        note = '<p class="note">Known only from the map.</p>' if p["source"] == "map" else ""
        out.append(f'<article class="place" id="{p["id"]}"><h2><a href="#{p["id"]}">{safe(p["name"])}</a></h2><div>{picture}<p>{safe(p["text"])}</p>{note}</div></article>')
    return "".join(out)


def glossary_list():
    out = []
    for part in glossary:
        rows = "".join(f'<div class="entry"><dt>{safe(e["term"])}</dt><dd>{safe(e["text"])}</dd></div>' for e in part["entries"])
        out.append(f'<section class="part"><h3>{safe(part["heading"])}</h3><dl>{rows}</dl></section>')
    return "".join(out)


def seal_row():
    return "".join(f'<a href="houses.html#{h["id"]}"><img src="assets/img/seal-{h["id"]}.webp" alt="" width="520" height="520" loading="lazy"><span>{safe(h["name"][6:])}</span></a>' for h in houses)


# Every {{word}} in a page file is swapped for the HTML made above.
BLOCKS = {
    "character_stage": character_stage(),
    "character_roster": character_roster(),
    "house_list": house_list(),
    "faction_list": faction_list(),
    "map_spots": map_spots(),
    "place_list": place_list(),
    "glossary_list": glossary_list(),
    "seal_row": seal_row(),
}


def page_body(name):
    body = (PAGES / f"{name}.html").read_text(encoding="utf-8")
    for word, block in BLOCKS.items():
        body = body.replace("{{" + word + "}}", block)
    return body


def full_page(name, title, description, body):
    links = "".join(
        f'<a href="{file}.html"{" aria-current=page" if file == name else ""}>{safe(label)}</a>'
        for file, label, *_ in MENU if label)
    layout = (PAGES / "_layout.html").read_text(encoding="utf-8")
    parts = {"title": safe(title), "description": safe(description), "links": links, "body": body, "name": name}
    for word, value in parts.items():
        layout = layout.replace("{{" + word + "}}", value)
    return layout


if __name__ == "__main__":
    # Make every page first and save them after, so a mistake in one page can't leave the site half updated.
    finished = {name: full_page(name, title, description, page_body(name)) for name, label, title, description in MENU}
    for name, page in finished.items():
        (SITE / f"{name}.html").write_text(page, encoding="utf-8")
        print("built", f"site/{name}.html")
