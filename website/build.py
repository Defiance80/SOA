"""Builds the Shadows of Ascension website.

Run it from this folder with:   python build.py

WHY THIS FILE EXISTS
A website with seven pages repeats a lot: the same menu, the same footer, the
same layout for every character. If you wrote each page by hand, changing one
menu link would mean editing seven files. So the words live in "content", the
page layouts live in "pages", and this script joins them into finished HTML
in the "site" folder. "site" is the only folder that goes on the internet.

It uses only what comes with Python, so there is nothing to install.
"""
import hashlib
import html
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
CONTENT = HERE / "content"
PAGES = HERE / "pages"
SITE = HERE / "site"

# The site's own address. Search engines and shared links need it written out in full.
# Change it here when the site moves to a new domain, then run this file again.
ADDRESS = "https://soa-lilac.vercel.app"

# file name, menu label, browser title, description for Google and link previews
MENU = [
    ("index", "", "Shadows of Ascension | Dark fantasy books by Cory Austin",
     "Two brothers wake in a sealed tomb, in an empire built on a lie. Enter Eloquence, the Black fantasy world of Cory Austin’s dark fantasy book series."),
    ("world", "The known world", "Fantasy map of Eloquence | Shadows of Ascension",
     "Explore an interactive fantasy map. Light up the kingdoms and empires of Eloquence, from walled Utilta to the buried cities of Uwell and the sealed south."),
    ("places", "Lands and cities", "Lands and cities of Eloquence | Shadows of Ascension",
     "A guide to every country in the dark fantasy world of Eloquence: its kingdoms, its cities, who rules them, and what travelers say about the rest."),
    ("characters", "Characters", "Black anime-style fantasy characters | Shadows of Ascension",
     "Meet twelve Black characters, women and men, drawn in a dark anime style: Aesir, Raijeen, Naska, Madalene, Kha’Taar and more from the dark fantasy books."),
    ("houses", "Houses and factions", "Noble houses and factions | Shadows of Ascension",
     "Hawk, bear, lion, cobra, dragon. Meet the five great houses of a dark fantasy empire, the men and women who carry their names, and the factions between."),
    ("arsenal", "Arsenal", "Sci-fi fantasy weapons and pacers | Shadows of Ascension",
     "Laser rifles, plasma rifles, hovering war-pacers and glowing stone. See the science fiction edge of a dark fantasy world, and why nobody there fires bullets."),
    ("lore", "Lore", "Lore, history and glossary | Shadows of Ascension",
     "The Eliant Wars, the Black Queen, Orma and the Sleeping Gods: a short history and searchable glossary for the Black fantasy world of Shadows of Ascension."),
    ("gallery", "Gallery", "Black anime-style fantasy films | Shadows of Ascension",
     "Watch Khalderis: The Black Queen, Episode 1, and more short films with Black heroes in a dark anime style, from the dark fantasy books by Cory Austin."),
    ("books", "The books", "Dark fantasy books with Black heroes | Shadows of Ascension",
     "Start with Genesis of Two Sons, then Parasites & Prophecies. Two illustrated dark fantasy books by Cory Austin, with Black heroes and forgotten science."),
]

# Pages people only reach while ordering: built like the rest, but kept out of the menu and the sitemap.
ORDER_PAGES = [
    ("cart", "", "Your cart | Shadows of Ascension", "Pre-order the Shadows of Ascension books."),
    ("thanks", "", "Your order | Shadows of Ascension", "Your Shadows of Ascension pre-order."),
]

# Where each page lives on the site. In pages and content files, keep writing links the short way,
# such as houses.html#rolt: this list turns them into /world/houses#rolt when the site is built.
# A page that isn't listed lives at its own name. Never change an address once people have shared it,
# or, if you must, add the old one to "redirects" in the vercel.json at the top of the repository.
PATHS = {
    "index": "",
    "places": "world/lands", "houses": "world/houses", "arsenal": "world/arsenal", "lore": "world/lore",
    "listen": "books/listen", "thanks": "cart/thanks",
    "terms": "legal/terms", "privacy": "legal/privacy", "disclaimer": "legal/disclaimer", "copyright": "legal/copyright",
}

# The call to action at the end of each page: a line, then two links (page, words on the button).
NEXT = {
    "world": ("You have seen the map. Meet the people fighting over it.", ("characters", "Meet the characters"), ("places", "Read about every land")),
    "places": ("Every land here has someone who wants it.", ("houses", "See the houses"), ("books", "See the books")),
    "characters": ("Now watch them bleed.", ("gallery", "Watch Episode 1"), ("books", "See the books")),
    "houses": ("Twelve votes. One empty throne.", ("characters", "Choose who to follow"), ("lore", "Read the history")),
    "arsenal": ("See what it looks like when it all goes off.", ("gallery", "Watch Episode 1"), ("books", "See the books")),
    "lore": ("Some of it is true. The books say which.", ("books", "See the books"), ("arsenal", "See the weapons")),
    "gallery": ("The films are the spark. The books are the fire.", ("books", "See the books"), ("characters", "Meet the characters")),
    "books": ("Meet the brothers first.", ("characters", "Meet the characters"), ("gallery", "Watch Episode 1")),
}

