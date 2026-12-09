# Generador de fuentes Cole a partir de una máscara por letra (texto, serif, títulos y portada).
# Uso: python3 build2.py SALIDA.ttf  (parámetros por variables de entorno, ver abajo)
import sys, curvefit, os, math, json, numpy as np, cv2
from scipy import ndimage
from skimage import measure
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
import glyphs_par

OUT = sys.argv[1]
CURVES = os.environ.get('CURVES', '1') == '1'
E = os.environ.get
PEN = float(E("PEN", 72))                 # grosor
P = json.loads(E("PAR", "{}"))            # parámetros del juego de letras
P.setdefault("PEN", PEN)
if E("SET") == "ligada":
    import glyphs as _L
    G = dict(_L.G); G["space"] = ([], 260, 0)
else:
    G = glyphs_par.make(**P)
MODE = E("MODE", "round")                 # round | nib | stencil | comic | hollow
SKEW = math.tan(math.radians(float(E("SKEW", 0))))
SERIF = float(E("SERIF", 0))              # longitud de los remates (0 = sin remates)
S = float(E("RES", 2.0))                  # píxeles por unidad
X = P.get("X", 510); A = P.get("A", 740); D = P.get("D", -210); CAPT = P.get("CAPT", 700)
TRACK = float(E("TRACK", 0))              # espacio extra a cada lado
SEED = int(E("SEED", 7))

# ---------------- remates (Cole Serif) ----------------
def serifs(ch, strokes):
    if SERIF <= 0: return strokes
    out = [list(s) for s in strokes]
    lv_low = [0, D]; lv_top = [X, A, CAPT]
    isl = ch.isalpha() and ch.islower()
    if not ch.isalnum(): return strokes
    tol = 14
    def touches(p, own):
        for t in strokes:
            if t is own or len(t) < 2: continue
            a = np.array(t, float); b = a[1:]; a = a[:-1]
            d = b - a; L2 = (d ** 2).sum(1) + 1e-9
            u = np.clip(((p[0] - a[:, 0]) * d[:, 0] + (p[1] - a[:, 1]) * d[:, 1]) / L2, 0, 1)
            q = a + d * u[:, None]
            if np.hypot(q[:, 0] - p[0], q[:, 1] - p[1]).min() < PEN * 0.9: return True
        return False
    for s in strokes:
        for end in (0, -1):
            p = s[end]
            q = next((t for t in (s[1:] if end == 0 else s[-2::-1]) if math.hypot(t[0] - p[0], t[1] - p[1]) > 8), None)
            if q is None or touches(p, s): continue
            dx, dy = q[0] - p[0], q[1] - p[1]
            L = math.hypot(dx, dy)
            steep = abs(dy) > 1.6 * abs(dx)
            flat = abs(dx) > 3 * abs(dy)
            on_low = any(abs(p[1] - v) < tol for v in lv_low)
            on_top = any(abs(p[1] - v) < tol for v in lv_top)
            if steep and (on_low or on_top):
                h = SERIF
                if isl and on_top and dy < 0 and ch not in "vwxyz":
                    out.append([(p[0] - h * 1.1, p[1]), (p[0], p[1])])        # remate de entrada (izquierda)
                else:
                    out.append([(p[0] - h, p[1]), (p[0] + h, p[1])])
            elif flat and not isl and (on_low or on_top or ch in "EFTZL"):
                v = SERIF * 0.75 * (-1 if on_top else 1)
                if not (on_low or on_top): v = SERIF * 0.6
                out.append([(p[0], p[1]), (p[0], p[1] + v)])
    return out

# ---------------- máscara ----------------
def nib_kernel(w, h, ang):
    r = int(max(w, h) * S / 2) + 2
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(float)
    a = math.radians(ang); c, s_ = math.cos(a), math.sin(a)
    u = (xx * c + yy * s_) / (w * S / 2); v = (-xx * s_ + yy * c) / (h * S / 2)
    return ((u * u + v * v) <= 1).astype(np.uint8)

