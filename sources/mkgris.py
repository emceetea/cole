# «Cole Ligada Gris» / «Cole Ligada Pautada Gris»: letra en gris claro para repasar (COLR/CPAL).
# Si el programa no admite color, se ve la letra normal en negro.
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
SRC, OUT, INK = sys.argv[1], sys.argv[2], sys.argv[3]   # SRC = respaldo (con o sin pauta), INK = letras sin pauta
PAUTA = len(sys.argv) > 4 and sys.argv[4] == "pauta"
GRIS = (185 / 255, 185 / 255, 185 / 255, 1.0)
f = TTFont(SRC); fi = TTFont(INK)
glyf, hmtx = f["glyf"], f["hmtx"]
order = list(f.getGlyphOrder()); new = list(order)
XH = f["OS/2"].sxHeight
LINES = [(2 * XH, 9), (XH, 13), (0, 13), (-XH, 9)]
lines, layers = {}, {}
for g in order:
    adv = hmtx[g][0]
    if g == ".notdef" or adv <= 0: continue
    lay = []
    if PAUTA:
        if adv not in lines:
            p = TTGlyphPen(None)
            for yc, w in LINES:
                y0, y1 = round(yc - w / 2), round(yc + w / 2)
                p.moveTo((-2, y0)); p.lineTo((-2, y1)); p.lineTo((adv + 2, y1)); p.lineTo((adv + 2, y0)); p.closePath()
            n = "plines.%d" % adv; glyf[n] = p.glyph(); hmtx[n] = (adv, 0); lines[adv] = n; new.append(n)
        lay.append((lines[adv], 0xFFFF))
    gi = fi["glyf"][g] if g in fi["glyf"] else None
    if gi is not None and gi.numberOfContours != 0:
        ink = g + ".gris"; glyf[ink] = gi; hmtx[ink] = fi["hmtx"][g]; new.append(ink)
        lay.append((ink, 0))
    if lay: layers[g] = lay
f.setGlyphOrder(new)
f["COLR"] = buildCOLR(layers, version=0)
f["CPAL"] = buildCPAL([[GRIS]])
f["maxp"].numGlyphs = len(new)
if "post" in f: f["post"].formatType = 3.0
f.save(OUT); print("ok", OUT, len(new))