# These pages are linked from the footer and stay out of the menu at the top.
LEGAL = [
    ("terms", "Terms and conditions", "Terms and conditions | Shadows of Ascension",
     "The rules for using the Shadows of Ascension website, home of Cory Austin’s dark fantasy books: sharing, pre-orders, the newsletter and who owns what."),
    ("privacy", "Privacy policy", "Privacy policy | Shadows of Ascension",
     "What the Shadows of Ascension website keeps about you, how cookies and films work here, and how to leave the newsletter or have your details deleted."),
    ("disclaimer", "Disclaimer", "Disclaimer | Shadows of Ascension",
     "Shadows of Ascension is a work of fiction. What to expect from its books and films, including horror, violence and strong language, and what they are not."),
    ("copyright", "Copyright", "Copyright and credits | Shadows of Ascension",
     "Copyright in the Shadows of Ascension books, characters, art, map and films by Cory Austin, how to ask to use them, and credits for the site’s design."),
]

# The picture each page shows when someone shares its link, and a description of that picture.
# The file is site/assets/img/share-NAME.jpg, 1200 by 630. A page that isn't listed here uses share.jpg.
SHARE = {
    "world": "Part of the hand-drawn map of Eloquence, with the Shadows of Ascension title in gold",
    "places": "Waterfalls and a rail line on storm-lit sea cliffs, with the Shadows of Ascension title in gold",
    "characters": "Four Black characters from Shadows of Ascension, Naska, Aesir, Raijeen and Kha’Taar, drawn in a dark anime style",
    "houses": "Five gold house seals: cobra, dragon, hawk, lion and bear",
    "lore": "A Black woman with pointed ears before a drowned city in moonlight, with the Shadows of Ascension title in gold",
    "arsenal": "A hooded rider firing a red laser rifle from a hovering war-pacer, with the words Pacers and weapons",
    "gallery": "Aesir with blue light in his palm beside Kha’Taar in gold and green armor, with the Shadows of Ascension title in gold",
    "books": "The covers of Genesis of Two Sons and Parasites & Prophecies side by side",
}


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
places = load("places")        # every country, with its cities inside it
outlines = load("outlines")    # the shape of each country on the map picture
glossary = load("glossary")
factions = load("factions")
settings = load("site")       # contact address, newsletter and designer
questions = load("questions")
media = load("media")
shop = load("shop")             # prices and the ship date. api/checkout.js reads the same file
arsenal = load("arsenal")

# The six people offered on the home page, in this order. Any id from characters.json works.
PARTY = ["aesir", "raijeen", "naska", "askan", "madalene", "khataar"]


# What the scenery behind a character shows, for people who can't see it.
BACKDROPS = {
    "places/lower-city": "The narrow streets and hanging lights of Utilta’s Lower City",
    "places/utilta": "The walled capital of Utilta",
    "places/nirarch": "The Nirarch Mountains",
    "places/uwell": "The buried cities of Uwell",
    "scenes/lesson": "Aelayla’s library by candlelight",
    "scenes/wren": "A four-masted airship over a cold grey sea",
    "scenes/khalderis": "The dead city of Khalderis",
}


