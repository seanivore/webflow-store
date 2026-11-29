# Rescue Scripts

The scripts that repaired the ArtMovementMuseum Webflow export on April 15, 2025. They're kept as a record of the rescue. They ran once, from the repo root. `fix_navigation_links.py` hard-codes a path from the original machine.

## Image Paths

  - `fix_hex_id_prefixes.py`: match image references to the real files, after Webflow stripped the ID prefixes from their names
  - `replace_image_paths.py`: remove ID prefixes left in image URLs, and rebuild each page's relative path to the image
  - `fix_image_paths.py`, `fix_image_paths_v2.py`: fix malformed URLs such as `https://./index.html/`, and relative image paths
  - `fix_nested_image_paths.py`: correct relative paths by each page's folder depth
  - `fix_html_references.py`: remove `./index.html-` prefixes from asset references

## Navigation

  - `fix_navigation_links.py`: fix home links and absolute local paths in deeply nested pages
  - `fix_lookbook_navigation.py`: fix the lookbook's dropdown menus, button by button
  - `fix_full_site_home_button.py`, `fix_full_site_home_button_preserve.py`: fix only the lookbook's Full Site > Home Page link; the second version keeps every other attribute as it was

## Tracker Filter

  - `filter_scripts.py` and `replacements.txt`: a git-history filter written to strip the Meta Pixel and Google tag scripts from every page. It was never applied, so the pages still carry both.
