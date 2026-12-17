"""Share images (1200 x 630) and the square logo, in the site's design: black, lime, Inter, the three-level mark.

    python tools/build_og.py      (needs Playwright with Chromium)

Writes site/assets/og/{home,manuscript,blog}.jpg and site/assets/logo.png / logo.webp (512 px, used by the
structured data). The article images under site/assets/og/*-hero.jpg are stills of the videos and are not touched.
"""
import asyncio
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_site  # noqa: E402

FONT = 'data:font/woff2;base64,' + base64.b64encode((ROOT / 'site/assets/fonts/inter.woff2').read_bytes()).decode()
MARK = build_site.MARK_SVG.replace(' aria-hidden="true"', '')
CSS = f"""@font-face{{font-family:I;src:url({FONT});font-weight:100 900}}
*{{margin:0;box-sizing:border-box}}body{{background:#000;color:#fff;font-family:I,sans-serif}}
.mark .lev{{stroke:#cdff3d;stroke-width:5.5}}.mark .dia{{stroke:#fff;stroke-width:1.4;stroke-dasharray:3 4;opacity:.4}}.mark .st{{fill:#fff}}
.card{{width:1200px;height:630px;position:relative;overflow:hidden;padding:72px 80px}}
.brand{{display:flex;align-items:center;gap:18px;font:700 30px/1 I;letter-spacing:-.03em}}
h1{{margin-top:92px;font:700 76px/1.0 I;letter-spacing:-.045em;max-width:12.5em}}h1 em{{font-style:normal;color:#cdff3d}}
p{{margin-top:22px;font:400 30px/1.3 I;color:#d9d9d9;max-width:22em}}
.foot{{position:absolute;left:80px;bottom:60px;font:700 26px/1 I;color:#cdff3d;letter-spacing:-.02em}}
.bar{{position:absolute;left:0;right:0;top:0;height:8px;background:#cdff3d}}
.narrow h1{{font-size:64px;max-width:640px}}.narrow p{{max-width:600px}}
.fig{{position:absolute;right:-60px;top:70px;width:520px;height:520px;object-fit:cover;
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 40%);mask-image:linear-gradient(90deg,transparent,#000 40%)}}
.shot{{position:absolute;right:70px;top:150px;width:300px;border-radius:12px;border:1px solid #333}}"""


def img(path):
    return 'data:image/' + path.suffix[1:].replace('jpg', 'jpeg') + ';base64,' + base64.b64encode(path.read_bytes()).decode()


def card(title, lead, foot, right=''):
    return f'''<div class="card{' narrow' if 'fig' in right else ''}"><div class="bar"></div>{right}<div class="brand">{MARK.replace('width="36" height="36"', 'width="64" height="64"')}Deep Quantum Science</div>
<h1>{title}</h1><p>{lead}</p><div class="foot">{foot}</div></div>'''


async def main():
    from playwright.async_api import async_playwright
    fig = img(ROOT / 'site/assets/figures/lzs-interference.webp')
    shot = ROOT / 'tools/src/og-manuscript-shot.jpg'
    pages = {
        'home': card('From fundamental physics to <em>working technology.</em>',
                     'Scientific software and quantum technology, built on our own research.',
                     'deep-quantum-science.com', f'<img class="fig" src="{fig}">'),
        'manuscript': card('DeepQ <em>Manuscript</em>', 'Word ⇄ LaTeX, locally on Windows.', 'Free trial, licence 29,99 €',
                           f'<img class="shot" src="{img(shot)}">' if shot.exists() else ''),
        'blog': card('<em>Insights</em>', 'Quantum physics and AI, explained with real simulations.', 'deep-quantum-science.com/blog'),
    }
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        for name, body in pages.items():
            await pg.set_content(f'<html><head><style>{CSS}</style></head><body>{body}</body></html>')
            await pg.wait_for_timeout(200)
            await pg.screenshot(path=str(ROOT / f'site/assets/og/{name}.jpg'), type='jpeg', quality=88)
        sq = await b.new_page(viewport={'width': 512, 'height': 512})
        await sq.set_content(f'<html><head><style>{CSS}</style></head><body style="display:grid;place-items:center;height:512px">'
                             + MARK.replace('width="36" height="36"', 'width="420" height="420"') + '</body></html>')
        await sq.screenshot(path=str(ROOT / 'site/assets/logo.png'))
        await b.close()
    from PIL import Image
    Image.open(ROOT / 'site/assets/logo.png').save(ROOT / 'site/assets/logo.webp', quality=90)
    print('share images and logo written')


if __name__ == '__main__':
    asyncio.run(main())