def check_content():
    """Stop with a plain message if a content file has a slip in it.

    Text always goes through safe(), but an id, a picture name or a map position
    is written straight into the HTML. So those must be exactly what we expect:
    ids and picture names in small letters, digits and hyphens, positions as numbers.
    """
    towns = [town for land in places for town in land["places"]]
    for group in (characters, houses, places, towns, media["films"], media["scenes"]):
        for item in group:
            for key in ("id", "image"):
                value = item.get(key, "")
                if not re.fullmatch(r"[a-z0-9-]+", value) and not (key == "image" and value == ""):
                    raise SystemExit(f'"{value}" cannot be used as the {key} of {item.get("name") or item["title"]}: use small letters, digits and hyphens.')
    names = [item["id"] for item in places + towns]
    for name in names:
        if names.count(name) > 1:
            raise SystemExit(f'places.json uses the id "{name}" twice. A link can only lead to one of them.')
    for name, shape in outlines.items():
        if name not in {land["id"] for land in places} or not re.fullmatch(r"M\d+ \d+(L\d+ \d+){2,}Z", shape):
            raise SystemExit(f'"{name}" in outlines.json needs a country with that id in places.json, and a shape like M10 10L20 10L20 20Z.')
    if not media["films"]:
        raise SystemExit("media.json needs at least one film. The first one is framed on the home page.")
    for film in media["films"]:
        if not re.fullmatch(r"(\d+(\?h=[0-9a-f]+)?)?", film.get("vimeo", "")):
            raise SystemExit(f'"{film["vimeo"]}" is not a Vimeo number. For https://vimeo.com/123456 write 123456.')
    for item in media["films"] + media["scenes"]:
        if not item.get("alt", "").strip():
            raise SystemExit(f'{item["title"]} in media.json needs an "alt": a few words saying what the picture shows, for people who cannot see it.')
    for person in characters:
        if not person.get("alt", "").strip():
            raise SystemExit(f'{person["name"]} in characters.json needs an "alt": a few words saying what the portrait shows, for people who cannot see it.')
    letter = settings["newsletter"]
    for link in (letter["action"], settings["designer_link"]):
        if link and not link.startswith("https://"):
            raise SystemExit(f'"{link}" in site.json must be a full address that starts with https://')
    if letter["action"] and not settings["contact_email"]:
        raise SystemExit("site.json needs a contact_email before the newsletter can open.")
    known = {c["id"] for c in characters}
    for name in PARTY:
        if name not in known:
            raise SystemExit(f'PARTY in build.py lists "{name}", but characters.json has no such id.')
    pages = {f"{page[0]}.html" for page in MENU + LEGAL}
    for item in questions:
        if item["link"].split("#")[0] not in pages:
            raise SystemExit(f'"{item["link"]}" in questions.json is not a page of this site.')
    ids = [item["id"] for item in shop["items"]]
    if len(set(ids)) != len(ids):
        raise SystemExit("Two items in shop.json share an id, so the cart could not tell them apart.")
    for item in shop["items"]:
        if item["ready_by"] is not None:
            try:
                date.fromisoformat(item["ready_by"])
            except (TypeError, ValueError):
                raise SystemExit(f'"ready_by" of {item["id"]} in shop.json must be null or look like "2027-03-31": year, month, day.')
        if item["mailed"] not in (True, False, None):
            raise SystemExit(f'"mailed" of {item["id"]} in shop.json must be true (a parcel), false (a download) or null (not decided).')
        if type(item["most"]) is not int or item["most"] < 1:
            raise SystemExit(f'"most" of {item["id"]} in shop.json must be a whole number, 1 or more.')
        if not (SITE / "assets/img" / item["picture"]).exists():
            raise SystemExit(f'{item["id"]} in shop.json asks for the picture {item["picture"]}, which is not in site/assets/img.')
    if not shop["countries"] or not all(re.fullmatch(r"[A-Z]{2}", code) for code in shop["countries"]):
        raise SystemExit('"countries" in shop.json needs at least one two-letter country code, such as "US".')
    prices = [(item["id"], item["price_cents"], 1) for item in shop["items"]] + [("shipping", shop["shipping_cents"], 0)]
    for name, cents, least in prices:
        if cents is not None and (type(cents) is not int or cents < least):
            raise SystemExit(f'The price of {name} in shop.json must be whole cents with no quotes or dot: $20.00 is 2000.')
    if shop["open"] and shop["contact_email"] != settings["contact_email"]:
        raise SystemExit("contact_email in shop.json and in site.json must be the same address.")
    if shop["open"] and (not for_sale() or not shop["contact_email"] or (shop["shipping_cents"] is None and any(item["mailed"] for item in for_sale()))):
        raise SystemExit('shop.json says "open": true, but "shipping_cents", "contact_email" or every item is still unfinished.')
    terms = {entry["term"] for part in glossary for entry in part["entries"]}
    for group in factions:
        for name in group["items"]:
            if name not in terms:
                raise SystemExit(f'factions.json lists "{name}", but glossary.json has no entry with exactly that name.')


def for_sale():
    """Items with a price, a promised date and a way to reach the buyer. The rest stay off the site until all three are set."""
    return [item for item in shop["items"] if item["price_cents"] and item["ready_by"] and item["mailed"] is not None]


check_content()
house_by_id = {house["id"]: house for house in houses}


def seal_of(house):
    """The round gold seal that sits on the top edge of a framed panel."""
    if not house:
        return ""
    return (f'<a class="seal" href="houses.html#{house["id"]}"><img src="assets/img/seal-{house["id"]}.webp" '
            f'alt="{safe(house["name"])}, {safe(house["beast"].lower())}" width="520" height="520"></a>')


def character_stage():
    out = []
    for c in characters:
        house = house_by_id.get(c["house"])
        house_row = f'<div><dt>House</dt><dd><a href="houses.html#{house["id"]}">{safe(house["name"][6:])}</a></dd></div>' if house else ""
        by = f'<cite>{safe(c["quote_by"])}</cite>' if c["quote_by"] else ""
        quote = safe(c["quote"]) if c["quote_by"] else f"“{safe(c['quote'])}”"
        out.append(f'''
<article class="person" id="{c["id"]}" tabindex="-1" style="--light:{c["light"]}">
  <img class="place" src="assets/img/{c["backdrop"]}.webp" alt="{BACKDROPS[c["backdrop"]]}" loading="lazy">
  <b class="ghost" aria-hidden="true">{safe(c["name"].split()[0])}</b>
  <div class="portrait"><img class="whole" src="assets/img/figures/{c["id"]}.webp" alt="{safe(c["alt"])}" height="1080" loading="lazy">
    <img class="close" src="assets/img/people/{c["id"]}.webp" alt="{safe(c["name"])}, seen close up" loading="lazy">
    <button class="nearer" type="button">Look closer</button></div>
  <div class="about framed">
    {seal_of(house)}
    <h2>{safe(c["name"])}</h2>
    <p class="line">{safe(c["line"])}</p>
    {paragraphs(c["bio"])}
    <blockquote>{quote}{by}</blockquote>
    <dl>{house_row}<div><dt>Home</dt><dd>{safe(c["home"])}</dd></div><div><dt>Carries</dt><dd>{safe(c["carries"])}</dd></div></dl>
  </div>
</article>''')
    return "".join(out)


