import sys, curvefit, os, math, numpy as np, cv2
from scipy import ndimage
from skimage import measure
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
import importlib, direction
glyphs = importlib.import_module(os.environ.get("MOD", "glyphs"))
STYLE = os.environ.get('STYLE', 'solid')
WALL = float(os.environ.get('WALL', 14))
G = glyphs.G
F = float(sys.argv[2]) if len(sys.argv) > 2 else 0.9     # escala final
PEN = float(sys.argv[3]) if len(sys.argv) > 3 else 40     # grosor en unidades de diseño
S = 3.0
WX = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
OUT = sys.argv[1]
CURVES = os.environ.get('CURVES', '1') == '1'

NLEV = 20
THIN = float(os.environ.get("THIN", 0.90))      # grosor de los rabitos de unión respecto a la letra
def join_radii(ch, st_t, adv):
    if not (ch.isalpha() and ch.islower()) or STYLE != "solid" or getattr(glyphs, "J", None) is None or os.environ.get("MOD", "glyphs") != "glyphs":
        return None
    Jt = glyphs.J * SY + OY; A_ = adv * WX
    dj = np.array([glyphs.DJ[0], glyphs.DJ[1] * SY]); dj /= np.hypot(*dj)
    R = PEN / 2; out = []
    def portion(a):        # longitud del tramo que sigue la dirección de unión desde el punto a[0]
        cum = 0.0; ref = None
        for i in range(1, len(a)):
            v = a[i] - a[i - 1]; L = np.hypot(*v)
            if L < 1e-6: continue
            v = v / L
            if ref is None: ref = v
            if np.dot(v, ref) < math.cos(math.radians(30)): break
            cum += L
            if cum > 170: break
        return cum
    for s_ in st_t:
        a = np.array(s_, float)
        if len(a) < 2: out.append(None); continue
        cum = np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]
        r = np.full(len(a), R)
        def apply(sdist, Lj):
            if Lj < 20: return np.ones_like(sdist)
            t = np.clip((sdist - 0.45 * Lj) / (0.55 * Lj), 0, 1)
            t = t * t * (3 - 2 * t)
            return THIN + (1 - THIN) * t
        if math.hypot(a[0][0], a[0][1] - Jt) < 3:
            Lj = portion(a)
            r = np.minimum(r, R * apply(cum, Lj))
        if math.hypot(a[-1][0] - A_, a[-1][1] - Jt) < 3:
            Lj = portion(a[::-1])
            r = np.minimum(r, R * apply(cum[-1] - cum, Lj))
        out.append(None if np.all(r >= R - 1e-9) else r)
    return out
def outline(strokes, cut=None, radii=None):
    pts = np.vstack([np.array(s, float) for s in strokes])
    pad = PEN
    x0, y0 = pts.min(0) - pad; x1, y1 = pts.max(0) + pad
    W = int((x1 - x0) * S) + 3; H = int((y1 - y0) * S) + 3
    R = PEN / 2
    if radii is None:
        radii = [None] * len(strokes)
    # trazos de grosor constante: transformada de distancia; tramos que se afinan: suma exacta de discos
    img = np.zeros((H, W), np.uint8); tapered = []
    for st_, rr in zip(strokes, radii):
        a = np.array([((p[0] - x0) * S, (y1 - p[1]) * S) for p in st_])
        if rr is None:
            cv2.polylines(img, [(a * 16).astype(np.int32)], False, 1, 1, cv2.LINE_8, shift=4); continue
        rr = np.asarray(rr)
        full = rr >= R - 1e-6
        for i in range(len(a) - 1):
            if full[i] and full[i + 1]:
                cv2.polylines(img, [(a[i:i + 2] * 16).astype(np.int32)], False, 1, 1, cv2.LINE_8, shift=4)
            else:
                L = np.hypot(*(a[i + 1] - a[i])); n = max(2, int(L / 1.0) + 1)
                t = np.linspace(0, 1, n)[:, None]
                tapered.append(np.c_[a[i] + (a[i + 1] - a[i]) * t, (rr[i] + (rr[i + 1] - rr[i]) * t[:, 0]) * S])
    field = R * S - ndimage.distance_transform_edt(img == 0) if img.any() else np.full((H, W), -1e9)
    if tapered:
        P = np.vstack(tapered); m = int(R * S) + 3
        for px, py, pr in P:
            xa, xb = max(0, int(px) - m), min(W, int(px) + m + 1); ya, yb = max(0, int(py) - m), min(H, int(py) + m + 1)
            yy, xx = np.mgrid[ya:yb, xa:xb]
            loc = pr - np.hypot(xx - px, yy - py)
            field[ya:yb, xa:xb] = np.maximum(field[ya:yb, xa:xb], loc)
    if STYLE == "hollow":
        d = R * S - field
        field = np.minimum(field, d - (PEN / 2 - WALL) * S)
        if cut is not None:      # corte limpio en las uniones (x=0 y x=avance, a la altura de la unión)
            xs = np.arange(W) / S + x0; ys = y1 - np.arange(H) / S
            XX, YY = np.meshgrid(xs, ys)
            band = np.abs(YY - cut[1]) < PEN * 1.2
            field = np.where(band & ((XX < 0) & cut[2] | (XX > cut[0]) & cut[3]), -1.0, field)
    cs = measure.find_contours(field, 0.0)
    out = []
    for c in cs:
        c = measure.approximate_polygon(c, tolerance=0.35)
        if len(c) < 4: continue
        p = np.c_[c[:, 1] / S + x0, y1 - c[:, 0] / S]
        if np.allclose(p[0], p[-1]): p = p[:-1]
        out.append(p)
    res = []
    for i, c in enumerate(out):
        a = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
        depth = sum(1 for j, o in enumerate(out) if i != j and cv2.pointPolygonTest(
            o.astype(np.float32).reshape(-1, 1, 2), (float(c[0, 0]), float(c[0, 1])), False) > 0)
        cw = depth % 2 == 0
        if (a < 0) != cw: c = c[::-1]
        res.append(c * F)
    return res

