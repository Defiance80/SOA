# Shadows of Ascension website

- `content/` holds the characters, houses, factions, places and glossary.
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

## Change the colors
They are the first lines of `site/assets/site.css`, each with a name.

## Credits
Four house seals are based on drawings from game-icons.net (CC BY 3.0). The credit in the footer has to stay.
Fonts: IM Fell Double Pica and Alegreya, both under the SIL Open Font License.