def party():
    """Home page: six portraits to press, and one large figure at a time."""
    chosen = [next(c for c in characters if c["id"] == name) for name in PARTY]
    tabs = "".join(
        f'<button type="button" role="tab" id="tab-{c["id"]}" aria-controls="who-{c["id"]}" style="--light:{c["light"]}">'
        f'<img class="standing" src="assets/img/figures/{c["id"]}.webp" alt="{safe(c["name"])}, full figure" height="1080" loading="lazy"><img class="face" src="assets/img/people/{c["id"]}.webp" alt="{safe(c["name"])}, portrait" loading="lazy">'
        f'<span>{safe(c["name"].split()[0])}</span></button>' for c in chosen)
    panels = "".join(f'''
<article class="who" role="tabpanel" id="who-{c["id"]}" aria-labelledby="tab-{c["id"]}" style="--light:{c["light"]}">
  <img class="figure" src="assets/img/figures/{c["id"]}.webp" alt="{safe(c["alt"])}" height="1080" loading="lazy">
  <div class="framed">
    {seal_of(house_by_id.get(c["house"]))}
    <h3>{safe(c["name"])}</h3>
    <p class="line">{safe(c["line"])}</p>
    <p>{safe(c["bio"][0])}</p>
    <p><a class="go" href="characters.html#{c["id"]}">More about {safe(c["name"].split()[0])}</a></p>
  </div>
</article>''' for c in chosen)
    return f'<div class="tabs" role="tablist" aria-label="Characters">{tabs}</div>{panels}'


def question_list():
    return "".join(
        f'<details><summary>{safe(q["question"])}</summary><div><p>{safe(q["answer"])}</p>'
        f'<p><a href="{q["link"]}">{safe(q["label"])}</a></p></div></details>' for q in questions)


def newsletter_ready():
    return bool(settings["newsletter"]["action"])


def signup(place):
    """The newsletter form. It sends the address straight to the newsletter company, so the site never stores it.

    It opens in a new tab because the company shows its own confirmation there.
    """
    letter = settings["newsletter"]
    return (f'<form class="signup" action="{safe(letter["action"])}" method="post" target="_blank" rel="noopener">'
            f'<label for="mail-{place}">Your email address</label>'
            f'<div><input id="mail-{place}" type="email" name="{safe(letter["field"])}" autocomplete="email" required maxlength="254"><button class="plaque lit" type="submit">Sign me up</button></div>'
            '<p>Leave any time, from any letter. See the <a href="privacy.html">privacy policy</a>.</p></form>')


def newsletter_window():
    """The popup. Left out completely until site.json says where signups go."""
    if not newsletter_ready():
        return ""
    return f'''<dialog class="letter" aria-labelledby="letter-title">
  <button class="shut-it" type="button" aria-label="Close">×</button>
  <img src="assets/img/scenes/black-queen-small.webp" alt="Aesir and Kha’Taar in the film Khalderis: The Black Queen" width="480" height="270" loading="lazy">
  <h2 id="letter-title">Hear it first</h2>
  <p>New films, news of the books, and the day they ship.</p>
  {signup("window")}
</dialog>'''


def newsletter_footer():
    if not newsletter_ready():
        return ""
    return f'<section class="join"><h2>Hear it first</h2><p>New films, news of the books, and the day they ship.</p>{signup("footer")}</section>'


def contact():
    mail = settings["contact_email"]
    if not mail:
        return "<h2>Contact</h2><p>A contact address will be listed here before signups or orders open.</p>"
    return f'<h2>Contact</h2><p>Write to <a href="mailto:{safe(mail)}">{safe(mail)}</a>.</p>'


def home_state():
    state = settings["home_state"]
    return f"<h2>Which law applies</h2><p>These terms follow the laws of {safe(state)}, in the United States.</p>" if state else ""


def designer():
    name, link = safe(settings["designer"]), settings["designer_link"]
    return f'<a href="{safe(link)}">{name}</a>' if link else name


def cue(film):
    """A film's picture with a small play mark on it.

    It is a plain link to the film. site.js catches the press and puts the player
    in its place, so nothing loads from Vimeo until someone asks for the film.
    """
    address = f'https://vimeo.com/{film["vimeo"].split("?")[0]}' if film.get("vimeo") else f'assets/film/{film["id"]}.mp4'
    player = f'https://player.vimeo.com/video/{film["vimeo"]}' if film.get("vimeo") else address
    return (f'<a class="cue" href="{address}" data-player="{player}" data-title="{safe(film["title"])}" aria-label="Watch {safe(film["title"])}">'
            f'<img src="assets/img/scenes/{film["id"]}.webp" alt="{safe(film["alt"])}" width="1280" height="720"><i class="play" aria-hidden="true"></i></a>')