order = [".notdef", "space", "nbspace"]
cmap = {32: "space", 160: "nbspace"}
glyf = {}; hmtx = {}
PMODE = os.environ.get("PAUTA", "")
PAUTA = PMODE != ""
XH = glyphs.X * F
# (centro, grosor) de las cuatro líneas: techo, altura x, base y suelo (franjas iguales)
LINES = {'2': [(XH, 13), (0, 13)], 'B': [(0, 13)]}.get(PMODE, [(2 * XH, 9), (XH, 13), (0, 13), (-XH, 9)])
def add_lines(pen, adv):
    if not PAUTA or adv <= 0: return
    for yc, w in LINES:
        y0, y1 = round(yc - w / 2), round(yc + w / 2)
        pen.moveTo((0, y0)); pen.lineTo((0, y1)); pen.lineTo((adv, y1)); pen.lineTo((adv, y0)); pen.closePath()
def name_for(ch):
    return "uni%04X" % ord(ch)
pen = TTGlyphPen(None)
for x0, y0, x1, y1 in [(50, 0, 450, 700), (100, 50, 400, 650)]:
    pass
# .notdef: rectángulo hueco
pen.moveTo((50, 0)); pen.lineTo((50, 700)); pen.lineTo((450, 700)); pen.lineTo((450, 0)); pen.closePath()
pen.moveTo((100, 50)); pen.lineTo((400, 50)); pen.lineTo((400, 650)); pen.lineTo((100, 650)); pen.closePath()
glyf[".notdef"] = pen.glyph(); hmtx[".notdef"] = (500, 50)
for n in ("space", "nbspace"):
    p0 = TTGlyphPen(None); add_lines(p0, round(400 * F))
    glyf[n] = p0.glyph(); hmtx[n] = (round(400 * F), 0)
DOTS = os.environ.get("DOTS") == "1" or STYLE in ("dots", "start", "arrows", "half")
STEP = float(os.environ.get("STEP", 78))   # distancia entre puntos (unidades finales)
RD = float(os.environ.get("RD", 17))       # radio del punto
def circle(cx, cy, r, n=20):
    # sentido horario (contorno exterior TrueType)
    return np.array([(cx + r * math.cos(-2 * math.pi * i / n), cy + r * math.sin(-2 * math.pi * i / n)) for i in range(n)])
def cw(poly):
    a = np.array(poly, float)
    ar = 0.5 * np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
    return a[::-1] if ar > 0 else a
RS = float(os.environ.get("RS", 36))     # radio del punto de inicio
def arrow(p, t, r):
    t = np.array(t) / (np.hypot(*t) or 1); n = np.array([-t[1], t[0]])
    tip = p + t * r * 1.5; b = p - t * r * 0.6
    return cw([tip, b + n * r * 1.15, b + t * r * 0.25, b - n * r * 1.15])
