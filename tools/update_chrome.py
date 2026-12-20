"""Gives every existing page the navigation and footer of the Deep Tech site (specification V1.0).

    python tools/update_chrome.py

Pages built by tools/build_site.py already have them. The product pages keep their own call to action
(e.g. "Free trial"); the menu, the signature under the logo and the footer become the same everywhere.
Also used by tools/build_paper2talk_page.py.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_site import nav_links, FOOTER, SIGNATURE, harden  # noqa: E402

SKIP = {'index.html', 'google25dc491646750c89.html'}
SKIP_DIRS = {'technologies', 'products', 'research', 'services', 'company', 'investors', 'paper2talk'}


def chrome(html):
    html = re.sub(r'(<div class="links" id="nav-links">).*?(\n    </div>)', lambda m: m.group(1) + '\n' + nav_links() + m.group(2), html, count=1, flags=re.S)
    html = re.sub(r'(<a class="brand"[^>]*>(?:(?!</a>).)*?)<small>.*?</small>', lambda m: m.group(1) + '<small>' + SIGNATURE + '</small>', html, count=1, flags=re.S)
    html = re.sub(r'<footer>.*?</footer>', lambda m: FOOTER, html, count=1, flags=re.S)
    if '/assets/site.css' not in html and '/assets/base.css' not in html:
        html = html.replace('</head>', '<link rel="stylesheet" href="/assets/site.css?v=24">\n</head>', 1)
    return harden(html)


if __name__ == '__main__':
    for f in sorted((ROOT / 'site').rglob('*.html')):
        rel = f.relative_to(ROOT / 'site')
        if (len(rel.parts) == 1 and rel.name in SKIP) or rel.parts[0] in SKIP_DIRS:
            continue
        s = f.read_text(encoding='utf-8')
        n = chrome(s)
        if n != s:
            f.write_text(n, encoding='utf-8'); print('updated', rel)
        else:
            print('unchanged', rel)