def about_film(film):
    note = f' <i>{safe(film["note"])}</i>' if film.get("note") else ""
    return f'<b>{safe(film["title"])}</b><span>{safe(film["text"])}{note}</span>'


def feature():
    """The first film in media.json, framed near the top of the home page."""
    film = media["films"][0]
    return f'''
<div class="title"><p class="label">{safe(film["label"])}</p><h2>{safe(film["title"])}</h2></div>
<div class="player framed">{cue(film)}</div>
<p class="now"><span>{safe(film["text"])} <i>{safe(film.get("note", ""))}</i></span></p>'''


def theatre():
    """The gallery: one large frame, and small pictures that change what is in it."""
    films = "".join(
        f'<li><a id="film-{f["id"]}" href="#film-{f["id"]}"><img src="assets/img/scenes/{f["id"]}-small.webp" alt="{safe(f["alt"])}" width="480" height="270" loading="lazy"><span>{safe(f["title"])}</span></a>'
        f'<template><div>{cue(f)}</div><p>{about_film(f)}</p></template></li>' for f in media["films"])
    scenes = "".join(
        f'<li><a id="scene-{s["id"]}" href="#scene-{s["id"]}"><img src="assets/img/scenes/{s["id"]}-small.webp" alt="{safe(s["alt"])}" width="480" height="270" loading="lazy"><span>{safe(s["title"])}</span></a>'
        f'<template><div><img src="assets/img/scenes/{s["id"]}.webp" alt="{safe(s["alt"])}"></div><p><b>{safe(s["title"])}</b></p></template></li>' for s in media["scenes"])
    first = media["films"][0]
    return f'''
<div class="player framed">{cue(first)}</div>
<p class="now" aria-live="polite">{about_film(first)}</p>
<div class="reels"><section><h2>Films</h2><ul>{films}</ul></section><section><h2>Scenes</h2><ul>{scenes}</ul></section></div>'''


def gallery_row():
    """A few small pictures on the home page that lead into the gallery."""
    chosen = [("film", f) for f in media["films"][1:]] + [("scene", s) for s in media["scenes"]]
    return "".join(
        f'<li><a href="gallery.html#{kind}-{item["id"]}"><img src="assets/img/scenes/{item["id"]}.webp" alt="{safe(item["alt"])}" width="1280" height="720" loading="lazy"><span>{safe(item["title"])}</span></a></li>'
        for kind, item in chosen[:4])


def character_roster():
    items = [f'<li><a href="#{c["id"]}"><img src="assets/img/people/{c["id"]}.webp" alt="{safe(c["name"])}"><span>{safe(c["name"].split()[0])}</span></a></li>'
             for c in characters]
    items += [f'<li class="sealed"><div><img src="assets/img/people/sealed-{n}.webp" alt="A figure in shadow, not yet revealed"><span>Sealed</span></div></li>' for n in (1, 2, 3)]
    return "".join(items)