def cut_half(strokes_t):
    """Media letra: se conserva la primera mitad del recorrido."""
    L = [np.hypot(*np.diff(np.array(st, float), axis=0).T).sum() for st in strokes_t]
    lim = sum(L) * 0.5; out = []; acc = 0
    for st, l in zip(strokes_t, L):
        if acc >= lim: break
        if acc + l <= lim: out.append(st); acc += l; continue
        a = np.array(st, float); seg = np.hypot(*np.diff(a, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)])
        k = np.searchsorted(cum, lim - acc); part = [tuple(q) for q in a[:max(k, 2)]]
        out.append(part); break
    return out
CUR = ''
def dotted(strokes_t):
    """Convierte cada trazo en una fila de puntos equidistantes; los trazos muy pequeños
    (puntos de la i, de los signos...) se dejan macizos."""
    out_dots, solid, placed = [], [], []
    starts = []
    TOT = sum(np.hypot(*np.diff(np.array(st, float), axis=0).T).sum() for st in strokes_t
              if (np.array(st).max(0) - np.array(st).min(0)).max() >= 70); acc = 0; lastfar = None
    for si, st in enumerate(strokes_t):
        a = np.array(st, float)
        ext = (a.max(0) - a.min(0)).max()
        if ext < 70:
            solid.append(st); continue
        s0 = a[0]
        entry = abs(s0[0]) < 6 and abs(s0[1] - (glyphs.J * SY + OY)) < 8
        if (STYLE in ("start", "arrows", "half") and si not in direction.NOSTART.get(CUR, ())
                and CUR.isalnum() and not (CONT and entry)):
            if not any(math.hypot(s0[0] - q[0], s0[1] - q[1]) < 30 for q in starts):
                starts.append((s0[0], s0[1]))
                out_dots.append(circle(s0[0] * F, s0[1] * F, RS))
                placed.append((s0[0], s0[1]))
        seg = np.hypot(*np.diff(a, axis=0).T)
        L = seg.sum()
        if L < 1: continue
        n = max(1, int(round(L / STEP)))
        cum = np.concatenate([[0], np.cumsum(seg)])
        for k in range(n + 1):
            d = L * k / n
            far = STYLE == "half" and acc + d > TOT * 0.5
            i = min(np.searchsorted(cum, d, side="right") - 1, len(seg) - 1)
            t = (d - cum[i]) / seg[i] if seg[i] > 0 else 0
            p = a[i] + (a[i + 1] - a[i]) * t
            # en los tramos que se repasan (subir y bajar por el mismo palo) no se repiten puntos
            if any(math.hypot(p[0] - q[0], p[1] - q[1]) < STEP * 0.62 for q in placed):
                continue
            if far and lastfar is not None and math.hypot(p[0] - lastfar[0], p[1] - lastfar[1]) < STEP * 1.3:
                continue
            if starts and any(math.hypot(p[0] - q[0], p[1] - q[1]) < RS + RD + 22 for q in starts):
                continue
            placed.append((p[0], p[1]))
            if STYLE == "arrows" and CUR.isalnum() and k % 4 == 2 and k < n - 1:
                j = min(i + 1, len(a) - 1); t = a[j] - a[max(i, 0)]
                if np.hypot(*t) < 1e-6: t = a[-1] - a[0]
                out_dots.append(arrow(p * F, t, RD * 1.75))
            elif far:
                lastfar = (p[0], p[1]); out_dots.append(circle(p[0] * F, p[1] * F, RD * 0.62, 14))
            else:
                out_dots.append(circle(p[0] * F, p[1] * F, RD))
        acc += L
    return out_dots, solid

SY = (glyphs.X - PEN) / glyphs.X; OY = PEN / 2

def densify(st, corner=32, step=1.5):
    """Suaviza el esqueleto (spline de Catmull-Rom centrípeta) respetando las esquinas reales."""
    a = np.array(st, float)
    keep = np.r_[True, np.hypot(*np.diff(a, axis=0).T) > 1e-6]; a = a[keep]
    if len(a) < 3: return [tuple(p) for p in a]
    cuts = [0]
    for i in range(1, len(a) - 1):
        u = a[i] - a[i - 1]; v = a[i + 1] - a[i]
        c = np.dot(u, v) / (np.hypot(*u) * np.hypot(*v) + 1e-12)
        if math.degrees(math.acos(max(-1, min(1, c)))) > corner: cuts.append(i)
    cuts.append(len(a) - 1)
    out = [a[0]]
    for i0, i1 in zip(cuts[:-1], cuts[1:]):
        P = a[i0:i1 + 1]
        if len(P) < 3:
            out.append(P[-1]); continue
        Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        for k in range(1, len(Q) - 2):
            p0, p1, p2, p3 = Q[k - 1], Q[k], Q[k + 1], Q[k + 2]
            t0 = 0; t1 = t0 + max(np.hypot(*(p1 - p0)), 1e-6) ** .5; t2 = t1 + max(np.hypot(*(p2 - p1)), 1e-6) ** .5; t3 = t2 + max(np.hypot(*(p3 - p2)), 1e-6) ** .5
            n = max(2, int(np.hypot(*(p2 - p1)) / step) + 1)
            for t in np.linspace(t1, t2, n)[1:]:
                A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
                A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
                A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
                B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
                B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
                out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    return [tuple(p) for p in out]
