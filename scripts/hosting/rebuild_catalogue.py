#!/usr/bin/env python3
"""Rebuilds the store's catalogue pages from the 845 print pages, so its count and filters cover every print.

    python3 scripts/hosting/rebuild_catalogue.py           writes the pages, fitted as mount.py fits them
    python3 scripts/hosting/rebuild_catalogue.py --check   lists what it would change, and exits 1 if there is anything

Why: the export split the catalogue over 72 pages, 12 prints each, and the Finsweet scripts that joined them no longer
could. "Load more" found no next page, so the store said "Total prints in store: 12", and its filters searched those 12.
The movement and feel tags never reached a card either, since they were fetched from each print's page and matched by
a path the rescue had changed. So every filter but size came up empty. The pages also lost prints: 841 of the 845 were
on a list, 12 of them twice.

What it writes, from buy-historic-prints.html as the template:

    buy-historic-prints.html and -page1.html   the first 12 prints, and "Load more", which loads -page2.html
    buy-historic-prints-page2.html             every other print, so one request brings in the whole store; a visitor
                                               who opens it goes to the catalogue
    buy-historic-prints-page3.html to -page71  a page that sends the visitor to the catalogue; their prints are on page 2

Each card keeps its markup from the export. The four prints no list had get a card from their print page, with the
card's "v2" image, as the others have. Each card's tags are written in, from its print page, as Finsweet's CMS Nest
would have, so the page no longer loads that script. Only the first 12 cards' images load eagerly. Safe to run twice.
"""
import html
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import mount  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LIST_DIR = ROOT / "art-movement-museum"
PRINTS = ROOT / "understand-trends/buy-historic-artwork/original-single-edition-prints"
FIRST, LAST_PAGE = 12, 71

ITEM = '<div role="listitem" class="cms-print-item w-dyn-item">'
LIST_OPEN = re.compile(r'<div fs-cmsload-mode="load-under"[^>]*fs-cmsload-element="list"[^>]*>')
PAGINATION = '<div role="navigation" aria-label="List" class="w-pagination-wrapper pagination">'
PAGE_COUNT = re.compile(r'\s*<div aria-label="Page \d+ of \d+" role="heading" class="w-page-count">\s*\d+ / \d+\s*</div>')
NEXT = re.compile(r'(<a href=")[^"]*(" aria-label="Next Page" class="w-pagination-next)')
PRERENDER = re.compile(r'\s*<link rel="prerender" href="[^"]*" />')
NEST_SCRIPT = re.compile(r'\s*<!-- \[Attributes by Finsweet\] CMS Nest -->\s*<script async src="[^"]*cmsnest\.js"></script>')
SLUG = re.compile(r'original-single-edition-prints/([^"#?/]+?)(?:\.html)?"')


def balanced(s, start):
    """The end of the <div> that opens at start."""
    depth, i = 0, start
    for m in re.compile(r"<div\b|</div>").finditer(s, start):
        depth += 1 if m[0] == "<div" else -1
        if depth == 0:
            return m.end()
    raise ValueError("unbalanced <div>")


def cards_of(page):
    """The cards on a catalogue page, in order, as (slug, markup)."""
    s = page.read_text(encoding="utf-8")
    out, i = [], s.find(ITEM)
    while i >= 0:
        end = balanced(s, i)
        out.append((SLUG.search(s, i, end)[1], s[i:end]))
        i = s.find(ITEM, end)
    return out


def sources(template):
    """Each tag's markup in the catalogue's own tag lists, by collection and slug, as CMS Nest copied it into a card."""
    out = {}
    for coll in ("appearance-tag", "movement-tag"):
        i = template.find(f'fs-cmsnest-collection="{coll}" fs-cmsnest-element="nest-source"')
        start = template.rfind("<div", 0, i)
        body = template[start:balanced(template, start)]
        items, j = {}, body.find('<div role="listitem"')
        while j >= 0:
            end = balanced(body, j)
            item = body[j:end]
            slug = re.search(r'shop-prints-by-aesthetic/([^"/]+)\.html"', item)[1]
            # A card is a link, so the tag's own empty link would close it: it goes. So do the w-dyn classes, which
            # would make Finsweet count each tag list as one more list on the page.
            item = re.sub(r'\s*<a href="[^"]*" class="tags-link"></a>', "", item)
            item = re.sub(r'\s+w-dyn-item"', '"', item)
            items[slug] = re.sub(r"\s*(<|>)\s*", r"\1", item)  # 845 cards: the export's indenting would double the page
            j = body.find('<div role="listitem"', end)
        cls = re.search(r'class="([^"]*)"', body[body.find("nest-source"):])[1].replace(" w-dyn-items", "")
        out[coll] = (cls, items)
    return out


def tags_of(slug, coll):
    """The tags a print's own page lists for a collection, in its order."""
    s = (PRINTS / f"{slug}.html").read_text(encoding="utf-8")
    i = s.find(f'fs-cmsnest-collection="{coll}"')
    start = s.rfind("<div", 0, i)
    return re.findall(r'shop-prints-by-aesthetic/([^"/]+)\.html"', s[start:balanced(s, start)])


