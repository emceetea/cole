# Ampliación al juego de caracteres «GF Latin Core» para todas las familias Cole.
import math
from glyphs import arc, cubic, middot, bigdot

def marks(X):
    """Signos diacríticos (trazos) sobre la altura base b."""
    M = {}
    M["acute"] = lambda c, b=X: [[(c - 25, b + 85), (c + 55, b + 195)]]
    M["grave"] = lambda c, b=X: [[(c + 25, b + 85), (c - 55, b + 195)]]
    M["circ"] = lambda c, b=X: [[(c - 75, b + 95), (c, b + 190), (c + 75, b + 95)]]
    M["caron"] = lambda c, b=X: [[(c - 75, b + 190), (c, b + 95), (c + 75, b + 190)]]
    M["tilde"] = lambda c, b=X: [cubic((c - 130, b + 140), (c - 55, b + 230), (c + 55, b + 50), (c + 130, b + 140), 24)]
    M["dier"] = lambda c, b=X: middot(c - 60, b + 140) + middot(c + 60, b + 140)
    M["ring"] = lambda c, b=X: [arc(c, b + 150, 55, 55, 0, 360, 40)]
    M["macron"] = lambda c, b=X: [[(c - 80, b + 150), (c + 80, b + 150)]]
    return M

def cedilla(x):
    return [[(x, 0), (x, -55)] + cubic((x, -55), (x + 80, -65), (x + 80, -175), (x - 55, -165), 16)[1:]]

def bbox(strokes):
    xs = [p[0] for s in strokes for p in s]; ys = [p[1] for s in strokes for p in s]
    return min(xs), min(ys), max(xs), max(ys)

def shift(strokes, dx, dy=0):
    return [[(p[0] + dx, p[1] + dy) for p in s] for s in strokes]

def low_point(strokes):
    return min((p for s in strokes for p in s), key=lambda p: (p[1], -p[0]))

def extend_lower(G, X, A, put, SB=60, joined=False):
    M = marks(X)
    def acc(src, dst, mk, base=None):
        if dst in G or src not in G: return
        s, adv, acx = G[src]
        put(dst, [list(p) for p in s] + M[mk](acx, X if base is None else base), adv, acx)
    for b, lst in (("a", "àáâãäå"), ("e", "èéêë"), ("ı", "ìíîï"), ("o", "òóôõö"), ("u", "ùúûü"), ("y", "ýÿ"), ("n", "ñ")):
        for ch, mk in zip(lst, {"a": ["grave", "acute", "circ", "tilde", "dier", "ring"], "e": ["grave", "acute", "circ", "dier"],
                                "ı": ["grave", "acute", "circ", "dier"], "o": ["grave", "acute", "circ", "tilde", "dier"],
                                "u": ["grave", "acute", "circ", "dier"], "y": ["acute", "dier"], "n": ["tilde"]}[b]):
            acc(b, ch, mk)
    acc("s", "š", "caron"); acc("z", "ž", "caron")
    if "ç" not in G:
        s, adv, acx = G["c"]; lp = low_point(s)
        put("ç", [list(p) for p in s] + cedilla(lp[0] + 10), adv, acx)
    # ligaduras: la segunda letra se monta sobre la primera
    for dst, a, b in (("æ", "a", "e"), ("œ", "o", "e")):
        if dst in G: continue
        sa, aa, _ = G[a]; sb, ab, _ = G[b]
        dx = aa if joined else aa - SB * 1.6
        put(dst, [list(p) for p in sa] + shift(sb, dx), dx + ab, (dx + ab) / 2)
    if "ø" not in G:
        s, adv, acx = G["o"]; x0, y0, x1, y1 = bbox(s)
        put("ø", [list(p) for p in s] + [[(x0 - 15, y0 - 30), (x1 + 15, y1 + 30)]], adv, acx)
    if "þ" not in G:
        s, adv, acx = G["p"]; lp = low_point(s)
        put("þ", [list(p) for p in s] + [[(lp[0], X), (lp[0], A)]], adv, acx)
    if "ð" not in G:
        s, adv, acx = G["o"]; x0, y0, x1, y1 = bbox(s)
        cx = (x0 + x1) / 2
        put("ð", [list(p) for p in s] + [cubic((x1 - 30, y1 - 40), (x1 - 10, (y1 + A) / 2), (cx, A - 40), (cx - 60, A), 16),
                                          [(cx - 70, A - 160), (x1 + 20, A - 60)]], adv, acx)
    if "ß" not in G:
        s0 = SB + (0 if not joined else 30)
        h = A - 140
        st = ([(s0, 0), (s0, h)] + cubic((s0, h), (s0, A + 30), (s0 + 270, A + 30), (s0 + 255, h), 20)[1:]
              + cubic((s0 + 255, h), (s0 + 245, X + 60), (s0 + 140, X + 40), (s0 + 115, X + 10), 14)[1:]
              + cubic((s0 + 115, X + 10), (s0 + 360, X), (s0 + 380, 20), (s0 + 130, 5), 20)[1:])
        adv = s0 + 380 + SB
        if joined:
            st = [(0, 240)] + st + cubic(st[-1], (s0 + 260, 0), (adv - 70, 170), (adv, 240), 14)[1:]
        put("ß", [st], adv, s0 + 190)

