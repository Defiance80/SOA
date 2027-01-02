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

import blog
import listen    # the listening page has its own file, listen.py

HERE = Path(__file__).parent
CONTENT = HERE / "content"
PAGES = HERE / "pages"
SITE = HERE / "site"

# The site's own address. Search engines and shared links need it written out in full.
# Change it here when the site moves to a new domain, then run this file again.
ADDRESS = "https://www.shadowsascended.com"

# file name, menu label, browser title, description for Google and link previews
MENU = [
    ("index", "", "Shadows of Ascension by Cory Austin | Dark fantasy books",
     "The official site of Shadows of Ascension by Cory Austin, a dark fantasy book series. Two brothers wake in a sealed tomb, in an empire built on a lie."),
    ("world", "Map", "Fantasy map of Eloquence | Shadows of Ascension",
     "Explore an interactive fantasy map. Light up the kingdoms and empires of Eloquence, from walled Utilta to the buried cities of Uwell and the sealed south."),
    ("places", "Lands", "Lands and cities of Eloquence | Shadows of Ascension",
     "A guide to every country in the dark fantasy world of Eloquence: its kingdoms, its cities, who rules them, and what travelers say about the rest."),
    ("characters", "Characters", "Black anime-style fantasy characters | Shadows of Ascension",
     "Meet Black characters, women and men, drawn in a dark anime style: Aesir, Raijeen, Naska, Madalene, Kha’Taar and more from the dark fantasy books."),
    ("houses", "Houses", "Noble houses and factions | Shadows of Ascension",
     "Hawk, bear, lion, cobra, dragon. Meet the five great houses of a dark fantasy empire, the men and women who carry their names, and the factions between."),
    ("weapons", "Weapons", "Sci-fi fantasy weapons, laser swords | Shadows of Ascension",
     "Laser swords, plasma rifles and the blades Black fantasy heroes carry. See the weapons of Eloquence, and why nobody in this dark fantasy world fires bullets."),
    ("vehicles", "Vehicles", "Sci-fi fantasy airships and hover vehicles | Shadows of Ascension",
     "Hovering pacers, Terrocs, airships and huge Skyships. See how people travel, trade and go to war in the dark fantasy world of Shadows of Ascension."),
    ("bestiary", "Beasts", "Fantasy bestiary, the beasts of Eloquence | Shadows of Ascension",
     "Four wild beasts of a dark fantasy world: the Orgonusapes, the CattaRhines, the Falbears and the Leviathans. How big they are, and how people stay alive."),
    ("lore", "Lore", "Lore and history of Eloquence | Shadows of Ascension",
     "The Eliant Wars, the Black Queen, Orma and the Sleeping Gods: a short history of the Black fantasy world of Shadows of Ascension."),
    ("guide", "Guide", "World guide, index and glossary | Shadows of Ascension",
     "Look up anyone or anything in Shadows of Ascension: a searchable index of the characters, lands, peoples, faiths, wars and machines of this dark fantasy world."),
    ("gallery", "Gallery", "Black anime-style fantasy films | Shadows of Ascension",
     "Watch Khalderis: The Black Queen, Episode 1, and more short films with Black heroes in a dark anime style, from the dark fantasy books by Cory Austin."),
    ("books", "Books", "Shadows of Ascension books | Dark fantasy with Black heroes",
     "Start with Genesis of Two Sons, then Parasites & Prophecies. Two illustrated dark fantasy books by Cory Austin, with Black heroes and forgotten science."),
    ("blog", "Blog", "Anime-Style Characters, Heroes and Lore | Shadows of Ascension",
     "Stories about anime-style characters, the men and women of Eloquence, and the power of Orma, from the dark fantasy books by Cory Austin."),
]

# Pages people only reach while ordering: built like the rest, but kept out of the menu, the sitemap and search results.
ORDER_PAGES = [
    ("cart", "", "Your cart | Shadows of Ascension", "Pre-order the Shadows of Ascension books."),
    ("thanks", "", "Your order | Shadows of Ascension", "Your Shadows of Ascension pre-order."),
]

# What visitors see at an address that doesn't exist. Vercel looks for the file site/404.html by that exact name.
LOST = ("404", "", "Page not found | Shadows of Ascension", "There is no page at this address. Find your way back to the books, the characters and the map.")
HIDDEN = {page[0] for page in ORDER_PAGES} | {"404"}      # search engines are asked to leave these out

# Where each page lives on the site. In pages and content files, keep writing links the short way,
# such as houses.html#rolt: this list turns them into /world/houses#rolt when the site is built.
# A page that isn't listed lives at its own name. Never change an address once people have shared it,
# or, if you must, add the old one to "redirects" in the vercel.json at the top of the repository.
PATHS = {
    "index": "",
    "places": "world/lands", "houses": "world/houses", "weapons": "world/weapons", "vehicles": "world/vehicles", "bestiary": "world/bestiary", "lore": "world/lore", "faiths": "world/faiths", "guide": "world/guide",
    "listen": "books/listen", "genesis": "books/genesis-of-two-sons", "parasites": "books/parasites-and-prophecies",
    "film-khalderis": "gallery/khalderis-the-black-queen", "film-thought": "gallery/where-thought-becomes-reality", "film-silk-roads": "gallery/silk-roads-doused-by-flames", "film-whisper": "gallery/the-whisper-before-the-siege",
    "film-patience": "gallery/patience-chase", "film-crown": "gallery/the-crown-unmade-by-thunder", "thanks": "cart/thanks",
    "terms": "legal/terms", "privacy": "legal/privacy", "disclaimer": "legal/disclaimer", "copyright": "legal/copyright",
}
PATHS.update({post["id"]: blog.path(post) for post in blog.posts})

# What closes each page: a saying from the books, who said it, then two links (page, words on the button).
# Every saying is word for word from Genesis of Two Sons or Parasites & Prophecies. Keep it that way.
NEXT = {
    "world": ("Every road has a place where the city’s air ends and the world’s begins. Nobody remembers crossing it. Everybody remembers the smell.", "A drover of the southern road",
              ("places", "Read about every land"), ("characters", "Meet the characters")),
    "places": ("A border post is the last place a country admits that it ends.", "Zahra Vasari, Notes Toward an Honest Map",
               ("faiths", "See what each land believes"), ("houses", "See the houses")),
    "characters": ("Blood decides only who a soul begins its life beside; it has never once decided who that soul will die for.", "Ysolde Marran, Elder of the Eliant Enclave",
                   ("gallery", "Watch Episode 1"), ("books", "Get the Books")),
    "houses": ("Every alliance is a marriage, and every marriage contract has a clause about the children.", "Lord Cassian Rolt, on the Founders’ Compact",
               ("characters", "Meet the characters"), ("lore", "Read the history")),
    "weapons": ("Temper two blades in one fire; they will still take two different edges.", "Sefu Adaka, Cradle-Master of the Eliant Enclave",
                ("characters", "See who carries them"), ("vehicles", "See the vehicles")),
    "vehicles": ("A carriage at night is a confessional with wheels.", "Ezzar, keeper of the East Line",
                 ("gallery", "Watch Episode 1"), ("books", "Get the Books")),
    "bestiary": ("Off the path, the forest stops being a place and becomes an appetite.", "Cut into the leaning waystone at the forest’s edge",
                 ("vehicles", "See what flies above them"), ("places", "Read about every land")),
    "lore": ("Burn a library and you have only taught its readers to memorize.", "Abeni Rho, Lantern-Scribe of Profront",
             ("books", "Get the Books"), ("faiths", "Meet the faiths")),
    "faiths": ("Polk made his Apostles, and his Apostles made the world safe. No scripture says from what.", "Note in the margin of a Polkist primer, hand unknown",
               ("books", "Get the Books"), ("lore", "Read the history")),
    "guide": ("What a clerk never writes down, no one born after him can grieve.", "Pell Arro, copyist of the Chancery records",
              ("books", "Start with Book One"), ("faiths", "Meet the faiths")),
    "gallery": ("Watch where the lamp-glow slides away, and you will have found what the lamp has no name for.", "Hesper Ondo, Optics Master of the Utiltan Lyceum",
                ("books", "Get the Books"), ("characters", "Meet the characters")),
    "listen": ("A library is a city that agreed to remember.", "Catalogue of the Great Library of Khalderis",
               ("books", "Get the Books"), ("gallery", "Watch Episode 1")),
    "author": ("Plant a fig for your grandchildren, the terraces say. You will only ever sit in shade by the grace of whoever planted yours.", "Gardeners’ proverb of the western terraces",
               ("books", "Get the Books"), ("characters", "Meet the characters")),
    "genesis": ("A tomb shut from without keeps the living out. A tomb shut from within was keeping a promise.", "Archivist Temi Ossa, on a rubbing taken in the Nirarch",
                ("listen", "Hear scenes from Book One"), ("characters", "Meet the characters")),
    "parasites": ("Whatever you feed in the dark will learn your footsteps. Be careful what learns them.", "Nursery saying of the lower districts, Shadewalk",
                  ("genesis", "Start with Book One"), ("characters", "Meet the characters")),
    "film-khalderis": ("Kill the city and the library goes on agreeing, alone in the dark, with no one left to correct it.", "Catalogue of the Great Library of Khalderis",
                       ("genesis", "See the book it came from"), ("gallery", "See more films")),
    "film-thought": ("Lay the rope straight and you can see where it began. Gather it in your hand and every year is touching.", "Master Tavrel Ossane, to a nine-year-old Madalene",
                     ("parasites", "See the book it came from"), ("gallery", "See more films")),
    "film-silk-roads": ("A city that breathes only its own breath sickens on it.", "Old Eliant saying, carried out of Klemnar",
                        ("genesis", "See the book it came from"), ("gallery", "See more films")),
    "film-whisper": ("A city that hides its water hides its history in the same dark, and the dark keeps better books than any archive.", "Dorun Takai, last engineer of the Lower Waterworks",
                     ("genesis", "See the book it came from"), ("gallery", "See more films")),
    "film-patience": ("What walks north by daylight walks into the Book.", "Painted on the milestones of the old East Line",
                      ("parasites", "See the book it came from"), ("gallery", "See more films")),
    "film-crown": ("The brighter a crown is polished, the more it was polished to hide.", "Hadras Ulle, of the Solspire Scriptorium",
                   ("parasites", "See the book it came from"), ("gallery", "See more films")),
    "books": ("Every empire keeps two archives: the one it shows its children, and the one it shows no one.", "Carved above the Chancery’s lower stacks, Solspire",
              ("characters", "Meet the characters"), ("listen", "Hear scenes read aloud")),
    "blog": ("Up the hill they ask whose son you are. Down the hill they ask what you can carry.", "Saying of Utilta’s Lower City",
             ("characters", "Meet the characters"), ("books", "Get the Books")),
}

