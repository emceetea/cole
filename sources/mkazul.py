# «Cole Ligada Pautada Azul»: fuente de color (COLR/CPAL).
# Capas: franja central azul claro + líneas exteriores azules + letra (color del texto).
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL

SRC, OUT, INK = sys.argv[1], sys.argv[2], sys.argv[3]   # SRC = pautada (respaldo), INK = letras sin pauta
BAND = (220 / 255, 230 / 255, 242 / 255, 1.0)     # azul muy claro (franja)
LINE = (159 / 255, 180 / 255, 211 / 255, 1.0)     # azul de las líneas
FAM = sys.argv[4] if len(sys.argv) > 4 else "Cole Ligada Pautada Azul"
f = TTFont(SRC)
fi = TTFont(INK)
glyf, hmtx = f["glyf"], f["hmtx"]
order = list(f.getGlyphOrder())
XH = f["OS/2"].sxHeight
new_order = list(order)
bands, lines, layers = {}, {}, {}

def rect(p, x0, y0, x1, y1):
    p.moveTo((x0, y0)); p.lineTo((x0, y1)); p.lineTo((x1, y1)); p.lineTo((x1, y0)); p.closePath()

for g in order:
    adv = hmtx[g][0]
    if g == ".notdef" or adv <= 0:
        continue
    if adv not in bands:
        p = TTGlyphPen(None); rect(p, -3, 0, adv + 3, XH)
        n = "band.%d" % adv; glyf[n] = p.glyph(); hmtx[n] = (adv, 0); bands[adv] = n
        p = TTGlyphPen(None); rect(p, -3, 2 * XH - 5, adv + 3, 2 * XH + 5); rect(p, -3, -XH - 5, adv + 3, -XH + 5)
        n2 = "lines.%d" % adv; glyf[n2] = p.glyph(); hmtx[n2] = (adv, 0); lines[adv] = n2
        new_order += [n, n2]
    lay = [(bands[adv], 0), (lines[adv], 1)]
    gi = fi["glyf"][g]
    if gi.numberOfContours != 0:
        ink = g + ".ink"
        glyf[ink] = gi; hmtx[ink] = fi["hmtx"][g]; new_order.append(ink)
        lay.append((ink, 0xFFFF))
    layers[g] = lay
f.setGlyphOrder(new_order)
f["COLR"] = buildCOLR(layers, version=0)
f["CPAL"] = buildCPAL([[BAND, LINE]])
f["maxp"].numGlyphs = len(new_order)
if "post" in f: f["post"].formatType = 3.0
nm = f["name"]
ps = FAM.replace(" ", "") + "-Regular"
for r in nm.names:
    if r.nameID in (1, 4): r.string = FAM
    elif r.nameID == 6: r.string = ps
    elif r.nameID == 3: r.string = ps + ";1.000"
    elif r.nameID == 0: r.string = 'Copyright 2026 Santiago Expósito Jiménez, with Reserved Font Names "Cole Ligada", "Cole Ligada Pautada", "Cole Ligada Pautada Azul" and their Punteada variants.'
f.save(OUT)
print("ok", OUT, len(new_order))
