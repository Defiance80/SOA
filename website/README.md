# Shadows of Ascension website

- `content/` holds the characters, houses, smaller houses (`other_houses.json`), house histories and family trees (`trees.json`), factions, places, map outlines, glossary, the home page questions (`questions.json`) and the films and scenes (`media.json`).
- `content/shop.json` holds the prices, the ship date and the switch that opens the shop.
- `pages/` holds the layout of each page, and the words of the home, lore and books pages.
- `build.py` joins the two into finished pages. Run `python build.py` in this folder after any change.
- `site/` is the finished website, and the only folder to upload.

## Pacers, weapons, stones and the force field

The force field scene on the Weapons page is drawn by `site/assets/field.js`, over the painting `site/assets/img/scenes/avenue.webp` (`avenue-small.webp` on phones).

The Weapons page is written in `content/weapons.json`: the five things a visitor can send at the force field ("shots"), each character's own weapon ("own"), the light swords ("blades"), the guns and the stones. The Vehicles page is written in `content/vehicles.json`; "up" says how high each one flies, from 0 (the road) to 100, which also sets its order in the painted scenes. "height", "line" and "scene" are the words on its scene and a description of the painting, and the painting itself is `site/assets/img/sky/ID.webp`. Change the words there and run `python3 build.py`. The pictures are in `site/assets/img/tech/`. The call to action that closes each page is the `NEXT` list near the top of `build.py`: a saying from the books, who said it, and two links per page. Keep every saying word for word as the books have it.

## The Bestiary

The Beasts page (`/world/bestiary`) is written in `content/beasts.json`. `"named"` holds the four animals, and `"seen"` holds the ones travelers describe and nobody has named. Each named animal shows the picture `site/assets/img/beasts/ID.webp` (1920 x 1080), named after its `"id"`. Without that file the animal shows its words alone. Describe each animal as itself, never as a mix of two others.

## The theme music

The song is `site/assets/audio/theme.mp3`, a 62-second loop cut from "Iron and Incantation". The last two seconds are blended into the first two, so nobody hears where it starts over. The code is the block "The theme music" in `site/assets/site.js`.

- **Why it may stay silent at first:** phones and most browsers block sound until the visitor touches the page. The first press (usually "Break the seal") starts it.
- **Volume:** `VOLUME`, from 0 to 1. **Turn it off for everyone:** delete that block.
- It goes quiet by itself when a film or a reading plays, and when the visitor leaves the tab.

## The scenes people can listen to

`content/listen.json` holds each scene: its words, its picture and `"starts"`, the second at which each paragraph is spoken. The recording is `site/assets/audio/ID.mp3`, named after the scene's `"id"`. A scene with no recording is left off the page. The sounds and music are mixed into the same MP3, so a new recording needs its sounds mixed in again. Each recording opens with 2.5 seconds of sound before the first word, which is already counted in `"starts"`. `listen.py` turns all of it into the page when you run `build.py`.

## See it on your computer
Run `python -m http.server 8000 -d site`, then open http://localhost:8000 in your browser.
Opening the files by double-click doesn't work: the pages ask for their pictures "from the top of the site", and a file on its own has no top.

## Page addresses

| Address | What is there |
|---|---|
| `/` | Home |
| `/world`, then `/world/lands`, `/world/houses`, `/world/weapons`, `/world/vehicles`, `/world/bestiary`, `/world/lore` | The map, and everything about the world under it |
| `/characters`, `/gallery`, `/books` | People, films, books |
| `/books/genesis-of-two-sons`, `/books/parasites-and-prophecies` | One page for each book |
| `/books/listen` | Scenes from the books, read aloud |
| `/gallery/khalderis-the-black-queen`, `/gallery/where-thought-becomes-reality`, `/gallery/silk-roads-doused-by-flames`, `/gallery/the-whisper-before-the-siege`, `/gallery/patience-chase`, `/gallery/the-crown-unmade-by-thunder` | One page for each film, with the player on it |
| `/black-anime`, then `/girls` under it | The two Black anime pages |
| `/author`, `/contact` | About Cory, and the contact form |
| `/legal/terms`, `/legal/privacy`, `/legal/disclaimer`, `/legal/copyright` | The small print |