# The menu at the top: a heading, then the pages that drop down under it. No heading means a plain link.
# Every page in MENU has to be in one of these. MENU_NAMES gives a page a clearer name inside a list.
# ("places", ("world", "bestiary")) means Lands, with Map and Beasts on one small line beneath it,
# which keeps the lists short.
# A page that doesn't exist yet, such as a contact page, is skipped until it does.
TOP = [
    ("World", (("places", ("world", "bestiary")), "houses", "weapons", "vehicles")),
    ("", ("characters",)),
    ("Lore", ("lore", "faiths", "guide")),
    ("Books", (("books", ("genesis", "parasites")), "listen", "author")),
    ("Media", ("gallery", "blog")),
    ("", ("contact",)),
]
MENU_NAMES = {"lore": "History", "guide": "Glossary, A to Z", "books": "Both books", "genesis": "Book One", "parasites": "Book Two", "gallery": "Films and gallery"}

# The foot of every page has three short lists. Pages named in FOOT_BOOKS and FOOT_MORE go under those two headings.
# Every other page in the menu goes under "The world" by itself, along with the ones named in FOOT_WORLD.
FOOT_WORLD = ("faiths",)
FOOT_BOOKS = ("genesis", "parasites", "listen", "gallery")
FOOT_MORE = ("author", "blog", "contact")
# Pages that are not in MENU. The ones named in TOP still get their own link in the menu. Some are linked at the foot of every page,
# and the rest from the page they sit under: each film from the gallery, for example.
# For one that isn't in TOP, the menu marks the page it sits under instead, so a film marks Films and gallery.
MORE = [
    ("genesis", "Genesis of Two Sons", "Genesis of Two Sons, Book One | Shadows of Ascension",
     "Two boys are found asleep in a tomb sealed from the inside. Genesis of Two Sons is Book One of Shadows of Ascension, a dark fantasy by Cory Austin."),
    ("parasites", "Parasites & Prophecies", "Parasites & Prophecies, Book Two | Shadows of Ascension",
     "Parasites & Prophecies is Book Two of Shadows of Ascension by Cory Austin. Sky-ships, cold seas, wild beasts, and faiths far older than the empire’s."),
    ("film-khalderis", "Khalderis: The Black Queen", "Khalderis: The Black Queen, a dark fantasy short film",
     "Watch Khalderis: The Black Queen, an eight-minute dark fantasy horror film from the world of Shadows of Ascension by Cory Austin. Strong language."),
    ("film-thought", "Where Thought Becomes Reality", "Where Thought Becomes Reality, a fantasy short film",
     "Watch a two-minute dark fantasy film on the deck of an airship: Madalene, Aesir and Raijeen, from Shadows of Ascension by Cory Austin."),
    ("film-silk-roads", "Silk Roads Doused by Flames", "Silk Roads Doused by Flames, a fantasy lore short film",
     "Watch a one-minute dark fantasy film about Klemnar, the lost city of the Eliants, told by Aelayla. From Shadows of Ascension by Cory Austin."),
    ("film-whisper", "The Whisper Before the Siege", "The Whisper Before the Siege, a dark fantasy film",
     "Watch a one-minute dark anime fantasy film set in the buried kingdom of Uwell, with Aesir and Kha’Taar. From Shadows of Ascension by Cory Austin."),
    ("film-patience", "Patience Chase", "Patience Chase, a dark anime fantasy short film",
     "Watch a one-minute chase along the sea cliffs: an old rail engine, hovering mounts and laser fire. From Shadows of Ascension by Cory Austin."),
    ("film-crown", "The Crown Unmade By Thunder", "The Crown Unmade By Thunder, a fantasy film",
     "Watch a one-minute dark anime fantasy film with Aesir, his two short swords and the lightning in them. From Shadows of Ascension by Cory Austin."),
    ("listen", "Listen", "Hear scenes from the dark fantasy books | Shadows of Ascension",
     "Press play on scenes from Genesis of Two Sons, a dark fantasy audiobook sampler with the words lighting up as they are read."),
    ("faiths", "Faiths", "The faiths of Eloquence | Shadows of Ascension",
     "Polk, Volshe, the Veil and the Sleeping Gods: what the people of a Black fantasy world believe, how they bless each other, and what they won’t tell you."),
    ("author", "About the author", "Cory Austin, dark fantasy author | Shadows of Ascension",
     "Meet Cory Austin, music artist, magazine publisher and author of the Shadows of Ascension books, who began his Black fantasy world at eleven years old."),
    ("contact", "Contact", "Contact Cory Austin | Shadows of Ascension",
     "Write to Cory Austin, author of the Shadows of Ascension dark fantasy books, about the books, interviews, events, bookstores, film and rights."),
]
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
    "vehicles": "A hooded rider firing a red laser rifle from a hovering war-pacer, with the words Nothing here needs a road",
    "bestiary": "A Falbear, a huge winged beast with a hooked beak and shaggy fur, landing in a forest at sunset, with the Shadows of Ascension title in gold",
    "weapons": "Aesir, a Black swordsman in a torn red cape and black and gold armor, with the words Steel and light",
    "gallery": "Aesir with blue light in his palm beside Kha’Taar in gold and green armor, with the Shadows of Ascension title in gold",
    "books": "The covers of Genesis of Two Sons and Parasites & Prophecies side by side",
    "listen": "A gold play dial beside Naska, a Black woman with purple-threaded braids, and the words Hear the books",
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
other_houses = load("other_houses")     # the smaller houses, shown in one row under the five great ones
trees = load("trees")          # the longer history of each house and its family tree
faiths = load("faiths")        # what each people believes, for the page of faiths
beasts = load("beasts")        # the wild animals, for the Bestiary page
places = load("places")        # every country, with its cities inside it
outlines = load("outlines")    # the shape of each country on the map picture
glossary = load("glossary")
say = load("say")              # how the names are said, as Book One prints them. Capitals mark the loud part
factions = load("factions")
contact_form = load("contact")     # what a message can be about. api/contact.js reads the same file
settings = load("site")       # contact address, newsletter and designer
questions = load("questions")
media = load("media")
shop = load("shop")             # prices and the ship date. api/checkout.js reads the same file
answers = load("answers")      # the questions and answers near the foot of each page
armory = load("weapons")
start = load("start")          # the story in five short steps, on the home page
fleet = load("vehicles")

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
    "scenes/roads": "Golden threads of light branching across a city",
    "places/northsea": "A cold grey sea",
    "scenes/klemnar-after": "A city in ruins after a war",
    "scenes/khalderis": "The dead city of Khalderis",
}


# The kinds of line in a family tree, and what the key under the tree calls them.
TIES = {"blood": "Parent and child", "wed": "Married", "chosen": "Brought into the family", "distant": "Related, with names or steps missing", "sealed": "Sealed"}


