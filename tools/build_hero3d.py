"""Builds site/assets/hero3d.js from hero3d.src.js, embedding the glyph outlines of the site font.

    python tools/build_hero3d.py

The outlines (i h ∂ ψ t H from Alegreya Italic, OFL) are read from site/assets/fonts/alegreya-italic.woff2.
"""
import json
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

SITE = Path(__file__).resolve().parents[1] / 'site'

class Pen(BasePen):
    def __init__(self, gs): super().__init__(gs); self.c = []
    def _moveTo(self, p): self.c.append(['M', *(round(v, 1) for v in p)])
    def _lineTo(self, p): self.c.append(['L', *(round(v, 1) for v in p)])
    def _qCurveToOne(self, a, b): self.c.append(['Q', *(round(v, 1) for q in (a, b) for v in q)])
    def _curveToOne(self, a, b, c): self.c.append(['C', *(round(v, 1) for q in (a, b, c) for v in q)])
    def _closePath(self): self.c.append(['Z'])
    def _endPath(self): self.c.append(['Z'])

font = TTFont(SITE / 'assets/fonts/alegreya-italic.woff2')
gs, cmap = font.getGlyphSet(), font.getBestCmap()
glyphs = {}
for ch in 'ih∂ψtH':
    g = gs[cmap[ord(ch)]]; pen = Pen(gs); g.draw(pen)
    glyphs[ch] = {'adv': g.width, 'cmds': pen.c}
data = json.dumps({'upm': font['head'].unitsPerEm, 'glyphs': glyphs}, separators=(',', ':'), ensure_ascii=False)
src = (SITE / 'assets/hero3d.src.js').read_text(encoding='utf-8')
out = '/* Built from hero3d.src.js by tools/build_hero3d.py: do not edit by hand. */\n' + src.replace('/*GLYPHS*/null', data)
(SITE / 'assets/hero3d.js').write_text(out, encoding='utf-8')
print('wrote site/assets/hero3d.js', len(out), 'bytes')