- **Write links the short way** in pages and content files, such as `houses.html#rolt`. `build.py` turns them into `/world/houses#rolt`, using the `PATHS` list near its top.
- **Why no .html shows:** each page is saved as an `index.html` in its own folder, and web servers show a folder's `index.html` without naming it. `cleanUrls` in `vercel.json` also forwards anyone who types the long form.
- **Old addresses keep working** through `redirects` in `vercel.json` at the top of the repository. If you ever move a page, add its old address there.
- The build stops with a message if a link leads nowhere, a file is missing, or a picture has no alt text.

## Put it on Vercel
Vercel watches this repository and publishes the `main` branch by itself. Connect it once:

1. Go to https://vercel.com/new and import this repository.
2. Select Deploy. There is nothing to fill in.

The file `vercel.json` at the top of the repository tells Vercel to publish only `website/site`, with no build step.
Don't delete it: without it, Vercel publishes every file in the repository.

After that, every change merged into `main` updates the live site.
Run `build.py` before you commit, because Vercel publishes `site/` exactly as it is saved here.

## House histories and family trees
Pressing a seal on the houses page opens a window with the history of that house and its tree. All of it is in `content/trees.json`, one block per house, under the house's id. The build places the people and draws the lines, so you never touch the drawing itself.

- `"history"`: the paragraphs at the top. `"words"` and `"by"` add a quote (leave both out for none).
- `"people"`: one entry each. `"at": [1, 2]` means one place from the left and two rows down, and halves are allowed. `"note"` is the line under the picture, and `"text"` is the line in the list below the tree.
- Someone with a page on the site has `"who"`, their id in `characters.json`: the tree then uses their picture and links to them. Everybody else has a `"name"`. They get a drawn portrait if there is one in `site/assets/img/family/`, named after the house and their id (`rolt-tavin.webp`, 276 by 276 pixels), and a plain outline if there isn't.
- `"from"` lists the parents and draws the line down. `"wed"` joins two people side by side. `"near"` is for a cousin whose exact link isn't known.
- `"tie"` changes the kind of line: `chosen` (adopted), `distant` (names or steps missing) or `sealed` (a secret). Without it, the line means parent and child.
- `"lead": true` makes that person's picture larger, for the few who should stand out.
- `"sealed": true` shows a red wax seal. **Never write the real name of a sealed person in this file, not even as a note: the repository can be read by anyone.**

A link such as `/world/houses#altheron-tree` opens that tree directly.

## Change the map or the lands
- `content/places.json` holds every country, with its kingdom or ruler in `"power"` and its cities inside `"places"`. It feeds the map labels, the list beside the map and the Lands and cities page together, so you change a word once.
- `content/outlines.json` holds the shape that lights up: a list of points, across then down, counted in pixels of `map.webp` (1462 x 2200). `M` starts a shape, `L` draws a line to the next point and `Z` closes it. If the map picture is ever redrawn, these need tracing again.
- A country with no outline (Fame) still gets its words, but no light on the map.
- Every `"id"` is a link. `places.html#uwell` in a link opens the lands page at Uwell.

## Add a film or a scene
1. Put two pictures in `site/assets/img/scenes/`: `my-film.webp` (1280 x 720 or larger) and `my-film-small.webp` (480 x 270).
2. Add the film to the `"films"` list in `content/media.json`, then run `build.py`:
   `{"id": "my-film", "vimeo": "123456", "title": "The title", "label": "Short film", "alt": "What the picture shows", "text": "One line about it.", "note": ""}`

The first film in the list is the one framed on the home page. All of them are in the gallery.
`"vimeo"` is the number at the end of the film's address, so https://vimeo.com/123456 becomes `123456`. For an unlisted Vimeo film, also add the code from its address, like `123456?h=ab12cd34`. Streaming from Vimeo keeps the site light: the film only loads when someone presses Watch, at a size that suits their connection. For a small film of your own, leave `"vimeo"` out and put `my-film.mp4` in `site/assets/film/`.