def check_content():
    """Stop with a plain message if a content file has a slip in it.

    Text always goes through safe(), but an id, a picture name or a map position
    is written straight into the HTML. So those must be exactly what we expect:
    ids and picture names in small letters, digits and hyphens, positions as numbers.
    """
    towns = [town for land in places for town in land["places"]]
    for group in (characters, houses, other_houses, places, towns, media["films"], media["scenes"]):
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
    ids = [beast["id"] for beast in beasts["named"]]
    for beast in beasts["named"]:
        if not re.fullmatch(r"[a-z0-9-]+", beast["id"]) or ids.count(beast["id"]) > 1:
            raise SystemExit(f'beasts.json: "{beast["id"]}" must be used once, in small letters, digits and hyphens.')
        if not beast.get("alt", "").strip() or not beast.get("text") or not beast.get("facts"):
            raise SystemExit(f'{beast["name"]} in beasts.json needs "alt", "text" and "facts". The first fact is its size, which the guide shows.')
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
    check_trees()
    letter = settings["newsletter"]
    for link in (letter["action"], settings["designer_link"]):
        if link and not link.startswith("https://"):
            raise SystemExit(f'"{link}" in site.json must be a full address that starts with https://')
    for link in settings["profiles"]:
        if not link.startswith("https://"):
            raise SystemExit(f'"{link}" under "profiles" in site.json must be a full address that starts with https://')
    if letter["action"] and not settings["contact_email"]:
        raise SystemExit("site.json needs a contact_email before the newsletter can open.")
    known = {c["id"] for c in characters}
    for name in PARTY:
        if name not in known:
            raise SystemExit(f'PARTY in build.py lists "{name}", but characters.json has no such id.')
    pages = {f"{page[0]}.html" for page in MENU + MORE + LEGAL}
    for film in media["films"]:
        if f'{film["page"]}.html' not in pages:
            raise SystemExit(f'"{film["page"]}" is the page of {film["title"]} in media.json, and there is no such page.')
    for name in answers:
        if f"{name}.html" not in pages:
            raise SystemExit(f'answers.json has questions for "{name}", which is not a page of this site.')
    for item in questions:
        if item["link"].split("#")[0] not in pages:
            raise SystemExit(f'"{item["link"]}" in questions.json is not a page of this site.')
    for sold in filter(None, shop["book_patch"].values()):
        link, cents = sold["link"], sold["price_cents"]
        if type(cents) is not int or cents < 1:
            raise SystemExit(f'The price_cents of {link} in shop.json must be whole cents, so $69.99 is 6999.')
        if not re.fullmatch(r"https://thebp\.net/\d+", link):
            raise SystemExit(f'"{link}" under "book_patch" in shop.json must be a Book Patch link like https://thebp.net/439077')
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
    for c in characters:
        for key in ("stands", "fills"):
            number = c.get(key, 1 if key == "fills" else None)
            if isinstance(number, bool) or not isinstance(number, (int, float)) or not 0 < number < 1000:
                raise SystemExit(f'characters.json: "{key}" for {c["name"]} must be a number above 0, without quotes')


def check_trees():
    """Every house needs a tree, and every line in it has to start and end at somebody who is there."""
    seals = {house["id"] for house in houses + other_houses}
    if set(trees) != seals:
        raise SystemExit(f"trees.json and the two house files disagree about these houses: {', '.join(sorted(set(trees) ^ seals))}")
    faces = {person["id"] for person in characters}
    for house, tree in trees.items():
        ids = [p["id"] for p in tree["people"]]
        rows = {p["id"]: p["at"][-1] for p in tree["people"]}
        for p in tree["people"]:
            where = f'trees.json, {house}, "{p["id"]}"'
            if not re.fullmatch(r"[a-z0-9-]+", p["id"]) or ids.count(p["id"]) > 1:
                raise SystemExit(f"{where}: every id must be used once, in small letters, digits and hyphens.")
            if not all(type(n) in (int, float) and 0 <= n < 20 for n in p["at"]) or len(p["at"]) != 2:
                raise SystemExit(f'{where}: "at" needs two numbers, [how far right, how far down].')
            if "who" in p and p["who"] not in faces:
                raise SystemExit(f'{where}: characters.json has no "{p["who"]}".')
            if p.get("sealed") and "who" in p:
                raise SystemExit(f'{where}: a sealed person must not have "who", because that would show their name and picture.')
            if p.get("tie", "blood") not in TIES:
                raise SystemExit(f'{where}: "tie" must be one of {", ".join(TIES)}.')
            for other in [*p.get("from", []), *(p[key] for key in ("wed", "near") if key in p)]:
                if other not in ids:
                    raise SystemExit(f'{where} is tied to "{other}", who is not in that tree.')
            # Parents above their children also means nobody can end up as their own ancestor.
            if "from" in p and (not p["from"] or any(rows[parent] >= p["at"][1] for parent in p["from"])):
                raise SystemExit(f'{where}: "from" needs at least one parent, and every parent must stand on a higher row.')


def for_sale():
    """Items with a price, a promised date and a way to reach the buyer. The rest stay off the site until all three are set."""
    return [item for item in shop["items"] if item["price_cents"] and item["ready_by"] and item["mailed"] is not None]


check_content()
blog.check({page[0] for page in MENU + MORE + LEGAL + ORDER_PAGES + [LOST]})
homes = [PATHS.get(name, name) for name in [page[0] for page in MENU + MORE + LEGAL + ORDER_PAGES + [LOST]] + [post["id"] for post in blog.posts]]
if len(homes) != len(set(homes)):
    raise SystemExit(f"Two pages share the address {next(h for h in homes if homes.count(h) > 1)!r}, so one would replace the other. Check posts.json and PATHS.")
house_by_id = {house["id"]: house for house in houses}


def seal_of(house):
    """The round gold seal that sits on the top edge of a framed panel."""
    if not house:
        return ""
    return (f'<a class="seal" href="houses.html#{house["id"]}"><img src="assets/img/seal-{house["id"]}.webp" '
            f'alt="{safe(house["name"])}, {safe(house["beast"].lower())}" width="520" height="520"></a>')


def character_facts(c):
    """The facts under a character's story: one label and one answer each.

    Every answer comes from characters.json. "gift_kind" is the label for what the person
    can do: humans have a Skill, and everyone else has an Ability. A fact that is missing
    from the file (Remo and Kama have no "title") is simply left off the page.
    """
    rows = [("Age", "age"), ("Country of origin", "country"), ("Title", "title"),
            ("Allegiance", "allegiance"), (safe(c.get("gift_kind", "Skill")), "gift"), ("Carries", "carries"), ("Belief", "faith")]
    # A long answer, such as Ramstock's two abilities, gets the full width of the box instead of half.
    return "".join(f'<div{" class=whole-row" if len(c[key]) > 60 else ""}><dt>{label}</dt><dd>{safe(c[key])}</dd></div>' for label, key in rows if c.get(key))