def new_card(slug, like):
    """A card for a print no list had, from its print page, in the markup of another card."""
    s = (PRINTS / f"{slug}.html").read_text(encoding="utf-8")
    get = lambda p: html.unescape(re.sub(r"\s+", " ", re.search(p, s, re.S)[1])).strip()
    image = os.path.basename(get(r'class="w-inline-block w-lightbox"\s*><img src="([^"]+)"')).replace("-v1-", "-v2-", 1)
    name = get(r'<h1 class="print-named">(.*?)</h1>').replace("\u201c", '"').replace("\u201d", '"')
    fields = {
        r'(original-single-edition-prints/)[^"]+?(\.html")': slug,
        r'(<img src="\.\./assets/images/)[^"]+(")': image,
        r'(fs-cmsfilter-field="size" class="print-size-shop-front">\s*).*?(\s*</div>)': html.escape(get(r'<h1 class="print-templ-h1-info">(.*?)</h1>')),
        r'(class="print-name-shop-front">\s*).*?(\s*</div>)': html.escape(name, quote=False),
        r'(class="series-name-shop-front">\s*).*?(\s*</div>)': html.escape(get(r'class="print-templ-bounce-ui-series">(.*?)</div>'), quote=False),
        r'(fs-cmssort-field="price" class="price-cost-shop-front">\s*).*?(\s*</div>)': get(r'<div class="print-templ-h2-info">\$</div>\s*<h2 class="print-templ-h2-info">(.*?)</h2>'),
    }
    card = like
    for pattern, value in fields.items():
        card, n = re.subn(pattern, lambda m: m[1] + value + m[2], card, count=1, flags=re.S)
        assert n == 1, pattern
    return card


def with_tags(card, slug, src):
    for coll, (cls, items) in src.items():
        tags = "".join(items[t] for t in tags_of(slug, coll) if t in items)
        filled = f'<div role="list" class="{cls}">{tags}</div>' if tags else ""
        m = re.search(rf'<div fs-cmsnest-collection="{coll}" fs-cmsnest-element="nest-target" class="[^"]*">', card)
        card = card[:m.end()] + filled + "</div>" + card[balanced(card, m.start()):]
    return card


def page(template, cards, next_page):
    start = LIST_OPEN.search(template).end()
    end = template.find(PAGINATION)
    list_end = template.rfind("</div>", start, end)
    body = "\n".join(cards)
    s = template[:start] + "\n" + body + "\n" + template[list_end:]
    s = PAGE_COUNT.sub("", s)
    s = NEST_SCRIPT.sub("", s)
    if next_page:
        s = NEXT.sub(lambda m: m[1] + next_page + m[2], s, count=1)
        s = PRERENDER.sub("", s)
    else:
        i = s.find(PAGINATION)
        s = s[:i] + s[balanced(s, i):]
        # Page 2 is where the catalogue loads the rest from. A visitor who opens it goes to the catalogue, which counts
        # all 845; Finsweet reads the page without following this.
        s = s.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n    <meta http-equiv="refresh" content="0; url=buy-historic-prints.html" />', 1)
    return s


def lazy(card):
    return card.replace('loading="eager" alt="" class="cms-print-main-img"', 'loading="lazy" alt="" class="cms-print-main-img"')


def moved(n):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Buy Historic Artwork</title>
<meta content="width=device-width, initial-scale=1" name="viewport" />
<meta http-equiv="refresh" content="0; url=buy-historic-prints.html" />
</head>
<body>
<p>Page {n} of the catalogue is now part of <a href="buy-historic-prints.html">the full catalogue</a>.</p>
</body>
</html>
"""


def main():
    main_page = LIST_DIR / "buy-historic-prints.html"
    template = main_page.read_text(encoding="utf-8")
    order, seen = [], {}
    for p in [main_page] + [LIST_DIR / f"buy-historic-prints-page{n}.html" for n in range(1, LAST_PAGE + 1)]:
        if not p.exists() or ITEM not in p.read_text(encoding="utf-8"):
            continue
        for slug, card in cards_of(p):
            if slug not in seen:
                seen[slug] = card
                order.append(slug)
    prints = sorted(f.stem for f in PRINTS.glob("*.html"))
    like = seen[order[0]]
    for slug in prints:
        if slug not in seen:
            seen[slug] = new_card(slug, like)
            order.append(slug)
    order = [s for s in order if (PRINTS / f"{s}.html").exists()]
    src = sources(template)
    cards = [with_tags(seen[s], s, src) for s in order]
    cards = [c.replace('loading="lazy" alt="" class="cms-print-main-img"', 'loading="eager" alt="" class="cms-print-main-img"') for c in cards[:FIRST]] + [lazy(c) for c in cards[FIRST:]]

    # The query is Webflow's own, from the live store's addresses. Finsweet needs one to know this is page 1, or it
    # shows every print it loads; GitHub Pages ignores it and serves the page.
    first = page(template, cards[:FIRST], "buy-historic-prints-page2.html?139799cd_page=2")
    out = {
        main_page: first,
        LIST_DIR / "buy-historic-prints-page1.html": first,
        LIST_DIR / "buy-historic-prints-page2.html": page(template, cards[FIRST:], None),
    }
    for n in range(3, LAST_PAGE + 1):
        out[LIST_DIR / f"buy-historic-prints-page{n}.html"] = moved(n)
    out = {p: mount.fit(str(p.relative_to(ROOT)), s) for p, s in out.items()}  # as mount.py leaves them

    changed = [p for p, s in out.items() if not p.exists() or p.read_text(encoding="utf-8") != s]
    if "--check" in sys.argv:
        for p in changed:
            print(p.relative_to(ROOT))
    else:
        for p in changed:
            p.write_text(out[p], encoding="utf-8")
    print(f"{len(order)} prints; {len(changed)} of {len(out)} catalogue pages {'need a run' if '--check' in sys.argv else 'changed'}.")
    sys.exit(bool(changed and "--check" in sys.argv))


if __name__ == "__main__":
    main()