A scene needs only the two pictures, an `"id"`, a `"title"` and an `"alt"` (a description for people who can't see it), in the `"scenes"` list.
The clip behind the title is `site/assets/film/opening.mp4`. It has no sound and loops.

## The pre-order shop
How it works: the page keeps the cart in the visitor's browser. At "Go to payment", `api/checkout.js` (at the top of the repository) looks up the prices and asks Stripe for a payment page. Stripe takes the card, the shipping address and the money. Orders and refunds are in the Stripe Dashboard.

Everything you would change is in `content/shop.json`:
- `book_patch`: where each hardcover is sold. The Book Patch takes the money and mails the book. `price_cents` is the price shown beside the button, and it must match theirs: changing it here does not change what they charge. To hide a button, put `null` in place of its whole `{...}`. In their link codes, use only the address after `href=`, with `https`.
- `items`: everything our own cart sells. Each one stays off the site until its `price_cents`, `ready_by` and `mailed` are all filled in. `build.py` lists the ones still waiting.
  - `price_cents`: whole cents, so $20.00 is `2000`.
  - `ready_by`: the date you promise, as year-month-day. It must be a date you have good reason to believe.
  - `mailed`: `true` for a parcel. `false` for a download: no shipping charge, no shipping address, and you email the link.
  - `most`: the most copies in one order.
  - `tax_code`: how Stripe Tax files it. `txcd_10301000` is an audiobook.
- `shipping_cents`: one flat amount per order that has something to mail. `0` means free.
- `contact_email`: the public address for cancellations. Put the same one in `content/site.json`.
- `sales_tax`: `true` makes Stripe add tax. Register with the state and set up Stripe Tax first. Many states tax downloads, some differently from printed books.
- `open`: `true` opens the shop on the public site. Set it to `false` to stop orders.

Run `build.py` after any change.

**The secret key never goes in this repository.** It goes in Vercel, under Settings, Environment Variables, named `STRIPE_SECRET_KEY`:
- Preview: a key that starts with `rk_test_` or `sk_test_`. Preview copies of the site then take pretend cards only.
- Production: a key that starts with `rk_live_`. The public site ignores test keys, and takes orders only when `open` is `true`.

A restricted key (`rk_`) with only "Checkout Sessions: Write" is enough, and does the least harm if it ever leaks.
Before opening, add a rate limit for `/api/checkout` in Vercel under Firewall, so a bot can't flood it.
Vercel reads a new or changed key on the next deployment, not right away.

Test the till with `node --test api-tests/checkout.test.js` from the top of the repository.

## The contact page
How it works: the form at `/contact` sends the message to `api/contact.js`, which runs on Vercel and asks Resend, an email company, to deliver it. Press Reply on the email and your answer goes to the visitor.

It needs two settings in Vercel, under Settings, Environment Variables. **Neither one ever goes in this repository**, because anyone could read them here:
- `RESEND_API_KEY`: the key Resend gives you. It works like a password for sending email.
- `CONTACT_TO`: the address that receives the messages. Visitors never see it.

Vercel reads new settings on the next deployment, so redeploy after adding them. Until both are there, the page says the form isn't open yet.

- **The sender.** At first the email comes from Resend's test address, which only delivers to the address you opened the Resend account with. So `CONTACT_TO` must be that same address. To use any other, verify shadowsascended.com at Resend, then add `CONTACT_FROM`, such as `Shadows of Ascension <website@shadowsascended.com>`.
- **The choices under "What is it about?"** are in `content/contact.json`. Run `build.py` after a change.
- **Spam.** A hidden box catches simple spam programs, and only our own page can send. One visitor can send 5 messages in 10 minutes, but that count is kept loosely. Before you open the form, add a rate limit for `/api/contact` in Vercel under Firewall, so a bot can't flood your inbox.

Test it with `node --test api-tests/contact.test.js` from the top of the repository.

## Newsletter, contact address and legal pages
`content/site.json` holds these. Change it, then run `build.py`.

- `contact_email`: shown on the terms, privacy, disclaimer and copyright pages.
- `newsletter`: `"action"` is the address the signup form sends to. The newsletter company gives it to you inside its HTML form code, after `action=`. `"field"` is the name it uses for the email box, after `name=`. While `action` is empty, visitors see no signup form at all, because an address typed into it would go nowhere.
- `home_state`: the state whose law the terms follow. Left empty, that paragraph is left out.
- `designer` and `designer_link`: the credit in the footer.

The legal pages are `pages/terms.html`, `privacy.html`, `disclaimer.html` and `copyright.html`. If the site starts to use a new service, such as visitor statistics, say so in the privacy policy and in the cookie window in `pages/_layout.html`.

## Move to a new domain
1. Connect the domain in Vercel and wait until it opens the site.
2. Change `ADDRESS` near the top of `build.py`, run `build.py`, and commit the result.

In that order: until the domain works, every shared link and search listing would point at an empty address.

## Add a blog post
The steps are at the top of `blog.py`. The words of each post are plain HTML in `pages/posts/`, and its title, search description and picture are in `content/posts.json`. A post lives at `/blog/` followed by its id. The pages about Black anime work the same way, but have their own addresses: `"top": true` puts one at `/black-anime`, and `"path": "black-anime/girls"` files another beneath it.

## Add a film
Add it to `content/media.json`, then give it a page of its own: copy `pages/film-thought.html`, add the page to `MORE` and `PATHS` in `build.py`, add a line for its player next to `watch_thought` in `BLOCKS`, and put the page's name in the film's `"page"`. Google only lists a film when it has its own page and the player is there without a press.

## Your profiles elsewhere
Put the full addresses of your own author pages (Goodreads, Amazon, social accounts) in `"profiles"` in `content/site.json`. Visitors don't see the list. It tells search engines and AI assistants that those pages and this site belong to the same Cory Austin.

## What search engines and shared links read

- **Title and description** of each page: the `MENU` list near the top of `build.py`. Google shows about 60 characters of a title and 155 of a description, so the important words go first.
- **Share picture** (what appears when someone pastes a link into a chat): `site/assets/img/share-PAGE.jpg`, with its description in the `SHARE` list in `build.py`.
- **Picture descriptions**, called alt text: `"alt"` in `characters.json`, `media.json` and `places.json`. People who can't see the picture hear these words, and search engines read them, so describe what is really there. Small repeated portraits beside a name are left empty on purpose, or a screen reader would say the name twice.

- **How tall a figure stands** on the houses page: `"stands"` in `characters.json`, in inches. The build compares everyone in a house, so a taller number makes the others look shorter beside them. `"fills"` is only for a picture with something above the head, such as Askan's blade: it says how much of the picture's height the person takes up. Only Aesir and Borum have a height in the books; the other numbers follow "Who is bigger than whom" in the character guide.

## Change the colors
They are the first lines of `site/assets/site.css`, each with a name.

## Credits
Four house seals are based on drawings from game-icons.net (CC BY 3.0). The credit in the footer has to stay.
Fonts: IM Fell Double Pica and Alegreya, both under the SIL Open Font License.

## Questions, breadcrumbs, schema and the author page

- **What a character says** under their name is `"quote"` in `content/characters.json`, word for word from the books, without the quotation marks (the build adds them). `"line"` is the short description the guide uses. `"faith"` is the Belief row, and a person without one has no such row: only write what the books say.
- **How names are said** is `content/say.json`. `"files"` lists the full names it goes beside in the guide and on the characters page. Use only sounds the books print.
- **The faiths page** is written in `content/faiths.json`, one entry per belief: its picture, two paragraphs, a `"quote"` (or a `"verse"`, one line per entry), who said it (`"by"`), and the question at the end (`"ask"`). The words around the list are in `pages/faiths.html`.
- **A city with nothing written about it** keeps an empty `"text"` in `content/places.json`, and joins the line "Drawn on the map" under its country.
- **Questions and answers** near the foot of each page live in `content/answers.json`, under the page's short name. Write a link in an answer as `[words](books.html)`. The home page keeps its own, in `content/questions.json`.
- **Breadcrumbs** (Home / The world / Weapons) and **schema** (a hidden description of the page that search engines and AI assistants read) are made by `build.py` for every page in `MENU`, `MORE` and `LEGAL`. There is nothing to write by hand, so they can't disagree with the page. Google stopped showing question lists in its results in 2026; the questions are here for readers first.
- **The author page** is `pages/author.html`, at `/author`. It is in `MORE`: linked from the footer, home and books, and left out of the top menu.
- A film in `content/media.json` needs `uploaded` and `seconds`, which the schema passes on.
