# Ajustes para Windows/Word: juego de caracteres, estilo Regular, fechas, gasp, nombre <=31
import sys, time
from fontTools.ttLib import TTFont, newTable
from fontTools.misc.timeTools import timestampFromString, timestampNow
src, dst, fam = sys.argv[1], sys.argv[2], sys.argv[3]
style = sys.argv[4] if len(sys.argv) > 4 else "Regular"
import unicodedata
ascii_ = lambda t: unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode()
VER = "1.003"
f = TTFont(src)
o = f['OS/2']
if o.version < 1: o.version = 1
o.ulCodePageRange1 = (1 << 0) | (1 << 29)   # Latin 1 + Macintosh
o.ulCodePageRange2 = 0
o.fsSelection = (o.fsSelection & ~0b1100001) | (0x20 if style == "Bold" else 0x40)
o.usWeightClass = 700 if style == "Bold" else 400
o.achVendID = "SEJ "
o.recalcUnicodeRanges(f)
h = f['head']; now = timestampNow()
h.created = h.modified = now; h.macStyle = 1 if style == "Bold" else 0
h.fontRevision = float(VER)
g = newTable('gasp'); g.gaspRange = {0xFFFF: 0x000F}; f['gasp'] = g
ps = ascii_(fam).replace(" ", "") + "-" + style
full = fam if style == "Regular" else fam + " " + style
n = f['name']
AUTOR = "Santiago Expósito Jiménez"
LIC = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"
n.removeNames(nameID=7)
# métricas al estilo de Google Fonts
o = f["OS/2"]; hh = f["hhea"]
if o.version < 4: o.version = 4
o.fsSelection |= (1 << 7)
o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = hh.ascent, hh.descent, 0; hh.lineGap = 0
gl = f["glyf"]; on = [x for x in f.getGlyphOrder() if gl[x].numberOfContours]
o.usWinAscent = max(o.usWinAscent, max(gl[x].yMax for x in on)); o.usWinDescent = max(o.usWinDescent, -min(gl[x].yMin for x in on))
for rec in list(n.names):
    if rec.nameID in (0, 1, 2, 3, 4, 5, 6, 16, 17): n.removeNames(nameID=rec.nameID)
for pid, eid, lid in ((3, 1, 0x409), (1, 0, 0)):
    n.setName("Copyright 2026 The Cole Project Authors (https://github.com/emceetea/cole)", 0, pid, eid, lid)
    n.setName(AUTOR, 8, pid, eid, lid); n.setName(AUTOR, 9, pid, eid, lid)
    n.setName("https://github.com/emceetea/cole", 11, pid, eid, lid); n.setName("https://github.com/emceetea", 12, pid, eid, lid)
    n.setName(LIC, 13, pid, eid, lid); n.setName("https://openfontlicense.org", 14, pid, eid, lid)
    n.setName(fam, 1, pid, eid, lid)
    n.setName(style, 2, pid, eid, lid)
    n.setName(f"{ps};{VER}", 3, pid, eid, lid)
    n.setName(full, 4, pid, eid, lid)
    n.setName(f"Version {VER}", 5, pid, eid, lid)
    n.setName(ps, 6, pid, eid, lid)
assert len(fam) <= 31, fam
f.save(dst)
