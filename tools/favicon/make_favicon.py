"""L monogram favicon: the Source Serif 4 'L' (semibold, display optical size) as an outline path,
centred on a forest-green rounded square. Writes favicon-l.svg plus PNG fallbacks."""
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import decompress
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
import io, subprocess

import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, '..', '..', 'src', 'assets', 'fonts', 'source-serif-4-latin-opsz-normal.woff2')
buf = io.BytesIO(); decompress(open(src, 'rb'), buf); buf.seek(0)
font = TTFont(buf)
print({a.axisTag: (a.minValue, a.maxValue) for a in font['fvar'].axes})
inst = instancer.instantiateVariableFont(font, {'wght': 660, 'opsz': 48})
gs = inst.getGlyphSet()
name = inst.getBestCmap()[ord('L')]
bp = BoundsPen(gs); gs[name].draw(bp); x0, y0, x1, y1 = bp.bounds
pen = SVGPathPen(gs); gs[name].draw(pen)
d = pen.getCommands()
S = 64                       # icon size
h = 41                       # glyph cap height in icon units
k = h / (y1 - y0)
w = (x1 - x0) * k
tx = (S - w) / 2 - x0 * k + 0.6   # nudge right: the L's weight sits on its stem
ty = (S + h) / 2 + y0 * k
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}">'
       f'<rect width="{S}" height="{S}" rx="13" fill="#446c53"/>'
       f'<path fill="#f4f5f2" transform="translate({tx:.2f} {ty:.2f}) scale({k:.5f} {-k:.5f})" d="{d}"/></svg>')
open(os.path.join(HERE, '..', '..', 'src', 'favicon-l.svg'), 'w').write(svg)  # PNGs: rsvg-convert -w 32 / -w 180 (square corners)
print(len(svg), 'bytes; glyph', name, (x0, y0, x1, y1))