def extend_upper(G, put, CAP, SB=60):
    M = marks(400)
    bA = CAP - 75
    def acc(src, dst, mk):
        if dst in G: return
        s, adv, acx = G[src]
        put(dst, [list(p) for p in s] + M[mk](acx, bA), adv, acx)
    for b, lst, mk in (("A", "ÀÂÃÄÅ", ["grave", "circ", "tilde", "dier", "ring"]), ("E", "ÈÊË", ["grave", "circ", "dier"]),
                       ("I", "ÌÎÏ", ["grave", "circ", "dier"]), ("O", "ÒÔÕÖ", ["grave", "circ", "tilde", "dier"]),
                       ("U", "ÙÛ", ["grave", "circ"]), ("Y", "ÝŸ", ["acute", "dier"]), ("S", "Š", ["caron"]), ("Z", "Ž", ["caron"])):
        for ch, m in zip(lst, mk): acc(b, ch, m)
    if "Ç" not in G:
        s, adv, acx = G["C"]; lp = low_point(s)
        put("Ç", [list(p) for p in s] + cedilla(lp[0] + 10), adv, acx)
    for dst, a, b, ov in (("Æ", "A", "E", 0.62), ("Œ", "O", "E", 0.78)):
        if dst in G: continue
        sa, aa, _ = G[a]; sb, ab, _ = G[b]
        x0b = bbox(sb)[0]
        dx = bbox(sa)[2] - x0b - (0 if a == "A" else 30)
        if a == "A":   # la E se apoya en la pata derecha de la A
            dx = bbox(sa)[2] - x0b - 20
        put(dst, [list(p) for p in sa] + shift(sb, dx), dx + ab, (dx + ab) / 2)
    if "Ø" not in G:
        s, adv, acx = G["O"]; x0, y0, x1, y1 = bbox(s)
        put("Ø", [list(p) for p in s] + [[(x0 - 10, y0 - 40), (x1 + 10, y1 + 40)]], adv, acx)
    if "Ð" not in G:
        s, adv, acx = G["D"]; x0 = bbox(s)[0]
        put("Ð", [list(p) for p in s] + [[(x0 - 70, CAP / 2), (x0 + 150, CAP / 2)]], adv + 0, acx)
    if "Þ" not in G:
        x = SB; w = 360
        put("Þ", [[(x, CAP), (x, 0)], [(x, CAP * 0.76)] + cubic((x, CAP * 0.76), (x + w * 1.1, CAP * 0.8), (x + w * 1.1, CAP * 0.22), (x, CAP * 0.26), 30)[1:]],
            x + w + SB, x + w / 2)