def house_list():
    out = []
    for h in houses:
        members = [c for c in characters if c["house"] == h["id"]]
        links = "".join(f'<a href="characters.html#{c["id"]}" style="--light:{c["light"]}"><img src="assets/img/figures/{c["id"]}.webp" alt="{safe(c["name"])}, full figure" height="1080" loading="lazy"><span>{safe(c["name"].split()[0])}</span></a>' for c in members)
        words = f'<blockquote>“{safe(h["words"])}”<cite>{safe(h["by"])}</cite></blockquote>' if h["words"] else ""
        out.append(f'''
<section class="house" id="{h["id"]}" style="--light:{h["light"]}">
  <img class="coin" src="assets/img/seal-{h["id"]}.webp" alt="Gold seal of {safe(h["name"])}: {safe(h["beast"].lower())}" width="520" height="520">
  <div><h2>{safe(h["name"])}</h2><p class="line">{safe(h["beast"])}. Seat: {safe(h["seat"])}.</p>{paragraphs(h["text"])}</div>
  <div class="kin">{words}</div>
  <div class="members">{links}</div>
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


def cities(land):
    return ", ".join(town["name"] for town in land["places"])


def map_lands():
    """The invisible shapes that lie over the map picture. Each one is a link to that country's words.

    The shapes are drawn as SVG, a kind of picture made of points instead of dots of color.
    The browser knows exactly where its edges are, so it can tell which country the mouse is over.
    """
    shapes = "".join(
        f'<a href="places.html#{p["id"]}" data-land="{p["id"]}" data-name="{safe(p["name"])}" data-power="{safe(p["power"])}" data-cities="{safe(cities(p))}" '
        f'aria-label="{safe(". ".join(filter(None, [p["name"], p["power"], cities(p)])))}"><path d="{outlines[p["id"]]}"/></a>'
        for p in places if p["id"] in outlines)
    return f'<svg class="lands" viewBox="0 0 1462 2200" width="1462" height="2200"><path class="dusk" d=""/>{shapes}</svg>'


def land_index():
    """The list beside the map: the same links, in words."""
    rows = []
    for p in places:
        power = f'<i>{safe(p["power"])}</i>' if p["power"] else ""
        towns = f"<span>{safe(cities(p))}</span>" if p["places"] else ""
        rows.append(f'<li><a href="places.html#{p["id"]}" data-for="{p["id"]}"><b>{safe(p["name"])}</b>{power}{towns}</a></li>')
    return f'<ul>{"".join(rows)}</ul>'


def map_piece(land):
    """A cut of the map around one country, with everything else in shadow."""
    shape = outlines[land["id"]]
    numbers = [int(n) for n in re.findall(r"\d+", shape)]
    left, right, top, bottom = min(numbers[::2]), max(numbers[::2]), min(numbers[1::2]), max(numbers[1::2])
    left, top, right, bottom = max(0, left - 40), max(0, top - 40), min(1462, right + 40), min(2200, bottom + 40)
    return (f'<a class="piece" href="world.html#{land["id"]}"><svg viewBox="{left} {top} {right - left} {bottom - top}" role="img" aria-label="{safe(land["name"])} on the map">'
            f'<image href="assets/img/map.webp" width="1462" height="2200"/><path class="dusk" d="M0 0H1462V2200H0Z{shape}"/><path class="edge" d="{shape}"/></svg>'
            f'<span>Find it on the map</span></a>')


def land_picture(item, size):
    if not item["image"]:
        return ""
    return f'<img src="assets/img/places/{item["image"]}.webp" alt="{safe(item["alt"])}" loading="lazy" class="{size}">'


def land_list():
    """The Lands and cities page. Every country and every city gets an id, so a link can lead straight to it."""
    out = []
    for p in places:
        piece = map_piece(p) if p["id"] in outlines else ""
        power = f'<p class="line">{safe(p["power"])}</p>' if p["power"] else ""
        note = '<p class="note">The books have not gone here yet. This much is written on the map.</p>' if p["source"] == "map" else ""
        towns = "".join(f'<article class="town" id="{t["id"]}">{land_picture(t, "small")}<div><h3>{safe(t["name"])}</h3><p>{safe(t["text"])}</p></div></article>' for t in p["places"])
        out.append(f'''
<section class="land" id="{p["id"]}">
  <div class="chart">{piece}</div>
  <div><h2>{safe(p["name"])}</h2>{power}{paragraphs(p["text"])}{note}{land_picture(p, "wide")}{towns}</div>
</section>''')
    return "".join(out)


def land_links():
    return "".join(f'<a href="#{p["id"]}">{safe(p["name"])}</a>' for p in places)


def glossary_list():
    out = []
    for part in glossary:
        rows = "".join(f'<div class="entry"><dt>{safe(e["term"])}</dt><dd>{safe(e["text"])}</dd></div>' for e in part["entries"])
        out.append(f'<section class="part"><h3>{safe(part["heading"])}</h3><dl>{rows}</dl></section>')
    return "".join(out)


def seal_row():
    return "".join(f'<a href="houses.html#{h["id"]}"><img src="assets/img/seal-{h["id"]}.webp" alt="Gold seal of {safe(h["name"])}: {safe(h["beast"].lower())}" width="520" height="520" loading="lazy"><span>{safe(h["name"][6:])}</span></a>' for h in houses)


def shots():
    """The five things a visitor can send at the force field. site.js draws what happens."""
    return "".join(f'<button type="button" data-shot="{s["id"]}" data-end="{s["end"].lower()}"><b>{safe(s["name"])}</b><i>{safe(s["end"])}</i><span>{safe(s["text"])}</span></button>' for s in arsenal["shots"])


def weapons():
    return "".join(
        f'<article style="--light:{w["light"]}" id="{w["id"]}"><i class="wheel" aria-hidden="true"></i>'
        f'<img src="assets/img/tech/{w["id"]}.webp" alt="{safe(w["alt"])}" width="{w["size"][0]}" height="{w["size"][1]}" loading="lazy">'
        f'<div><p class="tag">{safe(w["tag"])}</p><h3>{safe(w["name"])}</h3><p>{safe(w["text"])}</p></div></article>' for w in arsenal["weapons"])


def stones():
    return "".join(f'<li style="--light:{s["light"]}"><img src="assets/img/tech/stone-{s["id"]}.webp" alt="{safe(s["alt"])}" width="700" height="700" loading="lazy"><h3>{safe(s["name"])}</h3><p>{safe(s["text"])}</p></li>' for s in arsenal["stones"])


def onward(name):
    """The call to action that closes a page. A page that isn't in NEXT gets none."""
    if name not in NEXT:
        return ""
    line, first, second = NEXT[name]
    return (f'<section class="onward"><p>{safe(line)}</p><nav aria-label="Where to go next"><a class="plaque lit" href="{first[0]}.html">{safe(first[1])}</a>'
            f'<a class="plaque" href="{second[0]}.html">{safe(second[1])}</a></nav></section>')


def money(cents):
    return f"${cents / 100:,.2f}"


def long_date(day):
    day = date.fromisoformat(day)
    return f"{day:%B} {day.day}, {day.year}"


def ready(item):
    return f'{"Ships by" if item["mailed"] else "Download link emailed by"} {long_date(item["ready_by"])}'


def offers(*ids):
    """Prices and buttons. shop.js shows them once api/checkout says the shop is open."""
    rows = "".join(
        f'<div class="offer" data-item="{i["id"]}" data-most="{i["most"]}"><h3>{safe(i["format"].split(", ")[-1].capitalize())}</h3><p class="cost">{money(i["price_cents"])}</p>'
        f'<p>{ready(i)}.</p><div class="row"><button class="plaque" type="button" aria-label="Pre-order {safe(i["name"])}, {safe(i["format"])}">Pre-order</button><span role="status"></span></div></div>'
        for i in for_sale() if i["id"] in ids)
    return f'<div class="offers" data-shop hidden>{rows}</div>' if rows else ""


def map_for_sale():
    """The map's own part of the books page. Left out until the map can be ordered."""
    if not offers("map"):
        return ""
    return ('<section class="volume print" id="map" data-shop hidden><div><img src="assets/img/map.webp" alt="Hand-drawn map of Eloquence, with its countries, seas and cities" width="1462" height="2200" loading="lazy"></div>'
            f'<div><h2>The map of Eloquence</h2><p>Every country, sea and city of the known world, from walled Utilta to the sealed south.</p>{offers("map")}</div></section>')


def map_link():
    return '<p data-shop hidden><a href="books.html#map">Pre-order this map</a></p>' if offers("map") else ""


def cart_rows():
    return "".join(f'''
<li data-item="{i["id"]}" data-cents="{i["price_cents"]}" data-most="{i["most"]}"{" data-mailed" if i["mailed"] else ""} hidden>
  <img src="assets/img/{i["picture"]}" alt="{"Cover of " if i["id"].startswith("book") else ""}{safe(i["name"])}" width="760" height="1147">
  <div><h2>{safe(i["name"])}</h2><p>{safe(i["format"])}</p><p class="ready">{ready(i)}</p></div><span class="line-cost"></span>
  <div class="each">{steps(i)}<button class="drop" type="button" aria-label="Remove {safe(i["name"])}, {safe(i["format"])}">Remove</button></div>
</li>''' for i in for_sale())


def steps(item):
    """The minus and plus buttons. An item sold one at a time, such as a download, has none."""
    if item["most"] == 1:
        return ""
    name = f'{safe(item["name"])}, {safe(item["format"])}'
    return (f'<button class="step" type="button" data-step="-1" aria-label="One fewer {name}">−</button><output aria-live="polite" aria-label="Copies"></output>'
            f'<button class="step" type="button" data-step="1" aria-label="One more {name}">+</button>')


def audio_answer():
    if all(item["mailed"] for item in for_sale()):
        return ""
    return ("<details><summary>How do I get an audiobook?</summary><div><p>We email a download link to the address you give when you pay. "
            "Nothing is mailed, so an order of audiobooks alone has no shipping charge.</p></div></details>")


def cancel_line():
    mail = safe(shop["contact_email"] or "")
    return f'Write to <a href="mailto:{mail}">{mail}</a> with the name on your order.' if mail else ""


def ship_where():
    return "To addresses in the United States." if shop["countries"] == ["US"] else "To these countries: " + ", ".join(shop["countries"]) + "."


# Every {{word}} in a page file is swapped for the HTML made above.
BLOCKS = {
    "party": party(),
    "question_list": question_list(),
    "feature": feature(),
    "contact": contact(),
    "home_state": home_state(),
    "designer": designer(),
    "theatre": theatre(),
    "gallery_row": gallery_row(),
    "character_stage": character_stage(),
    "character_roster": character_roster(),
    "house_list": house_list(),
    "faction_list": faction_list(),
    "map_lands": map_lands(),
    "land_index": land_index(),
    "land_links": land_links(),
    "land_list": land_list(),
    "glossary_list": glossary_list(),
    "seal_row": seal_row(),
    "offer_1": offers("book-1", "book-1-audio"),
    "offer_2": offers("book-2", "book-2-audio"),
    "map_for_sale": map_for_sale(),
    "map_link": map_link(),
    "audio_answer": audio_answer(),
    "cart_rows": cart_rows(),
    "shipping_cents": str(shop["shipping_cents"] or 0),
    "tax_note": " before tax" if shop["sales_tax"] else "",
    "cancel_line": cancel_line(),
    "ship_where": ship_where(),
    "books_call": "Pre-order the books" if shop["open"] else "See the books",
    "shots": shots(),
    "weapons": weapons(),
    "stones": stones(),
}


def page_body(name):
    body = (PAGES / f"{name}.html").read_text(encoding="utf-8")
    for word, block in BLOCKS.items():
        body = body.replace("{{" + word + "}}", block)
    return body + onward(name)


def path_of(name):
    """The part of the address after the domain: "/" for home, "/world/houses" for the houses."""
    return "/" + PATHS.get(name, name)


def page_address(name):
    """The full address of one page, with no index.html and no .html."""
    return ADDRESS + path_of(name)


def trail(name):
    """Tells search engines which page this one sits under, so a result can read "World > Houses"."""
    parts = path_of(name).strip("/").split("/")
    parent = next((page for page in MENU if path_of(page[0]) == "/" + parts[0]), None)
    here = next((page for page in MENU if page[0] == name), None)
    if len(parts) < 2 or not parent or not here:
        return ""
    steps = [("Shadows of Ascension", "index"), (parent[1], parent[0]), (here[1], name)]
    data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": label, "item": page_address(page)} for n, (label, page) in enumerate(steps, 1)]}
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>\n'


def finish(page):
    """The last step for every page: short links become full addresses.

    Links and files start with "/", which means "from the top of the site". Without it, a page
    inside /world would look for its pictures in /world/assets and find nothing.
    The style sheets and scripts also get a stamp made from their contents (?v=...). Browsers keep
    them for a year, and a changed file has a new stamp, so visitors never see an old one.
    """
    page = re.sub(r'(href=")([a-z0-9-]+)\.html(?=["#?])', lambda m: m[1] + path_of(m[2]), page)

    def stamp(m):
        file = m[1]
        if file.endswith((".css", ".js")):
            file += "?v=" + hashlib.sha256((SITE / file).read_bytes()).hexdigest()[:8]
        return "/" + file
    return re.sub(r'(?<=[="\'(])(assets/[^"\')\s]+)', stamp, page)


def check_links(finished):
    """Stop if a link leads to a page, or a spot on a page, that doesn't exist."""
    ids = {path_of(name): set(re.findall(r'\b(?:id|data-land)="([^"]+)"', page)) for name, page in finished.items()}
    for name, page in finished.items():
        for path, spot in re.findall(r'href="(/[^"#?]*|)(?:#([^"]*))?"', page):
            if path.startswith("/assets/"):
                if not (SITE / path[1:]).exists():
                    raise SystemExit(f"The {name} page asks for {path}, and there is no such file.")
            elif (path or path_of(name)) not in ids or (spot and spot not in ids[path or path_of(name)]):
                raise SystemExit(f"The {name} page links to {path}{'#' + spot if spot else ''}, and there is nothing there.")
        for file in re.findall(r'(?:src|data-film|data-small)="/(assets/[^"?]+)', page):
            if not (SITE / file).exists():
                raise SystemExit(f"The {name} page asks for {file}, and there is no such file.")
        for picture in re.findall(r"<img\b[^>]*>", page):
            if not re.search(r'\balt="[^"]', picture):
                raise SystemExit(f"A picture on the {name} page has no alt text: {picture[:120]}")


def full_page(name, title, description, body):
    links = "".join(
        f'<a href="{file}.html"{" aria-current=page" if file == name else ""}>{safe(label)}</a>'
        for file, label, *_ in MENU if label)
    layout = (PAGES / "_layout.html").read_text(encoding="utf-8")
    parts = {"title": safe(title), "description": safe(description), "share": f"{ADDRESS}/assets/img/share-{name}.jpg" if name in SHARE else f"{ADDRESS}/assets/img/share.jpg",
             "share_alt": safe(SHARE.get(name, "Shadows of Ascension, in gold letters over a moonlit ruined city")), "url": page_address(name), "links": links, "body": body, "name": name,
             "legal_links": "".join(f'<a href="{file}.html">{safe(label)}</a>' for file, label, *_ in LEGAL),
             "trail": trail(name), "newsletter_window": newsletter_window(), "newsletter_footer": newsletter_footer(), "designer": designer()}
    for word, value in parts.items():
        layout = layout.replace("{{" + word + "}}", value)
    return layout


if __name__ == "__main__":
    # Make every page first and save them after, so a mistake in one page can't leave the site half updated.
    finished = {name: full_page(name, title, description, page_body(name)) for name, label, title, description in MENU + LEGAL + ORDER_PAGES}
    finished = {name: finish(page) for name, page in finished.items()}
    check_links(finished)
    for name, page in finished.items():
        # /world/houses is saved as world/houses/index.html. Every web server shows a folder's index.html
        # without naming it, and that is what keeps the address clean.
        file = SITE / PATHS.get(name, name) / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(page, encoding="utf-8")
        print("built", file.relative_to(HERE))
    waiting = [item["id"] for item in shop["items"] if item not in for_sale()]
    if waiting:
        print("not for sale yet (shop.json needs a price, a date or how it is sent):", ", ".join(waiting))
    # sitemap.xml lists every page for search engines, and robots.txt tells them where that list is.
    rows = "".join(f"  <url><loc>{page_address(name)}</loc></url>\n" for name, *_ in MENU + LEGAL)
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n', encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ADDRESS}/sitemap.xml\n", encoding="utf-8")
