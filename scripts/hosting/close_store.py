#!/usr/bin/env python3
"""Close the print store: every print page's buy button reads "Unavailable" and opens nothing, and no Square link is left.

Sean archived the Square items on 2026-12-17. Safe to run twice.
  python3 scripts/hosting/close_store.py [file.html ...]     with no file: every page that has a buy button,
                                                          and the rescue's unlabeled copies
"""
import re
import subprocess
import sys

# \s* because three pages came through the rescue with their tags on separate lines.
BUY = re.compile(
    r'<div\s+data-hover="false"\s+data-delay="0"(?P<style>\s+style="[^"]*")?\s+class="(?P<kind>nav-buy-link|request-nav-buy-link)\s+w-dropdown"\s*>\s*'
    r'<div\s+class="buy-drop-toggle\s+w-dropdown-toggle"\s*>\s*<div\s+class="(?:buy-yes|request-buy)"\s*>\s*(?:BUY|REQUEST\s+TO\s*<br\s*/?>\s*BUY\s+NOW)\s*</div>\s*</div>\s*'
    r'<nav\s+class="[^"]*buy-drop-list\s+w-dropdown-list"\s*>.*?</nav>\s*</div>', re.S)


def closed(m):
    # The Webflow dropdown's look without its behavior: no w-dropdown classes, so nothing opens.
    return (f'<div{m["style"] or ""} class="{m["kind"]}" aria-disabled="true">'
            f'<div class="buy-drop-toggle" style="cursor:default;color:#222"><div class="request-buy">UNAVAILABLE</div></div></div>')


files = sys.argv[1:] or subprocess.run(['git', 'grep', '-l', '-E', 'nav-buy-link|square\\.link', '--', '*.html', 'assets/unlabeled-files'],
                                       capture_output=True, text=True).stdout.splitlines()
changed = buttons = 0
for f in files:
    s = open(f, encoding='utf-8', newline='').read()
    new, n = BUY.subn(closed, s)
    if new != s:
        open(f, 'w', encoding='utf-8', newline='').write(new)
        changed, buttons = changed + 1, buttons + n
print(f'{changed} pages, {buttons} buttons')