def extend_symbols(G, put, CAP, X=400):
    M = marks(X)
    C = CAP
    def sym(ch, strokes, w, sb=40):
        if ch in G: return
        put(ch, shift(strokes, sb), w + 2 * sb, w / 2 + sb)
    def small(ch, k=0.42, dy=0.0):
        s, adv, acx = G[ch]
        return [[(p[0] * k, p[1] * k + dy) for p in st] for st in s], adv * k
    sym("¢", [arc(200, 300, 180, 230, 48, 312, 70), [(215, 600), (215, 0)]], 360)
    sym("£", [cubic((440, 690), (410, 820), (130, 820), (150, 580), 20) + [(150, 240)]
              + cubic((150, 240), (150, 80), (90, 20), (20, 0), 14)[1:] + [(440, 0)], [(30, 400), (330, 400)]], 450)
    sym("¤", [arc(220, 360, 150, 150, 0, 360, 50), [(80, 500), (10, 570)], [(360, 500), (430, 570)], [(80, 220), (10, 150)], [(360, 220), (430, 150)]], 440)
    sym("¥", [[(0, C), (230, 450), (460, C)], [(230, 450), (230, 0)], [(70, 330), (390, 330)], [(70, 180), (390, 180)]], 460)
    sym("¦", [[(0, C), (0, 450)], [(0, 290), (0, -160)]], 0, 80)
    sym("§", [cubic((330, 760), (260, 860), (40, 820), (70, 690), 20) + cubic((70, 690), (100, 560), (360, 540), (330, 400), 20)[1:]
              + cubic((330, 400), (310, 300), (120, 300), (110, 300), 6)[1:],
              cubic((270, 470), (40, 450), (40, 330), (120, 290), 10) + cubic((120, 290), (360, 190), (350, 0), (190, -20), 20)[1:]
              + cubic((190, -20), (80, -30), (30, 20), (30, 60), 10)[1:]], 380)
    sym("¨", M["dier"](120, X), 240, 20); sym("´", M["acute"](80, X), 160, 20); sym("`", M["grave"](80, X), 160, 20)
    sym("¯", M["macron"](100, X), 200, 20); sym("ˆ", M["circ"](90, X), 180, 20); sym("˜", M["tilde"](100, X), 200, 20)
    sym("¸", cedilla(60), 140, 20)
    sym("©", [arc(380, 380, 370, 370, 0, 360, 100), arc(400, 380, 150, 170, 45, 315, 50)], 760)
    sym("®", [arc(380, 380, 370, 370, 0, 360, 100), [(280, 180), (280, 580), (420, 580)] + arc(420, 490, 90, 90, 90, -90, 20)[1:] + [(280, 400)], [(400, 400), (500, 180)]], 760)
    sym("¬", [[(0, 350), (400, 350), (400, 190)]], 400)
    sym("±", [[(0, 330), (400, 330)], [(200, 530), (200, 130)], [(0, 20), (400, 20)]], 400)
    sym("÷", [[(0, 250), (400, 250)]] + middot(200, 450) + middot(200, 50), 400)
    for ch, src in (("¹", "1"), ("²", "2"), ("³", "3")):
        s, w = small(src, 0.42, 420); x0 = bbox(s)[0]
        sym(ch, shift(s, -x0), bbox(s)[2] - x0, 30)
    for ch, a, b in (("¼", "1", "4"), ("½", "1", "2"), ("¾", "3", "4")):
        sa, wa = small(a, 0.4, 430); sb, wb = small(b, 0.4, 0)
        sa = shift(sa, -bbox(sa)[0]); sb = shift(sb, 400 - bbox(sb)[0])
        sym(ch, sa + [[(120, -20), (560, C)]] + sb, 400 + bbox(sb)[2] - bbox(sb)[0] - 0, 40)
    sym("µ", [[(30, X), (30, -280)], [(30, 200)] + cubic((30, 200), (30, -30), (270, -30), (270, 160), 20)[1:] + [(270, X)], [(270, 160), (270, 0)]], 300)
    sym("¶", [[(250, C), (250, -100)], [(370, C), (370, -100)], [(370, C), (180, C)] + arc(180, 600, 150, 249, 90, 270, 30)[1:] + [(250, 351)]], 370)
    sym("‚", G[","][0] if "," in G else [[(30, 0), (0, -120)]], 60)
    if "„" not in G:
        s = G[","][0]; x0 = bbox(s)[0]
        sym("„", shift(s, -x0) + shift(s, 130 - x0), 190)
    sym("†", [[(150, C), (150, -150)], [(0, 560), (300, 560)]], 300)
    sym("‡", [[(150, C), (150, -150)], [(0, 600), (300, 600)], [(0, 120), (300, 120)]], 300)
    sym("•", bigdot(80, 330) + [arc(80, 330, 50, 50, 0, 360, 30)], 160)
    if "‰" not in G and "%" in G:
        s, adv, acx = G["%"]
        put("‰", [list(p) for p in s] + [arc(adv + 60, 150 * 1, 100 * 0.79, 150 * 0.79, 0, 360, 50)], adv + 230, (adv + 230) / 2)
    sym("‹", [[(150, 380), (0, 250), (150, 120)]], 150)
    sym("›", [[(0, 380), (150, 250), (0, 120)]], 150)
    sym("™", [[(0, C), (220, C)], [(110, C), (110, C - 330)], [(300, C - 330), (300, C), (400, C - 200), (500, C), (500, C - 330)]], 500)
    sym("ƒ", [cubic((420, 760), (380, 830), (240, 820), (220, 640), 20) + [(160, 0)] + cubic((160, 0), (140, -170), (20, -200), (-20, -110), 16)[1:], [(80, 400), (360, 400)]], 420)

def extend_all(G, put, X, A, CAP, SB=60, joined=False, upper=True):
    extend_lower(G, X, A, put, SB, joined)
    if upper:
        extend_upper(G, put, CAP, SB)
        extend_symbols(G, put, CAP, X)