def character_stage():
    out = []
    for n, c in enumerate(characters):
        # The first person is on screen at once, so those pictures load straight away. The others wait until they are near.
        when = 'loading="lazy"' if n else 'fetchpriority="high"'
        house = house_by_id.get(c["house"])
        house_row = f'<div><dt>House</dt><dd><a href="houses.html#{house["id"]}">{safe(house["name"][6:])}</a></dd></div>' if house else ""
        # A picture named ID-back.webp in the figures folder adds a button that turns the person around. "back" in characters.json describes it.
        behind = turn = ""
        if (SITE / f'assets/img/figures/{c["id"]}-back.webp').exists():
            behind = f'\n    <img class="rear" src="assets/img/figures/{c["id"]}-back.webp" alt="{safe(c["back"])}" height="1080" loading="lazy">'
            turn = '\n    <button class="nearer flip" type="button">See the back</button>'
        out.append(f'''
<article class="person" id="{c["id"]}" tabindex="-1" style="--light:{c["light"]}">
  <img class="place" src="assets/img/{c["backdrop"]}.webp" alt="{BACKDROPS[c["backdrop"]]}" {when}>
  <b class="ghost" aria-hidden="true">{safe(c["name"].split()[0])}</b>
  <div class="portrait"><img class="whole" src="assets/img/figures/{c["id"]}.webp" alt="{safe(c["alt"])}" height="1080" {when}>{behind}
    <img class="close" src="assets/img/people/{c["id"]}.webp" alt="{safe(c["name"])}, seen close up" loading="lazy">
    <button class="nearer" type="button">Look closer</button>{turn}</div>
  <div class="about framed">
    {seal_of(house)}
    <h2>{safe(c["name"])}</h2>{sound(c["name"])}
    <blockquote>“{safe(c["quote"])}”</blockquote>
    {paragraphs(c["bio"])}
    <dl>{house_row}{character_facts(c)}</dl>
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
    <blockquote>“{safe(c["quote"])}”</blockquote>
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
        return '<h2>Contact</h2><p>Write to us from the <a href="contact.html">contact page</a>.</p>'
    return f'<h2>Contact</h2><p>Write to <a href="mailto:{safe(mail)}">{safe(mail)}</a>, or use the <a href="contact.html">contact page</a>.</p>'


def home_state():
    state = settings["home_state"]
    return f"<h2>Which law applies</h2><p>These terms follow the laws of {safe(state)}, in the United States.</p>" if state else ""


def designer():
    name, link = safe(settings["designer"]), settings["designer_link"]
    return f'<a href="{safe(link)}">{name}</a>' if link else name


def cue(film):
    """A film's picture with a small play mark on it.

    It is a plain link to the film's own page. site.js catches the press and puts the player
    in its place, so nothing loads from Vimeo until someone asks for the film.
    """
    player = f'https://player.vimeo.com/video/{film["vimeo"]}' if film.get("vimeo") else f'assets/film/{film["id"]}.mp4'
    return (f'<a class="cue" href="{film["page"]}.html" data-player="{player}" data-title="{safe(film["title"])}" aria-label="Watch {safe(film["title"])}">'
            f'<img src="assets/img/scenes/{film["id"]}.webp" alt="{safe(film["alt"])}" width="1280" height="720"><i class="play" aria-hidden="true"></i></a>')


def watch(film):
    """The player itself, for the film's own page, where the film is what people came for.

    Google only lists a film when the player is there without a press. "dnt=1" asks Vimeo not to track anyone.
    """
    if not film.get("vimeo"):
        return f'<div class="player framed"><video controls playsinline src="assets/film/{film["id"]}.mp4" poster="assets/img/scenes/{film["id"]}.webp"></video></div>'
    link = f'https://player.vimeo.com/video/{film["vimeo"]}{"&" if "?" in film["vimeo"] else "?"}dnt=1&title=0&byline=0&portrait=0&color=d9b25e'
    # The plain link underneath is for anyone whose browser or network blocks the player.
    return (f'<div class="player framed"><iframe src="{safe(link)}" title="{safe(film["title"])}" width="1280" height="720" allow="fullscreen; picture-in-picture" allowfullscreen></iframe></div>'
            f'<a class="elsewhere" href="https://vimeo.com/{safe(film["vimeo"].replace("?h=", "/"))}">Watch on Vimeo</a>')


def film_on(name):
    """The film that belongs to a page, whatever order content/media.json lists them in."""
    for film in media["films"]:
        if film["page"] == name:
            return film
    raise SystemExit(f'media.json: no film has "page": "{name}", but that page needs one.')


def about_film(film):
    note = f' <i>{safe(film["note"])}</i>' if film.get("note") else ""
    return f'<b>{safe(film["title"])}</b><span>{safe(film["text"])}{note} <a href="{film["page"]}.html">More about this film</a></span>'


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


def cast(*ids):
    """A row of faces that lead to the characters page, for a book or a film."""
    chosen = [next(c for c in characters if c["id"] == name) for name in ids]
    return '<ul class="cast-row">' + "".join(
        f'<li><a href="characters.html#{c["id"]}"><img src="assets/img/people/{c["id"]}.webp" alt="{safe(c["alt"])}" loading="lazy"><b>{safe(c["name"])}</b><span>“{safe(c["quote"])}”</span></a></li>' for c in chosen) + "</ul>"


def scenes_to_hear():
    """The recordings from Book One, each with a line about it, as links to the listening page."""
    return "<ul>" + "".join(f'<li><a href="listen.html#{s["id"]}">{safe(s["title"])}</a>. {safe(s["intro"])}</li>' for s in listen.scenes()) + "</ul>"


def character_roster():
    items = [f'<li><a href="#{c["id"]}"><img src="assets/img/people/{c["id"]}-small.webp" alt="{safe(c["name"])}" loading="lazy"><span>{safe(c["name"].split()[0])}</span></a></li>'
             for c in characters]
    return "".join(items)


def stature(c):
    """How tall a character's picture should stand, and the picture's own width and height.

    "stands" in characters.json is the person's height in inches. A picture can be taller
    than the person in it (Askan's blade rises above his head), so "fills" says how much of
    the picture's height the person takes up. Both follow the character guide.
    """
    data = (SITE / f'assets/img/figures/{c["id"]}.webp').read_bytes()[:30]
    if data[12:16] == b"VP8X":
        w, t = (int.from_bytes(data[i:i + 3], "little") + 1 for i in (24, 27))
    elif data[12:16] == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        w, t = (bits & 0x3FFF) + 1, (bits >> 14 & 0x3FFF) + 1
    else:
        w, t = (int.from_bytes(data[i:i + 2], "little") & 0x3FFF for i in (26, 28))
    return c["stands"] / c.get("fills", 1), w, t


# Sizes in a family tree, in pixels: the space each person gets, and the round picture at the top of it.
TREE_STEP, TREE_DROP, TREE_FACE = 184, 226, 92
TREE_LEAD = 128      # the larger picture of someone marked "lead" in trees.json


def family_tree(house):
    """The window that opens when a house is pressed: its history, its tree, and a line about everybody in it.

    The people are ordinary HTML boxes, placed by their "at" in trees.json. The lines are one drawing behind them.
    """
    tree, people = trees[house["id"]], {p["id"]: p for p in trees[house["id"]]["people"]}
    left = min(p["at"][0] for p in people.values())
    # A tree six people wide stands a little closer together, so a computer shows all of it without sliding.
    step = 158 if max(p["at"][0] for p in people.values()) - left > 4 else TREE_STEP
    spot = {name: (round((p["at"][0] - left + .5) * step), round(p["at"][1] * TREE_DROP + TREE_FACE / 2)) for name, p in people.items()}
    wide = max(x for x, _ in spot.values()) + step // 2
    high = round(max(y for _, y in spot.values()) - TREE_FACE / 2 + TREE_DROP - 30)
    lines, used, boxes, rows = [], [], [], []

    def line(tie, path):
        lines.append(f'<path class="{tie}" d="{path}"/>')
        if tie not in used:
            used.append(tie)

    for name, p in people.items():
        x, y = spot[name]
        if "wed" in p or "near" in p:
            ox, oy = spot[p.get("wed") or p["near"]]
            line(p.get("tie", "wed") if "wed" in p else "distant", f"M{ox} {oy}H{x}")
        if "from" in p:
            above = [spot[other] for other in p["from"]]
            px, py = sum(a for a, _ in above) // len(above), above[0][1]
            turn = py + TREE_DROP - 70     # just above the next row down, so a line to a later row goes around the people between
            line(p.get("tie", "blood"), f"M{px} {py}V{turn}H{x}V{y}")
        person = next((c for c in characters if c["id"] == p.get("who")), None)
        title = person["name"] if person else p["name"]
        if person:
            face = f'<img src="assets/img/people/{person["id"]}-small.webp" alt="{safe(title)}" width="92" height="92" loading="lazy">'
        elif not p.get("sealed") and (SITE / f'assets/img/family/{house["id"]}-{name}.webp').exists():
            face = f'<img src="assets/img/family/{house["id"]}-{name}.webp" alt="{safe(title)}" width="92" height="92" loading="lazy">'
        else:
            face = f'<i class="{"wax" if p.get("sealed") else "blank"}" aria-hidden="true"></i>'
        inside = f'{face}<b>{safe(title)}</b><small>{safe(p["note"])}</small>'
        lead = p.get("lead") and "<img" in face      # an outline stays small until its picture exists
        size = TREE_LEAD if lead else TREE_FACE
        place = f'style="left:{x - step // 2}px;top:{y - size // 2}px{"" if step == TREE_STEP else f";width:{step}px"}"'
        boxes.append(f'<a class="soul{" lead" if lead else ""}" href="characters.html#{person["id"]}" {place}>{inside}</a>' if person else f'<div class="soul{" lead" if lead else ""}" {place}>{inside}</div>')
        rows.append(f'<div><dt>{safe(title)}</dt><dd>{safe(p["text"])}</dd></div>')
    key = "".join(f'<li><svg viewBox="0 0 44 10" aria-hidden="true"><path class="{tie}" d="M0 5H44"/></svg>{safe(TIES[tie])}</li>' for tie in TIES if tie in used)
    key = f'<ul class="key" aria-label="What the lines mean">{key}</ul>' if key else ""
    words = f'<blockquote>“{safe(tree["words"])}”<cite>{safe(tree["by"])}</cite></blockquote>' if tree.get("words") else ""
    return f'''
<dialog class="lineage" id="{house["id"]}-tree" aria-labelledby="{house["id"]}-name" style="--light:{house["light"]}">
  <button class="shut-tree" type="button">Close</button>
  <img class="coin" src="assets/img/seal-{house["id"]}.webp" alt="Gold seal of {safe(house["name"])}" width="520" height="520" loading="lazy">
  <h2 id="{house["id"]}-name">{safe(house["name"])}</h2>
  <div class="past">{paragraphs(tree["history"])}{words}</div>
  <h3>The family</h3>
  <p class="slide" hidden>Slide the tree sideways to see everyone.</p>
  <div class="branches" tabindex="0" role="group" aria-label="Family tree of {safe(house["name"])}"><div class="grown" style="width:{wide}px;height:{high}px"><svg width="{wide}" height="{high}" aria-hidden="true">{"".join(lines)}</svg>{"".join(boxes)}</div></div>
  {key}
  <dl class="souls">{"".join(rows)}</dl>
</dialog>'''


def tree_button(house, inside, kind):
    """Anything that opens a house's tree. It is a real link, so it can be shared and opens in a new tab too."""
    return f'<a class="{kind}" href="#{house["id"]}-tree" data-tree>{inside}</a>'


def house_list():
    out = []
    for h in houses:
        members = [(c, *stature(c)) for c in characters if c["house"] == h["id"]]
        order = h.get("lineup", [])     # who stands where, left to right, when the usual order makes weapons cross
        members.sort(key=lambda m: order.index(m[0]["id"]) if m[0]["id"] in order else len(order))
        most = max((tall for _, tall, _, _ in members), default=1)
        overlap = [0] + [.08] * (len(members) - 1)     # neighbours overlap a little, as in a group photo
        if order:
            overlap[1] = .02     # room for the bow between the first two
        row = sum(tall / most * w / t for _, tall, w, t in members) - sum(overlap)
        links = "".join(f'<a href="characters.html#{c["id"]}" style="--light:{c["light"]};--tall:{tall / most:.3f};--shape:{w}/{t};--over:{over}"><img src="assets/img/figures/{c["id"]}.webp" alt="{safe(c["name"])}, full figure" width="{w}" height="{t}" loading="lazy"><span>{safe(c["name"].split()[0])}</span></a>' for (c, tall, w, t), over in zip(members, overlap))
        words = f'<blockquote>“{safe(h["words"])}”<cite>{safe(h["by"])}</cite></blockquote>' if h["words"] else ""
        out.append(f'''
<section class="house" id="{h["id"]}" style="--light:{h["light"]}">
  {tree_button(h, f'<img class="coin" src="assets/img/seal-{h["id"]}.webp" alt="{safe(h["name"])}, {safe(h["beast"].lower())}: open the family tree" width="520" height="520">', "crest")}
  <div><h2>{safe(h["name"])}</h2><p class="line">{safe(h["beast"])}. Seat: {safe(h["seat"])}.</p>{paragraphs(h["text"])}<p>{tree_button(h, "History and family tree", "plaque")}</p></div>
  <div class="kin">{words}</div>
  <div class="members" style="--row:{row:.3f}">{links}</div>
</section>''')
    return "".join(out)


def other_house_list(beyond=False):
    """The smaller houses. Same kind of seal as the great houses, but no figures, so they share one row.
    Houses marked "beyond" in the JSON come from outside Quandrum and get a row of their own."""
    out = []
    for h in other_houses:
        if h.get("beyond", False) != beyond:
            continue
        words = f'<blockquote>“{safe(h["words"])}”<cite>{safe(h["by"])}</cite></blockquote>' if h["words"] else ""
        out.append(f'''
<section id="{h["id"]}" style="--light:{h["light"]}">
  {tree_button(h, f'<img class="coin" src="assets/img/seal-{h["id"]}.webp" alt="{safe(h["name"])}, {safe(h["mark"].lower())}: open the family tree" width="520" height="520" loading="lazy">', "crest")}
  <h3>{safe(h["name"])}</h3><p class="line">{safe(h["mark"])}</p>{paragraphs(h["text"])}{words}<p>{tree_button(h, "History and family tree", "go")}</p>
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
    """The names under a country, capital first, without the landmarks."""
    towns = [town for town in land["places"] if town.get("tag") != "Landmark"]
    return ", ".join(town["name"] for town in sorted(towns, key=lambda town: town.get("tag") != "Capital"))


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
    """The list beside the map. Each country is a <details> element: its name is the <summary>, and a click opens the rest.

    The browser does the opening and closing by itself, so the list works even without JavaScript.
    """
    rows = []
    for p in places:
        power = f'<i>{safe(p["power"])}</i>' if p["power"] else ""
        towns = "".join(f'<li><a href="places.html#{t["id"]}">{safe(t["name"])}</a>{badge(t)}</li>' for t in p["places"])
        towns = f"<ul>{towns}</ul>" if towns else ""
        show = f'<a class="show" href="#{p["id"]}">Show it on the map</a>' if p["id"] in outlines else ""
        rows.append(f'''
<details data-for="{p["id"]}"><summary><span><b>{safe(p["name"])}</b>{power}</span></summary>
<div>{paragraphs(p["text"][:1])}{towns}<p class="ways"><a href="places.html#{p["id"]}">Read its lore</a>{show}</p></div></details>''')
    return "".join(rows)


def host():
    """Aelayla, who presents the list. Her picture appears by itself once the file is in the figures folder."""
    name = "assets/img/figures/aelayla-welcome.webp"
    if not (SITE / name).exists():
        return ""
    return f'<img src="{name}" alt="Aelayla, a Black woman in a flowing midnight gown of stars, holding out one hand toward the list of countries" width="840" height="1046">'


def map_piece(land):
    """A cut of the map around one country, with everything else in shadow."""
    shape = outlines[land["id"]]
    numbers = [int(n) for n in re.findall(r"\d+", shape)]
    left, right, top, bottom = min(numbers[::2]), max(numbers[::2]), min(numbers[1::2]), max(numbers[1::2])
    left, top, right, bottom = max(0, left - 40), max(0, top - 40), min(1462, right + 40), min(2200, bottom + 40)
    return (f'<a class="piece" href="world.html#{land["id"]}"><svg viewBox="{left} {top} {right - left} {bottom - top}" role="img" aria-label="{safe(land["name"])} on the map">'
            f'<image href="assets/img/map.webp" width="1462" height="2200"/><path class="dusk" d="M0 0H1462V2200H0Z{shape}"/><path class="edge" d="{shape}"/></svg>'
            f'<span>Find it on the map</span></a>')


def badge(town):
    """The small word beside a city's name, such as Capital or Landmark."""
    return f' <small>{safe(town["tag"])}</small>' if town.get("tag") else ""


def land_picture(item, size):
    if not item["image"]:
        return ""
    return f'<img src="assets/img/places/{item["image"]}.webp" alt="{safe(item["alt"])}" loading="lazy" class="{size}">'


# What a visitor is told about a country, by its "source" in places.json: "map" adds a note, and "book" and "author" add nothing.
NOTES = {
    "map": '<p class="note">This much is written on the map.</p>',
}


def land_list():
    """The Lands and cities page. Every country and every city gets an id, so a link can lead straight to it."""
    out = []
    for p in places:
        # A land that is not on the map shows its picture where the piece of map would be.
        mapped = p["id"] in outlines
        picture = land_picture(p, "wide")
        power = f'<p class="line">{safe(p["power"])}</p>' if p["power"] else ""
        note = NOTES.get(p["source"], "")
        towns = "".join(f'<article class="town" id="{t["id"]}">{land_picture(t, "small")}<div><h3>{safe(t["name"])}{badge(t)}</h3><p>{safe(t["text"])}</p></div></article>' for t in p["places"] if t["text"])
        # A city with no text yet is only a name on the map. Those share one line, and each keeps its id so links still work.
        unwritten = ", ".join(f'<b id="{t["id"]}">{safe(t["name"])}</b>' for t in p["places"] if not t["text"])
        towns += f'<p class="unwritten">Also drawn on the map: {unwritten}.</p>' if unwritten else ""
        out.append(f'''
<section class="land{"" if mapped else " unmapped"}" id="{p["id"]}">
  <div class="chart">{map_piece(p) if mapped else picture}</div>
  <div><h2>{safe(p["name"])}</h2>{power}{paragraphs(p["text"])}{note}{picture if mapped else ""}{towns}</div>
</section>''')
    return "".join(out)


def land_links():
    return "".join(f'<a href="#{p["id"]}">{safe(p["name"])}</a>' for p in places)


def faith_links():
    return "".join(f'<a href="#{f["id"]}">{safe(f["short"])}</a>' for f in faiths)


def faith_list():
    """The faiths page: each belief as the people who hold it tell it, a line from the books, and a question to go in with.

    "verse" in faiths.json is a rhyme, one line of it to each entry. It is used in place of "quote".
    """
    out = []
    for f in faiths:
        words = "<br>".join(safe(line) for line in f["verse"]) if "verse" in f else f"“{safe(f['quote'])}”"
        out.append(f'''
<section class="land unmapped faith" id="{f["id"]}">
  <div class="chart"><img src="{f["image"]}" alt="{safe(f["alt"])}" loading="lazy" class="wide"></div>
  <div><p class="tag">{safe(f["tag"])}</p><h2>{safe(f["name"])}</h2>{paragraphs(f["text"])}<blockquote>{words}<cite>{safe(f["by"])}</cite></blockquote>
    <p class="wonder"><b>Ask them:</b> {safe(f["ask"])}</p></div>
</section>''')
    return "".join(out)


def beast_links():
    return "".join(f'<a href="#{b["id"]}">{safe(b["name"])}</a>' for b in beasts["named"])


def beast_list():
    """The Bestiary: one large scene to each animal, then what is known about it.

    The picture is site/assets/img/beasts/ID.webp, 1920 by 1080. A beast with no picture yet shows its words alone.
    "facts" are the short rows under the words, and "quote" can be left out.
    """
    out = []
    for b in beasts["named"]:
        picture = f'assets/img/beasts/{b["id"]}.webp'
        scene = f'<img src="{picture}" alt="{safe(b["alt"])}" width="1920" height="1080" loading="lazy">' if (SITE / picture).exists() else ""
        rows = "".join(f"<div><dt>{safe(label)}</dt><dd>{safe(answer)}</dd></div>" for label, answer in b["facts"])
        quote = f'<blockquote>“{safe(b["quote"])}”<cite>{safe(b["by"])}</cite></blockquote>' if "quote" in b else ""
        out.append(f'''
<section class="beast" id="{b["id"]}">
  {scene}
  <div class="wrap"><div><p class="tag">{safe(b["tag"])}</p><h2>{safe(b["name"])}</h2>{paragraphs(b["text"])}</div>
    <div><dl>{rows}</dl>{quote}</div></div>
</section>''')
    return "".join(out)


def beast_sightings():
    return "".join(f'<div><h3>{safe(s["name"])}</h3><p>{safe(s["text"])}</p></div>' for s in beasts["seen"])


def story_steps():
    """Home page: what the whole story is about, in five short steps."""
    return "".join(f'<li><h3>{safe(s["head"])}</h3><p>{safe(s["text"])}</p><a class="go" href="{s["link"]}">{safe(s["label"])}</a></li>' for s in start)


def guide_entries():
    """Everything the site knows, as (kind, name, one short text, link).

    Nothing is typed twice. The people come from characters.json, the lands from places.json and so on,
    so a change in any of those files shows up here the next time the site is built.
    """
    rows = [("People", c["name"], c["line"] + ". " + c["bio"][0], f'characters.html#{c["id"]}') for c in characters]
    rows += [("Houses", h["name"], h["text"][0], f'houses.html#{h["id"]}') for h in houses + other_houses]
    for land in places:
        rows.append(("Places", land["name"], land["text"][0], f'places.html#{land["id"]}'))
        rows += [("Places", t["name"], (f'{t["tag"]}, {land["name"]}. ' if t.get("tag") else f'{land["name"]}. ') + (t["text"] or "Find it on the map."), f'places.html#{t["id"]}') for t in land["places"]]
    rows += [("Weapons", w["name"], w["text"], f'weapons.html#{w["id"]}') for w in armory["own"] + armory["blades"] + armory["guns"]]
    rows += [("Vehicles", v["name"], v["text"], f'vehicles.html#{v["id"]}') for f in fleet for v in f["items"]]
    rows += [("Beasts", b["name"], f'{b["facts"][0][1]}. {b["text"][0]}', f'bestiary.html#{b["id"]}') for b in beasts["named"]]
    # A word that already has its own place on the site is listed once, with the link.
    taken = {plain(name) for _, name, _, _ in rows}
    for part in glossary:
        rows += [(KINDS[part["heading"]], tidy(e["term"]), e["text"], "") for e in part["entries"] if plain(tidy(e["term"])) not in taken]
    return sorted(rows, key=lambda row: plain(row[1]))


# The glossary's headings, in one word each, for the buttons on the guide.
KINDS = {"The World and Its Sky": "Sky and time", "Lands and Cities": "Places", "Peoples, Faiths and Old Stories": "Peoples and faiths",
         "The Empire’s Machinery": "Powers that be", "Powers, Metals and Devices": "Stones and devices"}


# Every name that has a sound, by the full name used in the guide and on the characters page.
SOUNDS = {name: s["say"] for s in say for name in s["files"]}


def sound(name):
    """A small line under a name that says how to say it. Nothing for the names the books give no sound for."""
    return f'<span class="said">Say it {safe(SOUNDS[name])}</span>' if name in SOUNDS else ""


def say_names():
    """The row of names and sounds at the top of the guide."""
    return "".join(f'<div><dt><a href="{s["link"]}">{safe(s["name"])}</a></dt><dd>{safe(s["say"])}</dd></div>' for s in say)


def plain(name):
    """A name for sorting: small letters, no leading "The" or "House"."""
    return re.sub(r"^(the|house) ", "", name.lower())


def guide():
    rows, parts = guide_entries(), {}
    for row in rows:
        parts.setdefault(plain(row[1])[0].upper(), []).append(row)
    letters = "".join(f'<a href="#letter-{letter.lower()}">{letter}</a>' for letter in parts)
    kinds = "".join(f'<button type="button" data-kind="{safe(kind)}" aria-pressed="false">{safe(kind)}</button>' for kind in ["People", "Houses", "Places", *[k for k in KINDS.values() if k != "Places"], "Weapons", "Vehicles", "Beasts"])
    body = ""
    for letter, group in parts.items():
        entries = "".join(
            f'<div class="entry" data-kind="{safe(kind)}"><dt>{f"""<a href="{link}">{safe(name)}</a>""" if link else safe(name)} <small>{safe(kind)}</small>{sound(name)}</dt><dd>{safe(text)}</dd></div>' for kind, name, text, link in group)
        body += f'<section class="part" id="letter-{letter.lower()}"><h2>{letter}</h2><dl>{entries}</dl></section>'
    return (f'<div class="find"><label for="find">Search {len(rows)} entries</label><input id="find" type="search" placeholder="Orma, Volshe, Naska" autocomplete="off">'
            f'<div class="kinds" role="group" aria-label="Show only">{kinds}</div><p id="found" role="status"></p><nav class="letters" aria-label="Jump to a letter">{letters}</nav></div><div class="book">{body}</div>')


def seal_row():
    return "".join(f'<a href="houses.html#{h["id"]}"><img src="assets/img/seal-{h["id"]}.webp" alt="Gold seal of {safe(h["name"])}: {safe(h["beast"].lower())}" width="520" height="520" loading="lazy"><span>{safe(h["name"][6:])}</span></a>' for h in houses)


def shots():
    """The five things a visitor can send at the force field. site.js draws what happens."""
    return "".join(f'<button type="button" data-shot="{s["id"]}" data-end="{s["end"].lower()}"><b>{safe(s["name"])}</b><i>{safe(s["end"])}</i><span>{safe(s["text"])}</span></button>' for s in armory["shots"])


def tech_picture(item):
    """The cutout of a weapon or a vehicle. Nothing at all until the picture exists."""
    if not item["image"]:
        return ""
    return f'<img src="assets/img/tech/{item["image"]}.webp" alt="{safe(item["alt"])}" width="{item["size"][0]}" height="{item["size"][1]}" loading="lazy">'


def rack(items):
    """Weapons shown large, one to a row."""
    return "".join(
        f'<article style="--light:{w["light"]}" id="{w["id"]}"><i class="wheel" aria-hidden="true"></i>{tech_picture(w)}'
        f'<div><p class="tag">{safe(w["tag"])}</p><h3>{safe(w["name"])}</h3><p>{safe(w["text"])}</p></div></article>' for w in items)


def card(item, more=""):
    """A weapon or a vehicle shown small, several to a row."""
    return (f'<li style="--light:{item["light"]}" id="{item["id"]}"><div class="pic"><i class="wheel" aria-hidden="true"></i>{tech_picture(item)}</div>'
            f'<p class="tag">{safe(item["tag"])}</p><h3>{safe(item["name"])}</h3><p>{safe(item["text"])}</p>{more}</li>')


def own_weapons():
    return "".join(card(w, f'<p><a class="go" href="characters.html#{w["who"]}">Meet {safe(w["tag"])}</a></p>') for w in armory["own"])


def fleet_list():
    """Every family of vehicle, each with its own heading to link to."""
    return "".join(
        f'<section class="fleet" id="{f["id"]}"><div class="title"><p class="label">{safe(f["line"])}</p><h2>{safe(f["name"])}</h2><p>{safe(f["text"])}</p></div>'
        f'<ul class="cards">{"".join(card(v) for v in f["items"])}</ul></section>' for f in fleet)


def flight():
    """The large painted scenes at the top of the Vehicles page, one vehicle to a scene, from the road up.

    In vehicles.json "up" says how high each one flies, from 0 (the road) to 100, and "height" says it in words.
    "line" is the one sentence shown, and "scene" describes the painting, which is site/assets/img/sky/ID.webp.
    """
    every = sorted((v for f in fleet for v in f["items"]), key=lambda v: v["up"])
    scenes = "".join(
        f'<li id="fly-{v["id"]}" data-up="{v["up"]}" style="--light:{v["light"]}"><img class="air" src="assets/img/sky/{v["id"]}.webp" alt="{safe(v["scene"])}" width="1600" height="900" loading="lazy">'
        f'<div class="craft">{tech_picture(v)}</div>'
        f'<div class="says"><p class="tag">{safe(v["height"])}</p><h3>{safe(v["name"])}</h3><p>{safe(v["line"])}</p><a class="go" href="#{v["id"]}">Read about it</a></div></li>' for v in every)
    row = "".join(f'<a href="#fly-{v["id"]}">{tech_picture(v)}<span>{safe(v["name"])}</span></a>' for v in every)
    return (f'<div class="flight"><ol class="scenes" tabindex="0" aria-label="Vehicles, from the road to the edge of the sky">{scenes}</ol>'
            f'<div class="gauge" aria-hidden="true"><i></i><b>Sky</b><b>Road</b></div>'
            f'<button class="turn back" type="button" aria-label="Lower" hidden></button><button class="turn on" type="button" aria-label="Higher" hidden></button></div>'
            f'<nav class="hangar" aria-label="Choose a vehicle">{row}</nav>')


def stones():
    return "".join(f'<li style="--light:{s["light"]}"><img src="assets/img/tech/stone-{s["id"]}.webp" alt="{safe(s["alt"])}" width="700" height="700" loading="lazy"><h3>{safe(s["name"])}</h3><p>{safe(s["text"])}</p></li>' for s in armory["stones"])


def onward(name):
    """The call to action that closes a page. A page that isn't in NEXT gets none."""
    if name not in NEXT:
        return ""
    line, by, first, second = NEXT[name]
    return (f'<section class="onward"><blockquote>“{safe(line)}”<cite>{safe(by)}</cite></blockquote>'
            f'<nav aria-label="Where to go next"><a class="plaque lit" href="{first[0]}.html">{safe(first[1])}</a>'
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


def hardcover(book):
    """The Book Patch prints, sells and mails the hardcovers. The price in shop.json must match the one on their page."""
    sold = shop["book_patch"][book]
    if not sold:
        return ""
    return (f'<div class="offers"><div><h3>Hardcover, {money(sold["price_cents"])}</h3><p>Sold and shipped by The Book Patch, which prints the book.</p>'
            f'<p><a class="plaque lit" href="{sold["link"]}">Buy the hardcover</a></p></div></div>')


def buy_now():
    """The two buy buttons at the top of the books page, so "Get the Books" opens on a way to get them."""
    sold = [(name, shop["book_patch"][book]) for book, name in (("book-1", "Book One"), ("book-2", "Book Two")) if shop["book_patch"][book]]
    return f'<p class="buy">{"".join(f"""<a class="plaque lit" href="{b["link"]}">Buy {name}, {money(b["price_cents"])}</a>""" for name, b in sold)}</p>' if sold else ""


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


def with_links(text):
    """answers.json is plain text, and a link in it is written [like this](books.html)."""
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', safe(text))


def without_links(text):
    return re.sub(r"\[([^\]]+)\]\([^)\s]+\)", r"\1", text)


def page_answers(name):
    """The questions people ask about a page. A page that isn't in answers.json gets none."""
    if name not in answers:
        return ""
    rows = "".join(f'<details><summary><h3>{safe(a["q"])}</h3></summary><div><p>{with_links(a["a"])}</p></div></details>' for a in answers[name])
    return f'<section class="asks" id="questions"><div class="title"><h2>Good questions</h2></div><div class="answers">{rows}</div></section>'


# Every {{word}} in a page file is swapped for the HTML made above.
BLOCKS = {
    "party": party(),
    "question_list": question_list(),
    "feature": feature(),
    "contact": contact(),
    "contact_topics": "".join(f"<option>{safe(topic)}</option>" for topic in contact_form["topics"]),
    "home_state": home_state(),
    "designer": designer(),
    "theatre": theatre(),
    "watch_khalderis": watch(film_on("film-khalderis")),
    "watch_thought": watch(film_on("film-thought")),
    "watch_silk_roads": watch(film_on("film-silk-roads")),
    "watch_whisper": watch(film_on("film-whisper")),
    "watch_patience": watch(film_on("film-patience")),
    "watch_crown": watch(film_on("film-crown")),
    "cast_khalderis": cast("aesir", "khataar"),
    "cast_silk_roads": cast("aelayla"),
    "cast_whisper": cast("aesir", "khataar"),
    "cast_patience": cast("aesir", "raijeen", "remo", "kama"),
    "cast_crown": cast("aesir"),
    "cast_thought": cast("madalene", "aesir", "raijeen"),
    "scenes_to_hear": scenes_to_hear(),
    "gallery_row": gallery_row(),
    "character_stage": character_stage(),
    "character_roster": character_roster(),
    "house_list": house_list(),
    "other_house_list": other_house_list(),
    "far_house_list": other_house_list(beyond=True),
    "family_trees": "".join(family_tree(h) for h in houses + other_houses),
    "faction_list": faction_list(),
    "map_lands": map_lands(),
    "land_index": land_index(),
    "host": host(),
    "land_links": land_links(),
    "land_list": land_list(),
    "faith_links": faith_links(),
    "faith_list": faith_list(),
    "guide": guide(),
    "say_names": say_names(),
    "story_steps": story_steps(),
    "seal_row": seal_row(),
    "buy_now": buy_now(),
    "offer_1": hardcover("book-1") + offers("book-1-audio"),
    "offer_2": hardcover("book-2") + offers("book-2-audio"),
    "map_for_sale": map_for_sale(),
    "map_link": map_link(),
    "audio_answer": audio_answer(),
    "cart_rows": cart_rows(),
    "shipping_cents": str(shop["shipping_cents"] or 0),
    "tax_note": " before tax" if shop["sales_tax"] else "",
    "cancel_line": cancel_line(),
    "ship_where": ship_where(),
    "books_call": "Get the Books",
    "shots": shots(),
    "own_weapons": own_weapons(),
    "blades": rack(armory["blades"]),
    "guns": rack(armory["guns"]),
    "beast_links": beast_links(),
    "beast_list": beast_list(),
    "beast_sightings": beast_sightings(),
    "fleet": fleet_list(),
    "flight": flight(),
    "stones": stones(),
    "post_list": blog.post_list(),
    "listen_stage": listen.listen_stage(),
    "listen_list": listen.listen_list(),
}


def page_body(name):
    body = (PAGES / f"{name}.html").read_text(encoding="utf-8")
    for word, block in BLOCKS.items():
        body = body.replace("{{" + word + "}}", block)
    return body + page_answers(name) + onward(name)


def path_of(name):
    """The part of the address after the domain: "/" for home, "/world/houses" for the houses."""
    return "/" + PATHS.get(name, name)


def page_address(name):
    """The full address of one page, with no index.html and no .html."""
    return ADDRESS + path_of(name)


def steps_to(name):
    """The pages between home and this one, as (label, page). Home itself has none.

    /world/houses gives Home, The world, Houses. The last step is the page you are on.
    """
    post = next((post for post in blog.posts if post["id"] == name), None)
    if post:
        return blog.trail(post)
    here = next((page for page in MENU + MORE + LEGAL if page[0] == name), None)
    if not here or name == "index":
        return []
    first = path_of(name).strip("/").split("/")[0]
    parent = next((page[0] for page in MENU if path_of(page[0]) == "/" + first and page[0] != name), None)
    steps = [("Home", "index")]
    if parent:
        steps.append((TRAIL_NAMES.get(parent, parent.capitalize()), parent))
    return steps + [(TRAIL_NAMES.get(name, here[1]), name)]


# The menu says "Map" to save room. In a trail, the same page reads better as the world it shows.
TRAIL_NAMES = {"world": "The world"}


def crumbs(steps):
    """Breadcrumbs: the small trail near the top of a page that shows where you are, and the way back up."""
    if not steps:
        return ""
    links = "".join(f'<li><a href="{page}.html">{safe(label)}</a></li>' for label, page in steps[:-1])
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{links}<li aria-current="page">{safe(steps[-1][0])}</li></ol></nav>\n'


CORY = {"@type": "Person", "@id": ADDRESS + "/author#cory-austin", "name": "Cory Austin", "url": ADDRESS + "/author", "image": ADDRESS + "/assets/img/cory-austin.webp"}
if settings["profiles"]:      # Cory's own pages elsewhere, such as Goodreads. They tell search engines this is the same person.
    CORY["sameAs"] = settings["profiles"]
SERIES = {"@type": "BookSeries", "@id": ADDRESS + "/books#series", "name": "Shadows of Ascension", "alternateName": "Shadows of Ascension by Cory Austin", "genre": ["Dark fantasy", "Science fantasy"], "url": ADDRESS + "/books", "author": CORY}
KIND_OF_PAGE = {"characters": "CollectionPage", "places": "CollectionPage", "houses": "CollectionPage", "weapons": "CollectionPage",
                "vehicles": "CollectionPage", "bestiary": "CollectionPage", "faiths": "CollectionPage", "guide": "CollectionPage", "gallery": "CollectionPage", "books": "CollectionPage", "author": "ProfilePage", "contact": "ContactPage"}


# The two books as search engines should know them: place in the series, title, cover, page, and ISBN once there is one.
VOLUMES = {"genesis": (1, "Genesis of Two Sons", "book-1", "979-8-9009447-2-2"), "parasites": (2, "Parasites & Prophecies", "book-2", "979-8-9009447-8-4")}


def book(name):
    place, title, picture, isbn = VOLUMES[name]
    link = page_address(name)
    known = {"@type": "Book", "@id": link + "#book", "name": title, "position": place, "genre": ["Dark fantasy", "Science fantasy"], "inLanguage": "en", "author": CORY,
             "image": f"{ADDRESS}/assets/img/{picture}.webp", "url": link, "description": next(page[3] for page in MORE if page[0] == name),
             "bookFormat": "https://schema.org/Hardcover", "isPartOf": {"@type": "BookSeries", "@id": SERIES["@id"], "name": SERIES["name"], "url": SERIES["url"]}}
    if sold := shop["book_patch"][picture]:
        known["offers"] = {"@type": "Offer", "url": sold["link"], "price": f'{sold["price_cents"] / 100:.2f}', "priceCurrency": "USD",
                           "availability": "https://schema.org/InStock", "seller": {"@type": "Organization", "name": "The Book Patch"}}
    return {**known, "isbn": isbn.replace("-", "")} if isbn else known


def film_facts(film):
    minutes, seconds = divmod(film["seconds"], 60)
    where = {"embedUrl": f'https://player.vimeo.com/video/{film["vimeo"]}'} if film.get("vimeo") else {"contentUrl": f'{ADDRESS}/assets/film/{film["id"]}.mp4'}
    return {"@type": "VideoObject", "name": film["title"], "description": film["text"], "thumbnailUrl": f'{ADDRESS}/assets/img/scenes/{film["id"]}.webp',
            "uploadDate": film["uploaded"], "duration": f"PT{minutes}M{seconds}S", **where, "url": page_address(film["page"]), "creator": CORY}


def facts(name, title, description):
    """Schema: the page described a second time, in a fixed form that search engines and AI assistants read.

    Visitors never see it. It must only ever say what the page itself says.
    """
    link = page_address(name)
    site = {"@type": "WebSite", "@id": ADDRESS + "/#site", "name": "Shadows of Ascension", "url": ADDRESS + "/", "inLanguage": "en", "publisher": CORY,
            "alternateName": ["Shadows of Ascension by Cory Austin", "Shadows Ascended", "shadowsascended.com"], "about": {"@id": SERIES["@id"]}}
    page = {"@type": KIND_OF_PAGE.get(name, "WebPage"), "@id": link, "url": link, "name": title, "description": description,
            "isPartOf": {"@id": site["@id"]}, "about": next((post["about"] for post in blog.posts if post["id"] == name and "about" in post), SERIES), "author": CORY, "inLanguage": "en"}
    graph = [site, page]
    steps = steps_to(name)
    if steps:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": label, "item": page_address(target)} for n, (label, target) in enumerate(steps, 1)]})
    asked = [(q["question"], q["answer"]) for q in questions] if name == "index" else [(a["q"], without_links(a["a"])) for a in answers.get(name, [])]
    if asked:
        graph.append({"@type": "FAQPage", "@id": link + "#questions", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in asked]})
    if name == "books":
        graph.append({**SERIES, "hasPart": [book(name) for name in VOLUMES]})
    if name in VOLUMES:
        graph.append(book(name))
        page["mainEntity"] = {"@id": link + "#book"}
    shown = next((film for film in media["films"] if film["page"] == name), None)
    if shown:
        graph.append({**film_facts(shown), "@id": link + "#film"})
        page["mainEntity"] = {"@id": link + "#film"}
    if name == "author":
        about = {**CORY, "jobTitle": "Author", "description": description, "knowsAbout": ["Dark fantasy", "Marketing", "Music", "Magazine publishing", "Media development"]}
        page["mainEntity"] = {"@id": CORY["@id"]}
        graph.append(about)
    if name in ("index", "gallery"):
        graph += [film_facts(film) for film in (media["films"][:1] if name == "index" else media["films"]) if film.get("vimeo")]
    if name == "characters":
        page["mainEntity"] = {"@type": "ItemList", "itemListElement": [
            {"@type": "ListItem", "position": n, "name": c["name"], "url": f'{link}#{c["id"]}'} for n, c in enumerate(characters, 1)]}
    data = {"@context": "https://schema.org", "@graph": graph}
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>\n'


def hardback(m):
    """Turn a flat cover into a hardback: the empty <i> tags are its other sides, and site.css folds them into a box.

    The cover stays one ordinary picture. The spine comes from the printed cover (spine-1.webp, spine-2.webp).
    """
    sides = "".join(f'<i class="{side}"></i>' for side in ("back", "leaves", "head", "lid"))
    return (f'{m[1]}<span class="hull book-{m[3]}" style="--spine:url(assets/img/spine-{m[3]}.webp)">{sides}'
            f'<i class="spine"></i><span class="board">{m[2]}</span></span>')


PICTURES = (".webp", ".png", ".jpg", ".svg")


def fingerprint(file):
    """A short stamp made from a file's contents. Change one dot of a picture and the stamp changes too."""
    return "?v=" + hashlib.sha256(file.read_bytes()).hexdigest()[:8]


def stamp_style_sheet():
    """Give the pictures named inside site.css the same stamps. This runs before the pages are built,
    because the style sheet's own stamp is made from what is in it."""
    sheet = SITE / "assets/site.css"
    old = sheet.read_text(encoding="utf-8")
    new = re.sub(r"url\((img/[^)?]+)(?:\?v=\w+)?\)", lambda m: f"url({m[1]}{fingerprint(sheet.parent / m[1])})", old)
    if new != old:
        sheet.write_text(new, encoding="utf-8")


def finish(page):
    """The last step for every page: short links become full addresses.

    Links and files start with "/", which means "from the top of the site". Without it, a page
    inside /world would look for its pictures in /world/assets and find nothing.
    The style sheets, scripts, pictures and recordings also get a stamp made from their contents (?v=...). Browsers
    keep them for a week or more, and a changed file has a new stamp, so visitors never see an old one.
    """
    page = re.sub(r'(<(?:a|div) class="tome"[^>]*>)(<img src="assets/img/book-(\d)\.webp"[^>]*>)', hardback, page)
    page = re.sub(r'(href=")([a-z0-9-]+)\.html(?=["#?])', lambda m: m[1] + path_of(m[2]), page)

    def stamp(m):
        file = m[0].lstrip("/")
        if file.endswith((".css", ".js", ".mp3", *PICTURES)) and (SITE / file).exists():
            file += fingerprint(SITE / file)
        return "/" + file
    page = re.sub(re.escape(ADDRESS) + r'/(assets/[^"?\s]+)(?=")', lambda m: ADDRESS + stamp([m[1]]), page)      # share pictures
    return re.sub(r'(?:(?<=[="\'(])|(?<=w, )/)assets/[^"\')\s]+', stamp, page)


def check_links(finished):
    """Stop if a link leads to a page, or a spot on a page, that doesn't exist."""
    ids = {path_of(name): set(re.findall(r'\b(?:id|data-land)="([^"]+)"', page)) for name, page in finished.items()}
    for name, page in finished.items():
        for path, spot in re.findall(r'href="(/[^"#?]*|)(?:#([^"]*))?"', page):
            if path.startswith(("/assets/", "/favicon.")):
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


def in_menu():
    """Every page named in TOP, including the ones set in under another page."""
    for _, entries in TOP:
        for entry in entries:
            page, beneath = entry if isinstance(entry, tuple) else (entry, ())
            yield from (page, *beneath)


def top_menu(name, pages, mark):
    """The menu at the top. <details> is the browser's own open-and-close box, so the lists work with a finger,
    a mouse or a keyboard, even if the script never loads. site.js only adds opening them by pointing."""
    twice = sorted({file for file in in_menu() if list(in_menu()).count(file) > 1})
    if twice:
        raise SystemExit(f"{', '.join(twice)} is in TOP more than once in build.py, so the menu would show it twice.")
    missing = {page[0] for page in MENU if page[1]} - set(in_menu())
    if missing:
        raise SystemExit(f"Add {', '.join(sorted(missing))} to TOP in build.py, so the menu shows it.")
    out = []
    def link(file, heading):
        if file not in pages:
            return ""
        label = MENU_NAMES.get(file, pages[file][1]) if heading else pages[file][1]
        return f'<a href="{file}.html"{mark(file)}>{safe(label)}</a>'
    for heading, entries in TOP:
        links = ""
        for entry in entries:
            page, beneath = entry if isinstance(entry, tuple) else (entry, ())
            under = "".join(link(file, heading) for file in beneath)
            links += f'<div>{link(page, heading)}<div class="under">{under}</div></div>' if under else link(page, heading)
        here = ' class="here"' if "aria-current" in links else ""
        out.append(f'<details name="menu"{here}><summary>{safe(heading)}</summary><div>{links}</div></details>' if heading else links)
    return "".join(out)


def full_page(name, title, description, body):
    listed = set(in_menu())
    def mark(file):
        if file == name:
            return " aria-current=page"
        if name in listed:
            return ""
        beneath = name in {page[0] for page in MORE} and path_of(name).startswith(path_of(file) + "/")
        return " aria-current=true" if beneath else ""
    foot = lambda pages: "".join(f'<a href="{file}.html">{safe(label)}</a>' for file, label, *_ in pages)
    pages = {page[0]: page for page in MENU + MORE if page[1]}
    world = [page for page in MENU if page[1] and page[0] not in (*FOOT_BOOKS, *FOOT_MORE, "books")] + [pages[file] for file in FOOT_WORLD]
    layout = (PAGES / "_layout.html").read_text(encoding="utf-8")
    parts = {"title": safe(title), "description": safe(description), "share": f"{ADDRESS}/assets/img/share-{name}.jpg" if name in SHARE else f"{ADDRESS}/assets/img/share.jpg",
             "share_alt": safe(SHARE.get(name, "Shadows of Ascension, in gold letters over a moonlit ruined city")), "url": page_address(name), "links": top_menu(name, pages, mark), "body": body, "name": name,
             "foot_world": foot(world), "foot_books": foot([pages[file] for file in FOOT_BOOKS]),
             "foot_more": foot([pages[file] for file in FOOT_MORE] + [(post["id"], post["crumb"]) for post in blog.posts if post.get("top")]),
             "legal_links": foot([(file, label.split(" and ")[0].replace(" policy", "")) for file, label, *_ in LEGAL]),
             "crumbs": crumbs(steps_to(name)), "trail": facts(name, title, description), "newsletter_window": newsletter_window(), "newsletter_footer": newsletter_footer(), "designer": designer(),
             "robots": '<meta name="robots" content="noindex">\n' if name in HIDDEN else ""}
    for word, value in parts.items():
        layout = layout.replace("{{" + word + "}}", value)
    return layout


def last_changed(pages):
    """The day the words of each page last changed, for the sitemap.

    Search engines stop trusting these dates if every page claims to be new each time the site is built.
    So content/changed.json keeps a fingerprint of each page's words, and a date only moves when they do.
    """
    file = CONTENT / "changed.json"
    before = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
    now = {}
    for name, page in pages.items():
        words = re.sub(r"<script.*?</script>|<[^>]+>", " ", page.split("<main", 1)[1].split("</main>", 1)[0], flags=re.S)
        mark = hashlib.sha256(" ".join(words.split()).encode()).hexdigest()[:12]
        old = before.get(name, {})
        now[name] = old if old.get("words") == mark else {"words": mark, "day": date.today().isoformat()}
    file.write_text(json.dumps(now, indent=1) + "\n", encoding="utf-8")
    return {name: entry["day"] for name, entry in now.items()}


if __name__ == "__main__":
    # Make every page first and save them after, so a mistake in one page can't leave the site half updated.
    finished = {name: full_page(name, title, description, page_body(name)) for name, label, title, description in MENU + MORE + LEGAL + ORDER_PAGES + [LOST]}
    finished["blog"] = blog.dress(finished["blog"], ADDRESS)
    for post in blog.posts:
        page = full_page(post["id"], post["browser_title"], post["description"], blog.body(post))
        finished[post["id"]] = blog.dress(page, ADDRESS, post, page_address)
    stamp_style_sheet()
    finished = {name: finish(page) for name, page in finished.items()}
    check_links(finished)
    blog.clear_old(SITE)
    for name, page in finished.items():
        # /world/houses is saved as world/houses/index.html. Every web server shows a folder's index.html
        # without naming it, and that is what keeps the address clean.
        file = SITE / "404.html" if name == "404" else SITE / PATHS.get(name, name) / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(page, encoding="utf-8")
        print("built", file.relative_to(HERE))
    waiting = [item["id"] for item in shop["items"] if item not in for_sale()]
    if waiting:
        print("not for sale yet (shop.json needs a price, a date or how it is sent):", ", ".join(waiting))
    # sitemap.xml lists every page for search engines, and robots.txt tells them where that list is.
    changed = last_changed({name: page for name, page in finished.items() if name not in HIDDEN})
    rows = "".join(f"  <url><loc>{page_address(name)}</loc><lastmod>{day}</lastmod></url>\n" for name, day in changed.items())
    (SITE / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n', encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {ADDRESS}/sitemap.xml\n", encoding="utf-8")
