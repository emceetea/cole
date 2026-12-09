# Juego de letras paramétrico basado en Cole (para Cole Texto, Cole Serif y las de títulos).
# Coordenadas de línea central, sin transformación vertical: la letra crece PEN/2 por cada lado.
import math
import glyphs as L
from glyphs import arc, cubic, middot

def make(X=510, A=740, D=-210, CAPT=700, PEN=72, kx_caps=1.0, wl=1.0, SB=None,
         a2=True, g2=False, tail_l=False, symk=None):
    """X: altura x; A: ascendentes; D: descendentes; CAPT: altura de mayúsculas y números;
    wl: anchura de las minúsculas; a2: «a» de dos pisos; kx_caps: anchura de mayúsculas."""
    G = {}
    SB = PEN / 2 + 47 if SB is None else SB
    def put(ch, strokes, adv, acx=None):
        G[ch] = ([list(s) for s in strokes], adv, adv / 2 if acx is None else acx)

    # ---------- mayúsculas, números y signos: los de Cole, reescalados ----------
    ky = CAPT / L.CAP
    dx = SB - 60 * kx_caps * ky
    for ch, (st, adv, acx) in L.G.items():
        if ch.isalpha() and ch.islower() and ch not in "ªºµƒ" or ch in "ıȷ":
            continue
        k = ky if symk is None or ch.isalnum() else symk
        if ch in "¿?¡!": k = CAPT / 585
        elif ch in "()[]{}/\\|": k = CAPT * 1.08 / 632
        kxx = kx_caps * k if ch.isalnum() else k
        put(ch, [[(p[0] * kxx + dx, p[1] * k) for p in s] for s in st], adv * kxx + 2 * dx, acx * kxx + dx)

    # ---------- minúsculas ----------
    RY = X / 2; RX = RY * 0.93 * wl
    CY = X / 2
    XR = SB + 2 * RX; CX = SB + RX; ADV = XR + SB
    def oval_ccw(cx=CX, a0=50, rx=RX):
        return arc(cx, CY, rx, RY, a0, a0 + 360, 120)
    def oval_cw(cx=CX, a0=165, rx=RX):
        return arc(cx, CY, rx, RY, a0, a0 - 360, 120)
    AW = RX * 0.92; AH = X * 0.42
    def bridge(x0, w=2 * AW):
        return [(x0, X - AH)] + arc(x0 + w / 2, X - AH, w / 2, AH, 180, 0, 40)[1:] + [(x0 + w, 0)]

    put("o", [oval_ccw(a0=90)], ADV, CX)
    if a2:      # «a» de dos pisos
        xr = SB + 2 * RX * 0.9; rxb = (xr - SB) / 2; cyb = X * 0.29; ryb = X * 0.29
        hook = cubic((SB + rxb * 0.25, X * 0.82), (SB + rxb * 0.6, X * 1.02), (xr, X * 1.04), (xr, X * 0.68), 24)
        bowl = [(xr, X * 0.585)] + arc(SB + rxb, cyb, rxb, ryb, 90, 345, 70)
        put("a", [hook + [(xr, 0)], bowl], xr + SB, SB + rxb)
    else:
        put("a", [oval_ccw(), [(XR, X), (XR, 0)]], ADV, CX)
    put("d", [oval_ccw(), [(XR, A), (XR, 0)]], ADV, CX)
    put("q", [oval_ccw(), [(XR, X), (XR, D)]], ADV, CX)
    if g2:      # «g» de dos pisos
        rg = RX * 0.78; cyg = X * 0.6; ryg = X * 0.4 * 0.9
        up = arc(SB + rg, cyg, rg, ryg, 0, 360, 80)
        ear = [(SB + 2 * rg - 5, cyg + ryg * 0.55), (SB + 2 * rg + 55, X * 0.98), (SB + 2 * rg + 95, X * 0.98)]
        low = cubic((SB + rg * 0.4, cyg - ryg * 0.85), (SB - 25, X * 0.08), (SB + 2 * rg, X * 0.14), (SB + 2 * rg + 20, X * 0.02), 20) \
            + cubic((SB + 2 * rg + 20, X * 0.02), (SB + 2 * rg + 60, D * 0.4), (SB + 2 * rg + 40, D), (SB + rg, D), 20)[1:] \
            + cubic((SB + rg, D), (SB - 30, D), (SB - 35, D * 0.4), (SB + rg * 0.3, D * 0.2 + X * 0.06), 20)[1:]
        put("g", [up, ear, low], SB + 2 * rg + 95 + SB * 0.6, SB + rg)
    else:
        put("g", [oval_ccw(), [(XR, X), (XR, D * 0.45)] + cubic((XR, D * 0.45), (XR, D * 1.05), (SB + 40, D * 1.08), (SB + 5, D * 0.6), 20)[1:]], ADV, CX)
    put("b", [[(SB, A), (SB, 0)], oval_cw()], ADV, CX)
    put("p", [[(SB, X), (SB, D)], oval_cw()], ADV, CX)
    RC = RX * 0.92
    put("c", [arc(SB + RC, CY, RC, RY, 48, 314, 90)], SB + RC + RC * 0.72 + SB, SB + RC)
    put("e", [[(SB, CY), (SB + 2 * RC, CY)] + arc(SB + RC, CY, RC, RY, 0, 318, 100)[1:]], SB + 2 * RC + SB, SB + RC)

    DOT = X + 175
    put("ı", [[(SB, X), (SB, 0)]], 2 * SB, SB)
    put("i", [[(SB, X), (SB, 0)], *middot(SB, DOT)], 2 * SB, SB)
    if tail_l:
        put("l", [[(SB, A), (SB, 90)] + cubic((SB, 90), (SB, 0), (SB + 60, -5), (SB + 110, 20), 10)[1:]], SB + 110 + SB * 0.5, SB)
    else:
        put("l", [[(SB, A), (SB, 0)]], 2 * SB, SB)
    put("n", [[(SB, X), (SB, 0)] + bridge(SB)], SB + 2 * AW + SB)
    put("h", [[(SB, A), (SB, 0)] + bridge(SB)], SB + 2 * AW + SB)
    MW = AW * 0.82
    put("m", [[(SB, X), (SB, 0)] + bridge(SB, 2 * MW) + bridge(SB + 2 * MW, 2 * MW)], SB + 4 * MW + SB)
    RW = AW * 0.95
    put("r", [[(SB, X), (SB, 0), (SB, X - AH)] + arc(SB + RW, X - AH, RW, AH, 180, 52, 30)[1:]], SB + RW + RW * 0.62 + SB * 0.8)
    put("u", [[(SB, X), (SB, AH)] + arc(SB + AW, AH, AW, AH, 180, 360, 40)[1:] + [(SB + 2 * AW, X), (SB + 2 * AW, 0)]], SB + 2 * AW + SB)
    XJ = SB + RX * 0.95
    JH = cubic((XJ, D * 0.45), (XJ, D * 1.05), (XJ - RX * 1.05, D * 1.05), (XJ - RX * 1.3, D * 0.75), 20)
    put("ȷ", [[(XJ, X), (XJ, D * 0.45)] + JH[1:]], XJ + SB, XJ)
    put("j", [[(XJ, X), (XJ, D * 0.45)] + JH[1:], *middot(XJ, DOT)], XJ + SB, XJ)
    TW = RX * 0.62
    XT = SB + TW
    put("t", [[(XT, X + (A - X) * 0.62), (XT, 110)] + cubic((XT, 110), (XT, 10), (XT + 70, -5), (XT + TW * 1.15, 30), 14)[1:],
              [(XT - TW, X), (XT + TW * 1.15, X)]], XT + TW * 1.15 + SB * 0.8, XT)
    XF = SB + TW
    put("f", [cubic((XF + TW * 1.6, A - 60), (XF + TW * 1.2, A + 10), (XF, A + 10), (XF, A - 140), 20) + [(XF, 0)],
              [(XF - TW, X), (XF + TW * 1.15, X)]], XF + TW * 1.5 + SB * 0.6, XF)
    KW = RX * 1.6
    put("k", [[(SB, A), (SB, 0)], [(SB + KW, X), (SB, X * 0.37)], [(SB + KW * 0.3, X * 0.53), (SB + KW * 1.04, 0)]], SB + KW * 1.04 + SB, SB + KW / 2)
    VW = RX * 2.05
    put("v", [[(SB, X), (SB + VW / 2, 0), (SB + VW, X)]], SB + VW + SB)
    WW = RX * 3.05
    put("w", [[(SB, X), (SB + WW / 4, 0), (SB + WW / 2, X), (SB + WW * 3 / 4, 0), (SB + WW, X)]], SB + WW + SB)
    XW = RX * 1.9
    put("x", [[(SB, X), (SB + XW, 0)], [(SB + XW, X), (SB, 0)]], SB + XW + SB)
    yk = (VW / 2) / X
    put("y", [[(SB, X), (SB + VW / 2, 0)], [(SB + VW, X), (SB + VW - (X - D) * yk, D)]], SB + VW + SB, SB + VW / 2)
    ZW = RX * 1.8
    put("z", [[(SB, X), (SB + ZW, X), (SB, 0), (SB + ZW, 0)]], SB + ZW + SB)
    S = L.G["S"][0]
    xs = [p[0] for s in S for p in s]; ys = [p[1] for s in S for p in s]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    SW = RX * 1.7
    put("s", [[(SB + (p[0] - x0) * SW / (x1 - x0), (p[1] - y0) * X / (y1 - y0)) for p in s] for s in S], SB + SW + SB)

    def acute(cx): return [(cx - 25, X + 105), (cx + 55, X + 215)]
    def dier(cx): return middot(cx - 70, X + 160) + middot(cx + 70, X + 160)
    def tilde(cx): return [cubic((cx - 100, X + 120), (cx - 50, X + 215), (cx + 20, X + 100), (cx + 100, X + 185), 20)]
    def acc(src, dst, marks):
        s, adv, acx = G[src]
        put(dst, [list(p) for p in s] + marks(acx), adv, acx)
    acc("a", "á", lambda c: [acute(c)]); acc("e", "é", lambda c: [acute(c)]); acc("ı", "í", lambda c: [acute(c)])
    acc("o", "ó", lambda c: [acute(c)]); acc("u", "ú", lambda c: [acute(c)]); acc("u", "ü", dier)
    acc("n", "ñ", lambda c: tilde(c)); acc("a", "à", lambda c: [[(c + 30, X + 105), (c - 50, X + 215)]])
    from glyphs_ext import extend_lower
    extend_lower(G, X, A, put, SB)
    G["space"] = ([], X * 0.62, 0)
    return G
