"""Builds site/assets/base.css, the one shared stylesheet of the pages that use the homepage's styles.

    python tools/build_css.py

Sources, in cascade order:
  1. the <style> blocks in the head of tools/src/home-source.html (fonts, tokens, layout, components);
  2. site/assets/sober.css (flat colours; still loaded on its own by the blog, legal and product pages);
  3. site/assets/site.css (Deep Tech pages: axes, product cards, roadmap, skip link...).
The file is only stripped of comments and blank lines, so the cascade is exactly the sources' cascade.
Pages pick it up through build_site.harden(), which replaces those inline blocks by
<link rel="stylesheet" href="/assets/base.css?v=<hash>">. Run it before build_site.py.
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'tools/src/home-source.html'
OUT = ROOT / 'site/assets/base.css'


def source_blocks():
    head = SRC.read_text(encoding='utf-8')
    head = head[:head.index('</head>')]
    return [b for b in re.findall(r'<style[^>]*>(.*?)</style>', head, re.S)]


def squeeze(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = css.replace('url("assets/', 'url("/assets/')
    return '\n'.join(line.strip() for line in css.splitlines() if line.strip())


def build():
    parts = [squeeze(b) for b in source_blocks()]
    parts += [squeeze((ROOT / 'site/assets' / f).read_text(encoding='utf-8')) for f in ('sober.css', 'site.css')]
    css = '/* Deep Quantum Science: shared styles, built by tools/build_css.py; edit the sources, not this file. */\n' + '\n'.join(parts) + '\n'
    OUT.write_text(css, encoding='utf-8')
    return css


def version():
    return hashlib.sha256(OUT.read_bytes()).hexdigest()[:10]


if __name__ == '__main__':
    css = build()
    print(f'wrote {OUT.relative_to(ROOT)} ({len(css.encode()):,} bytes, v={version()})')