EXT = float(os.environ.get("EXT", 26))   # solape de los rabitos más allá del borde de la letra
def overlap_joins(st_t, rad, adv):
    """Prolonga en línea recta (dirección de unión) la entrada y la salida, para que dos letras
    vecinas dibujen exactamente el mismo trazo en la zona de unión y no quede muesca."""
    Jt = glyphs.J * SY + OY; A_ = adv * WX
    dj = np.array([glyphs.DJ[0], glyphs.DJ[1] * SY]); dj /= np.hypot(*dj)
    R = PEN / 2; out_s, out_r = [], []
    rad = rad if rad is not None else [None] * len(st_t)
    for s_, r_ in zip(st_t, rad):
        s_ = list(s_); r_ = None if r_ is None else list(r_)
        if len(s_) > 1 and math.hypot(s_[-1][0] - A_, s_[-1][1] - Jt) < 3:
            t = next(np.subtract(s_[-1], q) for q in s_[-2::-1] if math.hypot(q[0] - s_[-1][0], q[1] - s_[-1][1]) > 1.5)
            t = t / np.hypot(*t)
            if np.dot(t, dj) > math.cos(math.radians(12)):      # solo si ya llega en la dirección de unión
                p = np.array(s_[-1]) + dj * EXT; s_.append(tuple(p))
                if r_ is not None: r_.append(r_[-1])
                out_s.append(s_); out_r.append(r_); continue
        out_s.append(s_); out_r.append(r_)
    return out_s, (out_r if any(r is not None for r in out_r) else None)

CONT = False; OPEN_L = OPEN_R = False
def make(ch, strokes, adv):
    global CUR
    strokes = direction.fix(ch, strokes); CUR = ch
    st_t = [densify([(p[0] * WX, p[1] * SY + OY) for p in st]) for st in strokes]
    cut = None
    if STYLE == "hollow":
        Jt = glyphs.J * SY + OY; A = adv * WX; L0 = R0 = False
        for st in st_t:
            if OPEN_L and math.hypot(st[0][0], st[0][1] - Jt) < 3:
                t = next(np.subtract(q, st[0]) for q in st[1:] if math.hypot(q[0]-st[0][0], q[1]-st[0][1]) > 2); t = t / np.hypot(*t); st.insert(0, tuple(np.array(st[0]) - t * PEN)); L0 = True
            if OPEN_R and math.hypot(st[-1][0] - A, st[-1][1] - Jt) < 3:
                t = next(np.subtract(st[-1], q) for q in st[-2::-1] if math.hypot(q[0]-st[-1][0], q[1]-st[-1][1]) > 2); t = t / np.hypot(*t); st.append(tuple(np.array(st[-1]) + t * PEN)); R0 = True
        cut = (A, Jt, L0, R0)
    if DOTS and ch not in set(".,;:…·"):
        dts, solid = dotted(st_t)
        cont = dts + (outline(solid) if solid else [])
    else:
        rad = join_radii(ch, st_t, adv) if THIN < 1 else None
        if STYLE == "solid" and ch.isalpha() and ch.islower() and os.environ.get("MOD", "glyphs") == "glyphs":
            st_t, rad = overlap_joins(st_t, rad, adv)
        cont = outline(st_t, cut, rad)
    p = TTGlyphPen(None)
    for c in cont:
        if CURVES:
            curvefit.draw(p, c)
        else:
            p.moveTo(tuple(int(round(v)) for v in c[0]))
            for q in c[1:]: p.lineTo(tuple(int(round(v)) for v in q))
            p.closePath()
    add_lines(p, round(adv * WX * F))
    return p.glyph()
