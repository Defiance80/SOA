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
    ("index", "", "Shadows of Ascension | A dark fantasy book series by Cory Austin",
     "Two brothers found asleep in a sealed tomb, and an empire built on a lie. Enter Eloquence, the world of the dark fantasy books by Cory Austin."),
    ("world", "The known world", "Map of Eloquence | Shadows of Ascension",
     "Explore the map of a dark fantasy world: Utilta, Uwell, Faint, Rindon, Damascus and the sealed south."),
    ("places", "Lands and cities", "Lands and cities of Eloquence | Shadows of Ascension",
     "Every country on the map of Eloquence, with its kingdoms, its cities and what is said of them."),
    ("characters", "Characters", "Characters | Shadows of Ascension, a dark fantasy book series",
     "Meet Aesir, Raijeen and the people around them in the dark fantasy books by Cory Austin."),
    ("houses", "Houses and factions", "Houses and factions | Shadows of Ascension",
     "The hawk, the bear, the lion, the cobra and the dragon, and the powers that move between them."),
    ("lore", "Lore", "Lore of Eloquence | Shadows of Ascension",
     "A short history of Eloquence and a glossary of its peoples, places and powers."),
    ("books", "The books", "Dark fantasy books by Cory Austin | Shadows of Ascension",
     "Genesis of Two Sons is the first dark fantasy book in the Shadows of Ascension series. Parasites & Prophecies is the second."),
]

