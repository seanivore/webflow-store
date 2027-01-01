# ArtMovementMuseum Print Store

A static archive of the ArtMovementMuseum print store and the Summer 2024 fashion lookbook, rescued from a Webflow export in April 2025. The store is live at [ai.august.style/art-print-store/original-edition](https://ai.august.style/art-print-store/original-edition), and the lookbook at [ai.august.style/fashion-lookbooks/original-edition](https://ai.august.style/fashion-lookbooks/original-edition).

## What It Was

  - ArtMovementMuseum sold generated art prints that teach art history through visual immersion.
  - The store offered 845 single-edition prints across 20+ art movements, with filters for movement, feel, look, and print size. The same prints sold on Etsy and Instagram Shop.
  - Make.com scenarios ran the listings from Notion databases. Vision and language models wrote each product description and SEO title, and the scenarios pushed them to the Webflow store, Etsy, and Instagram Shop.
  - The site also holds the Summer 2024 fashion lookbook: 42 pages of AI-generated photoshoots, reworked by hand in Photoshop and styled for 12 personality archetypes.

## What's Here

  + 1,109 HTML pages
    - `understand-trends/buy-historic-artwork/original-single-edition-prints/`: 845 print pages
    - `understand-trends/buy-historic-artwork/original-print-series/`: 75 series pages
    - `understand-trends/buy-historic-artwork/shop-prints-by-aesthetic/`: 71 filter pages
    - `art-movement-museum/`: the catalogue, which lists all 845 prints (see below)
    - `fashion/lookbook/`: 42 lookbook pages
    - `index.html`, `about.html`, `contact.html`, and `legal-privacy-terms.html`
  - `assets/images/`: about 2,900 images, all local
  - `scripts/rescue/`: the 11 repair scripts, explained by group in their own README
  - `scripts/hosting/`: fits the pages to their addresses on the portfolio

## The Rescue

The Webflow export arrived without working images or styles. Webflow had stripped the ID prefixes from the image file names, so the pages' references no longer matched the files. Pages in the nested sections resolved their paths from the wrong depth and previewed without CSS.

11 Python scripts fixed it in one day, April 15, 2025. They repaired the image paths and ID prefixes, corrected relative paths by folder depth, and fixed the navigation menus, including the lookbook's.

A November 2026 cleanup made two more repairs. It copied the logo and social icons into the folder the pages load them from. And the 42 lookbook pages now show their content as it loads; before, each page's `<body>` waited on a Webflow fade-in that no longer runs.

The same cleanup removed the AdSense units, because the account is inactive. Lookbook images below the first screen now load lazily.

In December 2026, `scripts/hosting/rebuild_catalogue.py` rebuilt the catalogue from the print pages. The export had split it over 72 pages that its scripts could no longer join, so the store counted 12 prints and its movement and feel filters came up empty. The catalogue now counts all 845, four of which no list had, and every filter searches them all. Its first page shows 12 and loads the rest from page 2; pages 3 to 71 send a visitor to the catalogue.

This was one of three Webflow exports rescued the same way. Across the three, 55 Python scripts brought back 1,326 pages:

| Site                                 | Repo            | Scripts | Pages |
| ------------------------------------ | --------------- | ------- | ----- |
| 2023 portfolio                       | `webflow-2023`  | 16      | 75    |
| ArtMovementMuseum store and lookbook | `webflow-store` | 11      | 1,109 |
| Astrofluenced                        | `astrofluenced` | 28      | 142   |

A Framer CMS export from the same pipeline, `framer-cms-lookbook`, holds 499 pages and needed no scripts.

## Where It Serves

GitHub Pages serves this repo's pages at `seanivore.github.io/webflow-store`, and the CDN serves a copy of its images from `cdn.august.style/media/sites/webflow-store/`. The portfolio (`360-design`) proxies both by rewrite:

  - `/art-print-store/original-edition`: the store, from `index.html`
  - `/fashion-lookbooks/original-edition`: the lookbook, from `fashion/lookbook/summer-2024-cover.html`

`scripts/hosting/mount.py` fits the pages to those addresses, from `scripts/hosting/mount.json`. Run it after editing or adding a page; `--check` lists what it would change.

  - The front page and the 42 lookbook pages link by absolute path, so they look unstyled in a local preview. Every other page previews as usual.
  - Links the rescue left pointing at the wrong path are repaired when the file they meant is in the repo.
  - Each page's canonical link names its address on `ai.august.style`.

After adding an image, run `scripts/hosting/upload_media.sh`. GitHub Pages alone isn't enough for the images: about 1 cold request in 300 came back as a 503 (December 2026).

## Run It Locally

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000/about.html`. Locally, open pages by their `.html` names. GitHub Pages also serves them without the extension. The repo is about 1.3 GB, almost all of it images.

## Status

Archived. ArtMovementMuseum ran from January 2024 to June 2025. This copy keeps the store and the lookbook as they were.