LOWER = []
LO = []
for ch, (strokes, adv, _) in G.items():
    if len(ch) != 1 or ord(ch) < 33: continue
    if ch in ("ı", "ȷ"): n = {"ı": "dotlessi", "ȷ": "uni0237"}[ch]
    else: n = name_for(ch)
    CONT = False
    glyf[n] = make(ch, strokes, adv)
    order.append(n); cmap[ord(ch)] = n
    hmtx[n] = (round(adv * WX * F), 0)
    if STYLE in ("start", "arrows", "half") and ch.isalpha() and ch.islower():
        CONT = True
        glyf[n + ".c"] = make(ch, strokes, adv); order.append(n + ".c")
        hmtx[n + ".c"] = hmtx[n]; LOWER.append(n)
    if STYLE in ("solid", "dots") and ch in getattr(glyphs, "G_ALT", {}):
        a_st, a_adv, _ = glyphs.G_ALT[ch]
        glyf[n + ".lo"] = make(ch, a_st, a_adv); order.append(n + ".lo"); hmtx[n + ".lo"] = hmtx[n]; LO.append(n)
    if STYLE == "hollow" and ch.isalpha() and ch.islower():
        for suf, l, r in ((".l", 1, 0), (".r", 0, 1), (".lr", 1, 1)):
            OPEN_L, OPEN_R = l, r
            glyf[n + suf] = make(ch, strokes, adv); order.append(n + suf); hmtx[n + suf] = hmtx[n]
        OPEN_L = OPEN_R = False; LOWER.append(n)
    print(ch, end="", flush=True)
print()
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyf)
gl = fb.font["glyf"]
for n in order:
    g = gl[n]
    lsb = g.xMin if g.numberOfContours else 0
    hmtx[n] = (hmtx[n][0], lsb)
fb.setupHorizontalMetrics(hmtx)
asc, desc = 1000, -470
fb.setupHorizontalHeader(ascent=asc, descent=desc)
FAM = os.environ.get("FAM", "Cole Ligada")
fb.setupNameTable({
    "familyName": FAM, "styleName": "Regular",
    "uniqueFontIdentifier": FAM.replace(" ", "") + "-Regular;1.000",
    "fullName": FAM, "psName": FAM.replace(" ", "") + "-Regular", "version": "Version 1.000",
    "copyright": "Copyright 2026 Santiago Expósito Jiménez, with Reserved Font Names \"Cole Ligada\", \"Cole Ligada Pautada\", \"Cole Ligada Pautada Azul\" and their Punteada variants.",
    "designer": "Santiago Expósito Jiménez",
    "manufacturer": "Santiago Expósito Jiménez",
    "description": "Cole Ligada: letra ligada escolar española, trazo uniforme, para materiales de Educación Primaria.",
    "trademark": "Cole Ligada",
    "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
    "licenseInfoURL": "https://openfontlicense.org",
})
fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0, usWinAscent=1030, usWinDescent=490,
            sxHeight=round(glyphs.X * F), sCapHeight=round(glyphs.CAP * F), fsType=0, achVendID="NONE")
fb.setupPost()
fb.setupHead(unitsPerEm=1000)
if LO:
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    names = {ch: name_for(ch) for ch in glyphs.AFTER_O}
    after = [names[c] for c in glyphs.AFTER_O if names[c] in glyf] + [names[c] + ".lo" for c in glyphs.AFTER_O if names[c] + ".lo" in glyf]
    fea = "@AO = [%s];\n@LB = [%s];\n@LA = [%s];\nfeature calt { sub @AO @LB' by @LA; } calt;\n" % (
        " ".join(after), " ".join(LO), " ".join(n + ".lo" for n in LO))
    addOpenTypeFeaturesFromString(fb.font, fea)
if LOWER and STYLE == "hollow":
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    cl = lambda suf: "[%s]" % " ".join(n + suf for n in LOWER)
    fea = ("@B = %s;\n@BL = %s;\n@BR = %s;\n@BLR = %s;\n" % (cl(""), cl(".l"), cl(".r"), cl(".lr")) +
           "lookup OPL { sub [@B @BL @BR @BLR] @B' by @BL; } OPL;\n"
           "lookup OPR { sub @B' [@B @BL] by @BR; sub @BL' [@B @BL] by @BLR; } OPR;\n"
           "feature calt { lookup OPL; lookup OPR; } calt;\n")
    addOpenTypeFeaturesFromString(fb.font, fea)
elif LOWER:
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    fea = "@B = [%s];\n@C = [%s];\nfeature calt { sub [@B @C] @B' by @C; } calt;\n" % (
        " ".join(LOWER), " ".join(n + ".c" for n in LOWER))
    addOpenTypeFeaturesFromString(fb.font, fea)
fb.save(OUT)
print("ok", OUT, len(order))