# Pages people only reach while ordering: built like the rest, but kept out of the menu and the sitemap.
ORDER_PAGES = [
    ("cart", "", "Your cart | Shadows of Ascension", "Pre-order the Shadows of Ascension books."),
    ("thanks", "", "Your order | Shadows of Ascension", "Your Shadows of Ascension pre-order."),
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
places = load("places")        # every country, with its cities inside it
outlines = load("outlines")    # the shape of each country on the map picture
glossary = load("glossary")
factions = load("factions")
questions = load("questions")
media = load("media")
shop = load("shop")             # prices and the ship date. api/checkout.js reads the same file

# The six people offered on the home page, in this order. Any id from characters.json works.
PARTY = ["aesir", "raijeen", "naska", "askan", "madalene", "khataar"]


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
        if name not in names or not re.fullmatch(r"[MLAZ0-9 ]+", shape):
            raise SystemExit(f'"{name}" in outlines.json needs a country with that id in places.json, and a shape made of M, L, A, Z and numbers.')
    if not media["films"] and not media["scenes"]:
        raise SystemExit("media.json needs at least one film or scene for the home page.")
    known = {c["id"] for c in characters}
    for name in PARTY:
        if name not in known:
            raise SystemExit(f'PARTY in build.py lists "{name}", but characters.json has no such id.')
    pages = {f"{page[0]}.html" for page in MENU}
    for item in questions:
        if item["link"].split("#")[0] not in pages:
            raise SystemExit(f'"{item["link"]}" in questions.json is not a page of this site.')
    try:
        date.fromisoformat(shop["ship_by"])
    except (TypeError, ValueError):
        raise SystemExit('"ship_by" in shop.json must look like "2027-03-31": year, month, day.')
    ids = [book["id"] for book in shop["books"]]
    if len(set(ids)) != len(ids):
        raise SystemExit("Two books in shop.json share an id, so the cart could not tell them apart.")
    if not shop["countries"] or not all(re.fullmatch(r"[A-Z]{2}", code) for code in shop["countries"]):
        raise SystemExit('"countries" in shop.json needs at least one two-letter country code, such as "US".')
    prices = [(book["name"], book["price_cents"], 1) for book in shop["books"]] + [("shipping", shop["shipping_cents"], 0)]
    for name, cents, least in prices:
        if cents is not None and (type(cents) is not int or cents < least):
            raise SystemExit(f'The price of {name} in shop.json must be whole cents with no quotes or dot: $20.00 is 2000.')
    if type(shop["most_per_book"]) is not int or shop["most_per_book"] < 1:
        raise SystemExit('"most_per_book" in shop.json must be a whole number, 1 or more.')
    if shop["open"] and (shop["shipping_cents"] is None or not shop["contact_email"] or not for_sale()):
        raise SystemExit('shop.json says "open": true, but a book price, "shipping_cents" or "contact_email" is still empty.')
    terms = {entry["term"] for part in glossary for entry in part["entries"]}
    for group in factions:
        for name in group["items"]:
            if name not in terms:
                raise SystemExit(f'factions.json lists "{name}", but glossary.json has no entry with exactly that name.')


def for_sale():
    """Books with a price. One that has no price yet stays on the page without a button."""
    return [book for book in shop["books"] if book["price_cents"]]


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
<article class="person" id="{c["id"]}" tabindex="-1">
  <div class="portrait"><img src="assets/img/people/{c["id"]}.webp" alt="Portrait of {safe(c["name"])}"></div>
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
        f'<button type="button" role="tab" id="tab-{c["id"]}" aria-controls="who-{c["id"]}"><img src="assets/img/people/{c["id"]}.webp" alt="">'
        f'<span>{safe(c["name"].split()[0])}</span></button>' for c in chosen)
    panels = "".join(f'''
<article class="who" role="tabpanel" id="who-{c["id"]}" aria-labelledby="tab-{c["id"]}">
  <img class="figure" src="assets/img/people/{c["id"]}.webp" alt="Portrait of {safe(c["name"])}">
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


def theatre():
    """Films and pictures. The large ones only load when someone asks for them."""
    films = "".join(
        f'<li><button type="button" data-film="{f["id"]}" data-title="{safe(f["title"])}" data-text="{safe(f["text"])}">'
        f'<img src="assets/img/scenes/{f["id"]}-small.webp" alt="" width="480" height="270" loading="lazy"><span>{safe(f["title"])}</span></button></li>'
        for f in media["films"])
    scenes = "".join(
        f'<li><button type="button" data-scene="{s["id"]}" data-title="{safe(s["title"])}" data-alt="{safe(s["alt"])}">'
        f'<img src="assets/img/scenes/{s["id"]}-small.webp" alt="" width="480" height="270" loading="lazy"><span>{safe(s["title"])}</span></button></li>'
        for s in media["scenes"])
    # With no films in media.json, the player opens on the first scene and the Films column is left out.
    if media["films"]:
        first = media["films"][0]
        player = f'<video controls preload="none" playsinline poster="assets/img/scenes/{first["id"]}.webp" src="assets/film/{first["id"]}.mp4" aria-label="{safe(first["title"])}"></video><img alt="" hidden>'
        row = f'<section><h3>Films</h3><ul>{films}</ul></section>'
    else:
        first = media["scenes"][0]
        player = f'<video controls preload="none" playsinline hidden></video><img src="assets/img/scenes/{first["id"]}.webp" alt="{safe(first["alt"])}" loading="lazy">'
        row = ""
    return f'''
<div class="player framed">{player}</div>
<p class="now" aria-live="polite"><b>{safe(first["title"])}</b><span>{safe(first.get("text", ""))}</span></p>
<div class="reels">{row}<section>{"<h3>Scenes</h3>" if row else ""}<ul>{scenes}</ul></section></div>'''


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
    if "A" in shape:                                # the one round shape: the Sea of Souls
        left, top, right, bottom = 480, 1470, 896, 1710
    else:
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
    return "".join(f'<a href="houses.html#{h["id"]}"><img src="assets/img/seal-{h["id"]}.webp" alt="" width="520" height="520" loading="lazy"><span>{safe(h["name"][6:])}</span></a>' for h in houses)


def money(cents):
    return f"${cents / 100:,.2f}"


def long_date(day):
    day = date.fromisoformat(day)
    return f"{day:%B} {day.day}, {day.year}"


def offer(book_id):
    """The price and button on the books page. shop.js shows it once api/checkout says the shop is open."""
    book = next((b for b in for_sale() if b["id"] == book_id), None)
    if not book:
        return ""
    return (f'<div class="offer" data-book="{book["id"]}" data-most="{shop["most_per_book"]}" hidden><p class="cost">{money(book["price_cents"])}</p>'
            f'<p>Hardcover pre-order. Ships by {long_date(shop["ship_by"])}.</p>'
            f'<div class="row"><button class="plaque" type="button" aria-label="Pre-order {safe(book["name"])}">Pre-order</button><span role="status"></span></div></div>')


def cart_rows():
    return "".join(f'''
<li data-book="{b["id"]}" data-cents="{b["price_cents"]}" data-most="{shop["most_per_book"]}" hidden>
  <img src="assets/img/{b["id"]}.webp" alt="" width="760" height="1147">
  <div><h2>{safe(b["name"])}</h2><p>{safe(b["format"])}</p></div><span class="line-cost"></span>
  <div class="each"><button class="step" type="button" data-step="-1" aria-label="One fewer {safe(b["name"])}">−</button><output aria-live="polite" aria-label="Copies"></output><button class="step" type="button" data-step="1" aria-label="One more {safe(b["name"])}">+</button><button class="drop" type="button" aria-label="Remove {safe(b["name"])}">Remove</button></div>
</li>''' for b in for_sale())


def cancel_line():
    mail = safe(shop["contact_email"] or "")
    return f'Write to <a href="mailto:{mail}">{mail}</a> with the name on your order.' if mail else ""


def ship_where():
    return "To addresses in the United States." if shop["countries"] == ["US"] else "To these countries: " + ", ".join(shop["countries"]) + "."


# Every {{word}} in a page file is swapped for the HTML made above.
BLOCKS = {
    "party": party(),
    "question_list": question_list(),
    "theatre": theatre(),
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
    "offer_1": offer("book-1"),
    "offer_2": offer("book-2"),
    "cart_rows": cart_rows(),
    "shipping_cents": str(shop["shipping_cents"] or 0),
    "ship_by": long_date(shop["ship_by"]),
    "tax_note": " before tax" if shop["sales_tax"] else "",
    "cancel_line": cancel_line(),
    "ship_where": ship_where(),
    "books_call": "Pre-order the books" if shop["open"] else "See the books",
}


def page_body(name):
    body = (PAGES / f"{name}.html").read_text(encoding="utf-8")
    for word, block in BLOCKS.items():
        body = body.replace("{{" + word + "}}", block)
    return body


def page_address(name):
    """The full address of one page. The home page is the bare address, with no index.html."""
    return f"{ADDRESS}/" if name == "index" else f"{ADDRESS}/{name}.html"


def full_page(name, title, description, body):
    links = "".join(
        f'<a href="{file}.html"{" aria-current=page" if file == name else ""}>{safe(label)}</a>'
        for file, label, *_ in MENU if label)
    layout = (PAGES / "_layout.html").read_text(encoding="utf-8")
    parts = {"title": safe(title), "description": safe(description), "address": ADDRESS, "url": page_address(name), "links": links, "body": body, "name": name}
    for word, value in parts.items():
        layout = layout.replace("{{" + word + "}}", value)
    return layout


if __name__ == "__main__":
    # Make every page first and save them after, so a mistake in one page can't leave the site half updated.
    finished = {name: full_page(name, title, description, page_body(name)) for name, label, title, description in MENU + ORDER_PAGES}
    for name, page in finished.items():
        (SITE / f"{name}.html").write_text(page, encoding="utf-8")
        print("built", f"site/{name}.html")
    # sitemap.xml lists every page for search engines, and robots.txt tells them where that list is.
    rows = "".join(f"  <url><loc>{page_address(name)}</loc></url>\n" for name, *_ in MENU)
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n', encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ADDRESS}/sitemap.xml\n", encoding="utf-8")