def raster(strokes, pad):
    pts = np.vstack([np.array(s, float) for s in strokes])
    x0, y0 = pts.min(0) - pad; x1, y1 = pts.max(0) + pad
    W = int((x1 - x0) * S) + 3; H = int((y1 - y0) * S) + 3
    def tr(p): return ((p[0] - x0) * S, (y1 - p[1]) * S)
    return x0, y1, W, H, tr

def line_img(strokes, W, H, tr):
    img = np.zeros((H, W), np.uint8)
    for s in strokes:
        a = (np.array([tr(p) for p in s]) * 16).astype(np.int32)
        if len(a) == 1: a = np.vstack([a, a])
        cv2.polylines(img, [a], False, 1, 1, cv2.LINE_8, shift=4)
    return img

def round_mask(strokes, W, H, tr, pen):
    if E("SQ") == "1":      # plumilla cuadrada: finales y esquinas rectos
        k = np.ones((int(pen * S) | 1, int(pen * S) | 1), np.uint8)
        return cv2.dilate(line_img(strokes, W, H, tr), k) > 0
    d = ndimage.distance_transform_edt(line_img(strokes, W, H, tr) == 0)
    return d <= pen / 2 * S

rng = np.random.default_rng(SEED)
def smooth_noise(H, W, scale, amp):
    n = rng.standard_normal((H // scale + 3, W // scale + 3))
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    return n / (n.std() + 1e-6) * amp

def mask_for(ch, strokes):
    pad = PEN * 1.2 + 60 + float(E('XPAD', 0))
    x0, y1, W, H, tr = raster(strokes, pad)
    if MODE == "nib":           # pincel: plumilla elíptica inclinada + bordes irregulares
        img = line_img(strokes, W, H, tr)
        k = nib_kernel(PEN, PEN * float(E("NIBR", 0.38)), float(E("NIBA", 35)))
        m = cv2.dilate(img, k) > 0
        sd = ndimage.distance_transform_edt(m) - ndimage.distance_transform_edt(~m)
        RO = float(E('ROUGH', 1.6))
        sd = sd + smooth_noise(H, W, max(3, int(9 * S)), RO * S) + smooth_noise(H, W, 2, RO * 0.45 * S)
        m = sd > 0
        # vetas de pincel seco cerca de los finales
        streak = smooth_noise(H, W, 1, 1.0)
        streak = cv2.GaussianBlur(streak, (1, 31), 0)
        dist_in = ndimage.distance_transform_edt(m)
        m &= ~((streak > float(E('STRK', 1.15))) & (dist_in > 2) & (dist_in < PEN * S * float(E('STRW', 0.16))))
    elif MODE == "stencil":     # estarcido: cada trazo nuevo se separa de los anteriores
        gap = float(E("GAP", 26)) * S
        m = np.zeros((H, W), bool)
        for s in strokes:
            mi = round_mask([s], W, H, tr, PEN) if len(s) > 1 else np.zeros((H, W), bool)
            closed = len(s) > 8 and math.hypot(s[0][0] - s[-1][0], s[0][1] - s[-1][1]) < 3
            if closed:      # óvalos: puentes arriba y abajo
                a = np.array(s); yy, xx = np.mgrid[0:H, 0:W]
                for idx in (a[:, 1].argmax(), a[:, 1].argmin()):
                    cx, _ = tr(a[idx]); mi &= ~(np.abs(xx - cx) < gap / 2)
            if m.any():
                mi &= ~(ndimage.distance_transform_edt(~m) <= gap)
            m |= mi
    elif MODE == "comic":       # contorno + sombra en relieve
        m0 = round_mask(strokes, W, H, tr, PEN)
        w = float(E("OUTW", 16)) * S
        ring = m0 & (ndimage.distance_transform_edt(m0) <= w)
        sh = np.zeros_like(m0); dxs, dys = float(E("SHX", 34)) * S, float(E("SHY", 34)) * S
        n = 12
        for i in range(1, n + 1):
            M = np.float32([[1, 0, dxs * i / n], [0, 1, dys * i / n]])
            sh |= cv2.warpAffine(m0.astype(np.uint8), M, (W, H)) > 0
        m = ring | (sh & ~m0)
    elif MODE == "scar":        # contorno desgastado con arañazos
        m0 = round_mask(strokes, W, H, tr, PEN)
        m = m0 & (ndimage.distance_transform_edt(m0) <= float(E("WALL", 16)) * S)
        wear = smooth_noise(H, W, max(2, int(5 * S)), 1.0) + smooth_noise(H, W, 1, 0.5)
        m &= ~(wear > float(E("WEAR", 1.55)))
        sc = np.zeros((H, W), np.uint8)
        for _ in range(int(W * H / float(E("SCN", 9000)) / S) + 3):
            x, y = rng.uniform(0, W), rng.uniform(0, H); a = rng.uniform(-0.6, 0.6); L = rng.uniform(15, 60) * S
            cv2.line(sc, (int(x), int(y)), (int(x + L * math.cos(a)), int(y + L * math.sin(a))), 1, max(1, int(2.2 * S)))
        m &= ~(sc > 0)
    elif MODE == "bubble":      # pompas: letra inflada con línea interior y brillos
        m0 = round_mask(strokes, W, H, tr, PEN)
        din = ndimage.distance_transform_edt(m0)
        o = float(E("INL", 16)) * S; w = float(E("INW", 7)) * S
        m = m0 & ~((din > o) & (din <= o + w))
        yy, xx = np.mgrid[0:H, 0:W]
        for s_ in strokes:
            if len(s_) < 2: continue
            a = np.array(s_, float); i = a[:, 1].argmax(); px, py = tr(a[i])
            r = PEN * S * float(E("SHN", 0.13))
            m &= ~(((xx - px + PEN * S * 0.12) / r) ** 2 + ((yy - py + PEN * S * 0.05) / (r * 0.6)) ** 2 <= 1)
    elif MODE == "pixel":       # píxeles: rejilla fija en unidades
        m0 = round_mask(strokes, W, H, tr, PEN)
        PX = float(E("PIX", 64))
        ux = x0 + np.arange(W) / S; uy = y1 - np.arange(H) / S
        ci = np.floor(ux / PX).astype(int); cj = np.floor(uy / PX).astype(int)
        acc = {}
        rows, cols = np.nonzero(m0)
        keys = cj[rows] * 100000 + ci[cols]
        u, c = np.unique(keys, return_counts=True)
        full = (PX * S) ** 2
        on = set(u[c >= full * 0.42].tolist())
        K = cj[:, None] * 100000 + ci[None, :]
        m = np.isin(K, list(on))
    elif MODE == "varsity":     # deportiva: letra recta y gruesa + doble contorno
        m0 = round_mask(strokes, W, H, tr, PEN)
        dout = ndimage.distance_transform_edt(~m0)
        g = float(E("VG", 12)) * S; w = float(E("VW", 16)) * S
        m = m0 | ((dout > g) & (dout <= g + w))
    elif MODE == "hollow":
        m0 = round_mask(strokes, W, H, tr, PEN)
        m = m0 & (ndimage.distance_transform_edt(m0) <= float(E("WALL", 13)) * S)
    else:
        m = round_mask(strokes, W, H, tr, PEN)
    return m, x0, y1

def contours(m, x0, y1):
    f = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.9)
    cs = measure.find_contours(f, 0.5)
    out = []
    for c in cs:
        c = measure.approximate_polygon(c, tolerance=0.45)
        if len(c) < 4: continue
        p = np.c_[c[:, 1] / S + x0, y1 - c[:, 0] / S]
        if np.allclose(p[0], p[-1]): p = p[:-1]
        if len(p) < 3: continue
        out.append(p)
    res = []
    for i, c in enumerate(out):
        a = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
        if abs(a) < 3: continue
        depth = sum(1 for j, o in enumerate(out) if i != j and cv2.pointPolygonTest(
            o.astype(np.float32).reshape(-1, 1, 2), (float(c[0, 0]), float(c[0, 1])), False) > 0)
        cw = depth % 2 == 0
        if (a < 0) != cw: c = c[::-1]
        res.append(c)
    return res

# ---------------- fuente ----------------
order = [".notdef", "space", "nbspace"]; cmap = {32: "space", 160: "nbspace"}; glyf = {}; hmtx = {}
pen = TTGlyphPen(None)
pen.moveTo((50, 0)); pen.lineTo((50, 700)); pen.lineTo((450, 700)); pen.lineTo((450, 0)); pen.closePath()
pen.moveTo((100, 50)); pen.lineTo((400, 50)); pen.lineTo((400, 650)); pen.lineTo((100, 650)); pen.closePath()
glyf[".notdef"] = pen.glyph(); hmtx[".notdef"] = (500, 50)
spw = round(G["space"][1] + 2 * TRACK)
for n in ("space", "nbspace"):
    glyf[n] = TTGlyphPen(None).glyph(); hmtx[n] = (spw, 0)
JIT = float(E("JITTER", 0))
for ch, (strokes, adv, _) in G.items():
    if len(ch) != 1 or ord(ch) < 33: continue
    n = {"ı": "dotlessi", "ȷ": "uni0237"}.get(ch, "uni%04X" % ord(ch))
    st = serifs(ch, strokes)
    if JIT:     # ligera irregularidad de letra hecha a mano
        r = rng.uniform(-JIT, JIT); dy = rng.uniform(-JIT, JIT) * 4
        cr, sr = math.cos(math.radians(r)), math.sin(math.radians(r)); cx = adv / 2
        st = [[((p[0] - cx) * cr - (p[1] - 300) * sr + cx, (p[0] - cx) * sr + (p[1] - 300) * cr + 300 + dy) for p in s] for s in st]
    st = [[(p[0] + p[1] * SKEW + TRACK, p[1]) for p in s] for s in st]
    m, x0, y1 = mask_for(ch, st)
    p = TTGlyphPen(None)
    for c in contours(m, x0, y1):
        if CURVES:
            curvefit.draw(p, c)
        else:
            p.moveTo(tuple(int(round(v)) for v in c[0]))
            for q in c[1:]: p.lineTo(tuple(int(round(v)) for v in q))
            p.closePath()
    glyf[n] = p.glyph(); order.append(n); cmap[ord(ch)] = n
    hmtx[n] = (round(adv + 2 * TRACK), 0)
    print(ch, end="", flush=True)
print()
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyf)
gl = fb.font["glyf"]
ymax = ymin = 0
for n in order:
    g = gl[n]
    if g.numberOfContours:
        g.recalcBounds(gl); ymax = max(ymax, g.yMax); ymin = min(ymin, g.yMin)
    hmtx[n] = (hmtx[n][0], g.xMin if g.numberOfContours else 0)
fb.setupHorizontalMetrics(hmtx)
asc = int(E("ASC", max(A, CAPT) + PEN / 2 + 160)); desc = int(E("DESC", D - PEN / 2 - 60))
fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
FAM = E("FAM", "Cole Prueba")
fb.setupNameTable({"familyName": FAM, "styleName": "Regular", "psName": FAM.replace(" ", "") + "-Regular",
                   "fullName": FAM, "version": "Version 1.002", "uniqueFontIdentifier": FAM})
fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
            usWinAscent=max(asc, int(ymax) + 10), usWinDescent=max(-desc, -int(ymin) + 10),
            sxHeight=int(X + PEN / 2), sCapHeight=int(CAPT + PEN / 2), fsType=0, achVendID="SEJ ")
fb.setupPost(); fb.setupHead(unitsPerEm=1000)
fb.save(OUT)
print("ok", OUT, len(order), "asc", asc, "desc", desc, "ymax", ymax, "ymin", ymin)
