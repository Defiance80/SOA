"""The blog. build.py uses this file, so there is no need to run it by itself.

TO ADD A POST
1. Write the words in pages/posts/my-post.html, using plain HTML: h2, h3, p, ul.
   Start with the short answer inside <div class="bluf"> ... </div>, then the first h2.
   The title is added for you as the page's only h1, so never write an h1 here.
   Link names and places to their own pages, link at least one other post, and close
   with a call to action: <aside class="step"><p>One line.</p><a class="plaque" href="books.html">See Book One</a></aside>
2. Put the top picture in site/assets/img/blog/ three times: my-picture.webp (1700 wide),
   my-picture-small.webp (900 wide, for phones and the list of posts, so pages open fast)
   and my-picture-share.jpg (1200 x 630), which shows when someone shares the link.
3. Add the post to content/posts.json. Its "id" becomes the address: /blog/my-post.
   "crumb" is its short name in the trail at the top of the page (Home / Blog / My post).
   Add "top": true to give a page its own address without /blog, like /black-anime.
   A section called "Quick answers", with each question as an h3, is also sent to search engines as questions and answers.
4. Run build.py.

Each post has its own title, description and picture description (the "alt" text),
because search engines read those before they read anything else.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
posts = json.loads((HERE / "content" / "posts.json").read_text(encoding="utf-8"))
posts.sort(key=lambda post: post["date"], reverse=True)   # newest first


def path(post):
    """Where the page lives: /blog/my-post, or /my-post for a page marked "top"."""
    return post["id"] if post.get("top") else f'blog/{post["id"]}'


def safe(text):
    return html.escape(text, quote=True)


def check(taken):
    """Stop with a plain message if a post would break its page or replace another one."""
    for post in posts:
        for key in ("id", "image"):
            if not re.fullmatch(r"[a-z0-9-]+", post[key]):
                raise SystemExit(f'posts.json: "{post[key]}" cannot be used as the {key}. Use small letters, digits and hyphens.')
        if not re.fullmatch(r"\d+% \d+%", post["position"]):
            raise SystemExit(f'posts.json: the position of "{post["id"]}" should look like 50% 30%.')
        try:
            date.fromisoformat(post["date"])
        except ValueError:
            raise SystemExit(f'posts.json: the date of "{post["id"]}" should look like 2026-12-31.')
        words = HERE / "pages" / "posts" / f'{post["id"]}.html'
        pictures = HERE / "site" / "assets" / "img" / "blog"
        for file in (words, pictures / f'{post["image"]}.webp', pictures / f'{post["image"]}-small.webp', pictures / f'{post["image"]}-share.jpg'):
            if not file.exists():
                raise SystemExit(f'The post "{post["id"]}" needs the file {file.relative_to(HERE)}, which is not there.')
        if not re.match(r'\s*<div class="bluf">(?:(?!<h[23]).)*?</div>\s*<h2>', words.read_text(encoding="utf-8"), re.S):
            raise SystemExit(f'{words.relative_to(HERE)} should start with the short answer in <div class="bluf"> ... </div>, then an h2.')
        if post["id"] in taken:
            raise SystemExit(f'posts.json: there is already a page called "{post["id"]}".')
        taken = taken | {post["id"]}


def clear_old(site):
    """Remove the finished page of any post that has been renamed or taken out of posts.json."""
    current = {path(post) for post in posts}
    for file in (*site.glob("blog/*/index.html"), *site.glob("*/index.html")):
        if file.parent.relative_to(site).as_posix() not in current and '<article class="post">' in file.read_text(encoding="utf-8"):
            file.unlink()
            file.parent.rmdir()
            print("removed", file.parent.relative_to(HERE))


def day(post):
    when = date.fromisoformat(post["date"])
    return f'<time datetime="{when}">{when:%B} {when.day}, {when.year}</time>'


def cards(chosen, level):
    return "".join(f'''
<article class="post-card">
  <a href="{p["id"]}.html"><img src="assets/img/blog/{p["image"]}-small.webp" alt="{safe(p["alt"])}" style="object-position:{p["position"]}" loading="lazy">
  <{level}>{safe(p["title"])}</{level}></a>
  <p>{safe(p["teaser"])}</p>
</article>''' for p in chosen)


def post_list():
    return cards(posts, "h2")


def trail(post):
    """The pages above this one, then the page itself: name and page id."""
    above = [] if post.get("top") else [("Blog", "blog")]
    return [("Home", "index"), *above, (post["crumb"], post["id"])]


def crumbs(post):
    *above, (here, _) = trail(post)
    links = "".join(f'<li><a href="{page}.html">{safe(name)}</a></li>' for name, page in above)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{links}<li aria-current="page">{safe(here)}</li></ol></nav>'


def questions(post):
    """The questions and answers under "Quick answers", as plain text for search engines."""
    words = (HERE / "pages" / "posts" / f'{post["id"]}.html').read_text(encoding="utf-8")
    part = re.search(r"<h2>Quick answers</h2>(.*?)(?=<aside|<h2>|$)", words, re.S)
    plain = lambda text: re.sub(r"\s+", " ", html.unescape(re.sub(r"<.*?>", "", text))).strip()
    return [(plain(ask), plain(answer)) for ask, answer in re.findall(r"<h3>(.*?)</h3>(.*?)(?=<h3>|$)", part[1], re.S)] if part else []


def body(post):
    """The whole middle of a post: picture and title, contents, words, then the other posts."""
    words = (HERE / "pages" / "posts" / f'{post["id"]}.html').read_text(encoding="utf-8")
    heads = re.findall(r"<h2>(.*?)</h2>", words)
    ids = [re.sub(r"[^a-z0-9]+", "-", re.sub(r"<.*?>|&\w+;|’", "", head).lower()).strip("-") for head in heads]
    for head, name in zip(heads, ids):      # a name on each heading, so a link can lead straight to it
        words = words.replace(f"<h2>{head}</h2>", f'<h2 id="{name}">{head}</h2>', 1)
    contents = "".join(f'<li><a href="#{name}">{head}</a></li>' for head, name in zip(heads, ids))
    start, rest = words.split("</div>", 1)  # the short answer stays first, then the contents
    others = [p for p in posts if p is not post][:3]
    return f'''{crumbs(post)}<article class="post">
<header class="banner"><img src="assets/img/blog/{post["image"]}.webp" srcset="assets/img/blog/{post["image"]}-small.webp 900w, /assets/img/blog/{post["image"]}.webp 1700w" sizes="(max-width:900px) 60vw, 100vw" alt="{safe(post["alt"])}" style="object-position:{post["position"]}"><div class="title"><h1>{safe(post["title"])}</h1><p>{day(post)}</p></div></header>
<div class="words">
{start}</div>
<nav class="contents" aria-label="On this page"><ul>{contents}</ul></nav>
{rest}</div>
</article>
<section class="more"><h2>Keep reading</h2><div class="posts">{cards(others, "h3")}</div></section>'''


def dress(page, address, post=None, page_address=None):
    """Add the blog's stylesheet, and for a post its own share picture and a summary for search engines."""
    def swap(page, old, new):
        if old not in page:
            raise SystemExit(f"_layout.html has changed: blog.py looked for {old} and did not find it.")
        return page.replace(old, new)

    sheet = '<link rel="stylesheet" href="assets/site.css">'
    page = swap(page, sheet, sheet + '\n<link rel="stylesheet" href="assets/blog.css">')
    if not post:
        return page
    if not post.get("top"):
        page = swap(page, '<a href="blog.html">', '<a href="blog.html" aria-current="true">')   # a post belongs to the Blog part of the menu
    picture = f'{address}/assets/img/blog/{post["image"]}-share.jpg'
    page = swap(page, f"{address}/assets/img/share.jpg", picture)
    page = swap(page, '<meta property="og:type" content="website">', f'<meta property="og:type" content="article">\n<meta property="article:published_time" content="{post["date"]}">')
    page = re.sub(r'(<meta (?:property="og|name="twitter):image:alt" content=")[^"]*', lambda m: m[1] + safe(post["alt"]), page)
    link = page_address(post["id"])
    facts = {"@context": "https://schema.org", "@type": "Article" if post.get("top") else "BlogPosting", "headline": post["title"], "description": post["description"],
             "image": picture, "datePublished": post["date"], "url": link, "mainEntityOfPage": link,
             "author": {"@type": "Person", "name": "Cory Austin"},
             "about": {"@type": "BookSeries", "name": "Shadows of Ascension", "genre": "Dark fantasy"}}
    # the trail tells search engines which page this one sits under
    steps = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": n, "name": name, "item": page_address(place)} for n, (name, place) in enumerate(trail(post), 1)]}
    blocks = [facts, steps]
    if questions(post):
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": ask, "acceptedAnswer": {"@type": "Answer", "text": answer}} for ask, answer in questions(post)]})
    text = json.dumps(blocks, ensure_ascii=False).replace("<", "\\u003c")
    return swap(page, "</head>", f'<script type="application/ld+json">{text}</script>\n</head>')
