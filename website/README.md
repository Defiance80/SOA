# Shadows of Ascension website

- `content/` holds the characters, houses, factions, places, map outlines, glossary, the home page questions (`questions.json`) and the films and scenes (`media.json`).
- `content/shop.json` holds the prices, the ship date and the switch that opens the shop.
- `pages/` holds the layout of each page, and the words of the home, lore and books pages.
- `build.py` joins the two into finished pages. Run `python build.py` in this folder after any change.
- `site/` is the finished website, and the only folder to upload.

## See it on your computer
Run `python -m http.server 8000 -d site`, then open http://localhost:8000 in your browser.
Opening the files by double-click works too, but the gold on the home page stays still.
Browsers block a page opened straight from disk from loading some files.

## Put it on Vercel
Vercel watches this repository and publishes the `main` branch by itself. Connect it once:

1. Go to https://vercel.com/new and import this repository.
2. Select Deploy. There is nothing to fill in.

The file `vercel.json` at the top of the repository tells Vercel to publish only `website/site`, with no build step.
Don't delete it: without it, Vercel publishes every file in the repository.

After that, every change merged into `main` updates the live site.
Run `build.py` before you commit, because Vercel publishes `site/` exactly as it is saved here.

## Change the map or the lands
- `content/places.json` holds every country, with its kingdom or ruler in `"power"` and its cities inside `"places"`. It feeds the map labels, the list beside the map and the Lands and cities page together, so you change a word once.
- `content/outlines.json` holds the shape that lights up: a list of points, across then down, counted in pixels of `map.webp` (1462 x 2200). `M` starts a shape, `L` draws a line to the next point and `Z` closes it. If the map picture is ever redrawn, these need tracing again.
- A country with no outline (Fame) still gets its words, but no light on the map.
- Every `"id"` is a link. `places.html#uwell` opens the page at Uwell.

## Add a film or a scene
1. Put the film in `site/assets/film/` as `my-film.mp4`. Keep it under about 20 MB, or it loads slowly.
2. Put two pictures in `site/assets/img/scenes/`: `my-film.webp` (1280 x 720 or larger) and `my-film-small.webp` (480 x 270).
3. Add it to the `"films"` list in `content/media.json`, then run `build.py`:
   `{"id": "my-film", "title": "The title", "text": "One line about it."}`

A scene needs only the two pictures, and goes in the `"scenes"` list with `"alt"` (a description for people who can't see it) in place of `"text"`.
The clip behind the title is `site/assets/film/opening.mp4`. It has no sound and loops.

## The pre-order shop
How it works: the page keeps the cart in the visitor's browser. At "Go to payment", `api/checkout.js` (at the top of the repository) looks up the prices and asks Stripe for a payment page. Stripe takes the card, the shipping address and the money. Orders and refunds are in the Stripe Dashboard.

Everything you would change is in `content/shop.json`:
- `price_cents`: whole cents, so $20.00 is `2000`. A book with `null` shows no button.
- `shipping_cents`: one flat amount per order. `0` means free.
- `ship_by`: the date you promise, as year-month-day.
- `contact_email`: the public address for cancellations.
- `sales_tax`: `true` makes Stripe add tax. Register with the state and set up Stripe Tax first.
- `open`: `true` opens the shop on the public site. Set it to `false` to stop orders.

Run `build.py` after any change.

**The secret key never goes in this repository.** It goes in Vercel, under Settings, Environment Variables, named `STRIPE_SECRET_KEY`:
- Preview: a key that starts with `rk_test_` or `sk_test_`. Preview copies of the site then take pretend cards only.
- Production: a key that starts with `rk_live_`. The public site ignores test keys, and takes orders only when `open` is `true`.

A restricted key (`rk_`) with only "Checkout Sessions: Write" is enough, and does the least harm if it ever leaks.
Before opening, add a rate limit for `/api/checkout` in Vercel under Firewall, so a bot can't flood it.
Vercel reads a new or changed key on the next deployment, not right away.

Test the till with `node --test api-tests/checkout.test.js` from the top of the repository.

## Move to a new domain
1. Connect the domain in Vercel and wait until it opens the site.
2. Change `ADDRESS` near the top of `build.py`, run `build.py`, and commit the result.

In that order: until the domain works, every shared link and search listing would point at an empty address.

## Change the colors
They are the first lines of `site/assets/site.css`, each with a name.

## Credits
Four house seals are based on drawings from game-icons.net (CC BY 3.0). The credit in the footer has to stay.
Fonts: IM Fell Double Pica and Alegreya, both under the SIL Open Font License.
