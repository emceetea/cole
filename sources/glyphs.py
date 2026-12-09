# Diseño de trazos (línea central) de «Dictados Escolar».
# Unidades de diseño: altura x = 400, ascendentes 800, descendentes -400, mayúsculas 760.
# Todas las minúsculas empiezan y acaban en el punto de unión (0, J) / (avance, J).
import math

X, A, DSC, CAP = 400, 846, -457, 849
CAPK = CAP / 760
SYMK = 600 / 760              # signos altos: tamaño de siempre
NUMK = 849 / 700              # números: hasta la línea de arriba
J = 240                      # altura del punto de unión (0,6 de la altura x)
K = 1 / math.tan(math.radians(56))   # avance horizontal por unidad de subida (diagonal a 60°)
R = 45                       # radio de los redondeos

# ---------- primitivas ----------
def arc(cx, cy, rx, ry, a0, a1, n=None):
    n = n or max(8, int(abs(a1 - a0) / 3))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def cubic(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; m = 1 - t
        out.append((m**3*p0[0] + 3*m*m*t*p1[0] + 3*m*t*t*p2[0] + t**3*p3[0],
                    m**3*p0[1] + 3*m*m*t*p1[1] + 3*m*t*t*p2[1] + t**3*p3[1]))
    return out

def poly(*pts, r=None):
    """Polilínea con esquinas redondeadas. pts: (x,y) o (x,y,radio)."""
    P = [(p[0], p[1]) for p in pts]
    rad = [p[2] if len(p) > 2 else (r or 0) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        rr = rad[i]
        if rr <= 0:
            out.append(b); continue
        def unit(u, v):
            d = math.hypot(v[0]-u[0], v[1]-u[1]) or 1
            return ((v[0]-u[0])/d, (v[1]-u[1])/d), d
        u1, d1 = unit(b, a); u2, d2 = unit(b, c)
        t = min(rr, d1 * 0.5, d2 * 0.5)
        p1 = (b[0] + u1[0]*t, b[1] + u1[1]*t); p2 = (b[0] + u2[0]*t, b[1] + u2[1]*t)
        out += cubic(p1, (p1[0]+(b[0]-p1[0])*0.55, p1[1]+(b[1]-p1[1])*0.55),
                     (p2[0]+(b[0]-p2[0])*0.55, p2[1]+(b[1]-p2[1])*0.55), p2, 10)
    out.append(P[-1])
    return out

def join(*parts):
    out = []
    for p in parts:
        out += p
    return out

def dot(x, y, r=11):
    return arc(x, y, r, r, 0, 360, 24)

def thick(p0, p1, w=10):
    """Trazo recto más grueso: varias líneas paralelas."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    return [[(p0[0] + nx * o, p0[1] + ny * o), (p1[0] + nx * o, p1[1] + ny * o)] for o in (-w, 0, w)]

def middot(x, y):
    """Punto de la i y la j: entre el punto normal y el de los signos."""
    return [arc(x, y, rr, rr, 0, 360, 24) for rr in (6, 14, 20)]

def bigdot(x, y):
    """Punto de puntuación grueso: varios anillos concéntricos."""
    return [arc(x, y, rr, rr, 0, 360, 24) for rr in (8, 18, 26)]

def _dot_old(x, y):
    return [(x, y), (x + 0.1, y)]

DJ = (math.cos(math.radians(65)), math.sin(math.radians(65)))   # dirección común de las uniones: recta del punto de unión a lo alto del palo (≈59°)
TH = math.atan2(DJ[1], DJ[0])
CURV = 6        # grados de curvatura del trazo de unión (0 = recto)
def _dir(deg): return (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
def foot(x, ytop=None, w=165, r=42):
    """Bajada por un palo en x, curva redonda abajo y salida casi recta hasta el punto de unión:
    un arco muy suave que llega con la inclinación común."""
    th = math.degrees(TH)
    phi = th - CURV - 90                     # el arco de abajo termina con la tangente algo más tumbada
    E = (x + r + r * math.cos(math.radians(phi)), r + r * math.sin(math.radians(phi)))
    adv = E[0] + (J - E[1]) * DJ[0] / DJ[1]
    k = math.hypot(adv - E[0], J - E[1]) / 3
    d1 = _dir(th - CURV)
    pts = ([(x, ytop)] if ytop is not None and ytop > r else [])
    pts += [(x, r)] + arc(x + r, r, r, r, 180, 360 + phi, 24)[1:]
    pts += cubic(E, (E[0] + d1[0] * k, E[1] + d1[1] * k), (adv - DJ[0] * k, J - DJ[1] * k), (adv, J), 16)[1:]
    return pts, adv
def foot_diag(L0, d, R=42):
    """Bajada diagonal desde L0 (dirección d), curva redonda abajo y salida suave como foot."""
    dn = math.hypot(*d); d = (d[0] / dn, d[1] / dn)
    n = (-d[1], d[0])
    if n[1] < 0: n = (-n[0], -n[1])
    t = (R - R * n[1] - L0[1]) / d[1]
    T = (L0[0] + t * d[0], L0[1] + t * d[1]); C = (T[0] + R * n[0], T[1] + R * n[1])
    a0 = math.degrees(math.atan2(-n[1], -n[0])) % 360
    th = math.degrees(TH); phi = th - CURV - 90
    E = (C[0] + R * math.cos(math.radians(phi)), R + R * math.sin(math.radians(phi)))
    adv = E[0] + (J - E[1]) * DJ[0] / DJ[1]
    k = math.hypot(adv - E[0], J - E[1]) / 3
    d1 = _dir(th - CURV)
    pts = [L0, T] + arc(C[0], R, R, R, a0, 360 + phi, 24)[1:]
    pts += cubic(E, (E[0] + d1[0] * k, E[1] + d1[1] * k), (adv - DJ[0] * k, J - DJ[1] * k), (adv, J), 16)[1:]
    return pts, adv
def exit_base(xb, r=42):
    """Salida desde un trazo horizontal en la base (z): curva pequeña y arco muy suave al punto de unión."""
    th = math.degrees(TH)
    phi = th - CURV - 90
    E = (xb + r * math.cos(math.radians(phi)), r + r * math.sin(math.radians(phi)))
    adv = E[0] + (J - E[1]) * DJ[0] / DJ[1]
    k = math.hypot(adv - E[0], J - E[1]) / 3; d1 = _dir(th - CURV)
    pts = arc(xb, r, r, r, -90, phi, 12) + cubic(E, (E[0] + d1[0] * k, E[1] + d1[1] * k), (adv - DJ[0] * k, J - DJ[1] * k), (adv, J), 16)[1:]
    return pts, adv
def exit_from(x, y0=None, r=R):
    """Bajada por un palo en x hasta la base y diagonal de salida al punto de unión."""
    return foot(x, y0)

KIN = DJ[0] / DJ[1]          # avance horizontal por unidad de subida en la entrada
def entry_top(x=None, top=X, r=22):
    """Entrada casi recta desde el punto de unión hasta lo alto del palo: sale con la inclinación
    común y llega un poco más empinada (arco muy suave)."""
    x = (top - J) * KIN if x is None else x
    k = math.hypot(x, top - J) / 3
    d2 = _dir(math.degrees(TH) + CURV)
    c = cubic((0, J), (DJ[0] * k, J + DJ[1] * k), (x - d2[0] * k, top - d2[1] * k), (x, top), 14)
    return c[:-1] + [(x, top, r)], x
# ---------- minúsculas ----------
G = {}      # nombre -> (trazos, avance, x_acento)

def put(ch, strokes, adv, acx):
    G[ch] = (strokes, adv, acx)

S0 = (X - J) * KIN          # x del primer palo

def arch(x0, x1, base=250, top=X):
    cx = (x0 + x1) / 2; rx = (x1 - x0) / 2
    return arc(cx, base, rx, top - base, 180, 0)

def ubottom(x0, x1, h=150):
    cx = (x0 + x1) / 2; rx = (x1 - x0) / 2
    return arc(cx, h, rx, h, 180, 360)

# n, m: la entrada sube y gira en gancho redondeado hacia el palo
HK = 0
def hook_entry():
    """Entrada de n/m: arco que sube desde el punto de unión y baja por el primer palo."""
    xs = 175
    # subida recta con la inclinación de las uniones y curva solo arriba, junto a la línea
    A = ((X - 60 - J) * KIN, X - 60)
    up = cubic((0, J), (A[0] / 3, J + (A[1] - J) / 3), (A[0] * 2 / 3, J + (A[1] - J) * 2 / 3), A, 10)
    return join(up, cubic(A, (A[0] + DJ[0] * 45, A[1] + DJ[1] * 45), (xs - 75, X + 12), (xs - 25, X - 2), 14)[1:],
                cubic((xs - 25, X - 2), (xs - 5, X - 10), (xs, X - 40), (xs, X - 80), 8)[1:]), xs

def mk_n(stems):
    pts, x = hook_entry()
    stems = [x] + [x + (st - stems[0]) for st in stems[1:]]
    pts = pts + [(x, 0)]
    for i in range(len(stems) - 1):
        pts += [(stems[i], 250)] + arch(stems[i], stems[i + 1])
        if i < len(stems) - 2:
            pts += [(stems[i + 1], 0)]
    ex, adv = exit_from(stems[-1], 250)
    return [pts + ex], adv, stems

W1 = 285
strokes, adv, st = mk_n([0, W1]); put("n", strokes, adv, (st[0] + st[1]) / 2)
strokes, adv, st = mk_n([0, 260, 520]); put("m", strokes, adv, (st[0] + st[2]) / 2)

# p: como la n con el primer palo largo
e, x = entry_top()
pts = poly(*e, (x, DSC + 8)) + [(x, 250)] + arch(x, x + W1)
ex, adv = exit_from(x + W1, 250)
put("p", [pts + ex], adv, x + W1 / 2)

# i
e, x = entry_top()
ex, adv = foot(x, X)
put("i", [poly(*e) + ex[1:]], adv, x)
G["i"][0].extend(middot(x + 6, X + 135))
put("ı", [poly(*e) + ex[1:]], adv, x)

# u
def mk_u(stems, ex0=None):
    e, x = entry_top(ex0)
    pts = poly(*e, (x, 130))
    for i in range(len(stems) - 1):
        pts += ubottom(stems[i], stems[i + 1]) + [(stems[i + 1], X)]
        if i < len(stems) - 2:
            pts += [(stems[i + 1], 130)]
    return pts
st = [S0, S0 + W1]
pts = mk_u(st, S0); ex, adv = exit_from(st[-1], X)
put("u", [pts + ex], adv, (st[0] + st[1]) / 2)

# t: alta, con la barra cerca de la parte de arriba
e, x = entry_top()
TT = A + 4
ex, adv = foot(x, TT)
tin = cubic((0, J), (40 * DJ[0], J + 40 * DJ[1]), (x - 4, X + 10), (x, X + 70), 14)
put("t", [tin + [(x, TT)] + ex[1:],
          [(x - 90, X + 150), (x + 90, X + 150)]], adv, x)

def desc_loop(xs, side=-1, top_cross=-60):
    """Bucle descendente (g, j, y): baja por xs, gira y sube cruzando el palo."""
    xl = xs + side * 105
    adv = xs + 175
    return join([(xs, DSC + 110)],
                cubic((xs, DSC + 110), (xs, DSC - 25), (xl, DSC - 25), (xl, DSC + 100), 16),
                cubic((xl, DSC + 100), (xl, -120), (xs + 40, -20), (adv - 40, J - 60), 16),
                [(adv, J)]), adv


# l, b, h, k, f: diagonal larga hasta el bucle
def loop_top(xs, top=A, w=125):
    """Subida desde J que cruza el palo, sube recta por la derecha del bucle,
    lo cierra arriba y baja por el palo en xs (bucle derecho, sin inclinar)."""
    xr = xs + w
    yb = J + xr * DJ[1] / DJ[0] + 20  # donde empieza el tramo recto
    r = w / 2
    return join([(0, J)],
                cubic((0, J), (xr * 0.45, J + xr * 0.45 * DJ[1] / DJ[0]), (xr, yb - 75), (xr, yb), 24)[1:],
                [(xr, top - r)],
                arc(xs + r, top - r, r, r * 1.05, 0, 180, 30)[1:],
                [(xs, top - r - 10)])

XS = 95
lp = loop_top(XS)
ex, adv = foot(XS, A - 80)
put("l", [lp + ex[1:]], adv, XS)

# h
lp = loop_top(XS)
pts = lp + [(XS, 0), (XS, 250)] + arch(XS, XS + W1)
ex, adv = exit_from(XS + W1, 250)
put("h", [pts + ex], adv, XS + W1 / 2)

# k (estilo Massallera, según el dibujo de Santiago): bucle alto, palo, brazo recto que sube
# en diagonal hasta la línea y pierna que baja en diagonal hasta la base con salida redonda
lp = loop_top(XS)
KA0 = (XS, 195); KA1 = (XS + 255, X)
Bk = (KA0[0] + 0.3 * (KA1[0] - KA0[0]), KA0[1] + 0.3 * (KA1[1] - KA0[1]))
lg, adv = foot_diag(Bk, (XS + 255 - Bk[0], -Bk[1]))
pts = lp + [(XS, 0), KA0, Bk] + lg[1:]
put("k", [pts, [KA0, KA1]], adv, XS + 110)

# f: bucle arriba y bucle abajo a la izquierda que cruza el palo hacia la salida
lp = loop_top(XS)
lpd, adv = desc_loop(XS)
put("f", [lp + [(XS, DSC + 110)] + lpd], adv, XS)

# letras redondas: el óvalo apoya su lado izquierdo en el punto de unión
RX, RY = 180, 200
CX = RX + 2

def bowl(a0, a1, cx=CX, rx=RX):
    return arc(cx, 200, rx, RY, a0, a1)

# a, d, g, q
XR = CX + RX + 4
def mk_a(top=X):
    return bowl(25, 385) + [(XR, X - 10)] + ([(XR, top)] if top != X else [(XR, X)])
ex, adv = foot(XR, X)
put("a", [mk_a() + ex[1:]], adv, CX)
ex, adv = foot(XR, A + 3)
put("d", [mk_a(A + 3) + ex[1:]], adv, CX)

lp, adv = desc_loop(XR)
pts = mk_a() + [(XR, X)] + [(XR, DSC + 110)] + lp
put("g", [pts], adv, CX)

pts = mk_a() + [(XR, X), (XR, DSC + 8)]
ex, adv = foot(XR, 150)
bar = [(XR - 90, -150), (XR + 90, -150)]
put("q", [pts, ex, bar], adv, CX)

# c: óvalo abierto con el fondo redondo (como la a) y salida curva hasta J
cb = bowl(58, 288)
end = cb[-1]
adv = CX + RX + 75
put("c", [[(CX + 88, X - 62)] + cb + cubic(end, (end[0] + 55, end[1] + 18), (adv - 95 * DJ[0], J - 95 * DJ[1]), (adv, J), 16)[1:]],
    adv, CX)


def hammock(P, t, B, adv):
    """Colita en U: baja desde P (tangente t) hasta el fondo redondo B y sube al punto de unión."""
    tn = math.hypot(*t); t = (t[0] / tn, t[1] / tn)
    k1 = math.hypot(B[0] - P[0], B[1] - P[1]) * 0.55
    c1 = cubic(P, (P[0] + t[0] * k1, P[1] + t[1] * k1), (B[0] - k1 * 0.75, B[1]), B, 18)
    k2 = math.hypot(adv - B[0], J - B[1]) * 0.45
    c2 = cubic(B, (B[0] + k2, B[1]), (adv - DJ[0] * k2, J - DJ[1] * k2), (adv, J), 18)
    return c1 + c2[1:]

def swing(e, t, vy=45, dv=40):
    """Salida en columpio: desde e (con tangente t, hacia abajo a la derecha) baja en curva hasta
    cerca de la base y sube con la inclinación común hasta el punto de unión."""
    tn = math.hypot(*t); t = (t[0] / tn, t[1] / tn)
    V = (e[0] + dv, vy)
    k1 = math.hypot(V[0] - e[0], V[1] - e[1]) * 0.45
    c1 = cubic(e, (e[0] + t[0] * k1, e[1] + t[1] * k1), (V[0] - k1 * 0.8, V[1]), V, 18)
    th = math.degrees(TH); phi = th - CURV - 90
    r = 40
    E = (V[0] + r * math.cos(math.radians(phi)), r + r * math.sin(math.radians(phi)) + (vy - 0))
    adv = V[0] + 30 + (J - vy) * DJ[0] / DJ[1] + 10
    k2 = math.hypot(adv - V[0], J - V[1]) / 3
    c2 = cubic(V, (V[0] + k2, V[1]), (adv - DJ[0] * k2, J - DJ[1] * k2), (adv, J), 18)
    return c1 + c2[1:], adv

# o: óvalo cerrado arriba, ojal y cola hasta el punto de unión
def eyelet(x, y, dx=-6, reach=None):
    """Lazo interior (antihorario) que cuelga de (x,y) y cola casi horizontal hasta J."""
    rx, ry = 43, 86
    a_end = 180 + math.degrees(math.asin(min(1, (y - ry - 273) / ry)))   # arranque de la U a la misma altura que en la o
    loop = arc(x, y - ry, rx, ry, 90, a_end)
    e = loop[-1]
    a = math.radians(a_end); t = (-rx * math.sin(a), ry * math.cos(a))
    adv = (reach if reach is not None else e[0]) + 115
    tail = hammock(e, t, (e[0] + 0.52 * (adv - e[0]), 157), adv)
    return join(loop, tail[1:]), adv

top = (CX + 10, X)
def round_loop(x, y, r=58, reach=None):
    """Lazo redondo (antihorario) que cuelga de (x,y): baja por la izquierda, da la vuelta
    y sale por la derecha como cola hacia el punto de unión."""
    loop = cubic((x, y), (x + r * 0.25, y + 4), (x + r * 0.35, y - 2), (x + r * 0.4, y), 4)[0:1] + arc(x + r * 0.15, y - r, r * 0.9, r, 95, 345)
    e = loop[-1]
    adv = (reach if reach is not None else e[0]) + 110
    tail = cubic(e, (e[0] + 40, e[1] - 4), (adv - 45, J + 2), (adv, J), 16)
    return join(loop, tail[1:]), adv

def tilted(cx, cy, rx, ry, rot, a0, a1, n=90):
    out = []
    c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * c - y * sn, cy + x * sn + y * c))
    return out

# o: óvalo algo inclinado (como escrito a mano), lazo estrecho dentro arriba a la derecha
# y salida casi horizontal que cruza el lado derecho y sube al final
ov = tilted(CX, 200, RX * 0.95, RY, -8, 95, 448)
T = ov[-1]
M = (CX + RX * 0.62, 215)
adv = CX + RX + 105
leaf = cubic(T, (T[0] + 35, T[1] - 55), (M[0] - 55, M[1] + 25), M, 40)
adv = CX + RX + 105
LA = (math.cos(math.radians(50)), math.sin(math.radians(50)))   # inclinación de la unión tras la o
P0 = (258, 275); B0 = (350, 186)          # arranque y fondo de la U (medidos en el dibujo)
iP = min(range(len(leaf)), key=lambda i: math.hypot(leaf[i][0] - P0[0], leaf[i][1] - P0[1]))
P = leaf[iP]; tP = (leaf[iP][0] - leaf[iP - 1][0], leaf[iP][1] - leaf[iP - 1][1]); tn = math.hypot(*tP); tP = (tP[0] / tn, tP[1] / tn)
leaf = leaf[:iP + 1]
k1 = math.hypot(B0[0] - P[0], B0[1] - P[1]) * 0.5
c1 = cubic(P, (P[0] + tP[0] * k1, P[1] + tP[1] * k1), (B0[0] - k1, B0[1]), B0, 20)
k2 = math.hypot(adv - B0[0], J - B0[1]) * 0.45
c2 = cubic(B0, (B0[0] + k2, B0[1]), (adv - LA[0] * k2, J - LA[1] * k2), (adv, J), 20)
tail = c1 + c2[1:]
put("o", [ov + leaf[1:] + tail[1:]], adv, CX)

# b
lp = loop_top(XS)
xb = XS + 276
pts = lp + [(XS, 110)] + cubic((XS, 110), (XS, -52), (xb, -52), (xb, 200), 18) \
    + cubic((xb, 200), (xb, 340), (xb - 50, 400), (xb - 90, 400), 12)
ey, adv = eyelet(*pts[-1], reach=xb)
put("b", [pts + ey], adv, XS + 80)

# v, w
def mk_v(stems):
    xr = stems[-1]
    adv = xr + 120
    if False:
        e, x = entry_top()
        mid = (stems[0] + xr) / 2
        body = poly(*e) + cubic((x, X), (x + 5, 200), (mid - 30, 10), (mid, 0), 14)[1:] \
            + cubic((mid, 0), (mid + 30, 10), (xr - 5, 200), (xr, X - 30), 14)[1:]
    else:
        body = mk_u(stems)[:-1]
        while body and abs(body[-1][0] - xr) < 1 and body[-1][1] > 200: body.pop()
        body = body + [(xr, 200)]
    # remate como el de la b: sube, se curva hacia la izquierda y cierra el lacito con la colita
    top = cubic((xr, 200), (xr, 340), (xr - 50, X), (xr - 90, X), 12)
    pts = body + top[1:]
    ey, adv = eyelet(*pts[-1], reach=xr)
    pts = pts + ey
    return pts, adv
# v: la b sin el palo alto (misma panza, mismo ancho y mismo remate)
e, x = entry_top()
xv = x + 276
pts = poly(*e) + [(x, 110)] + cubic((x, 110), (x, -52), (xv, -52), (xv, 200), 18)[1:] \
    + cubic((xv, 200), (xv, 340), (xv - 50, 400), (xv - 90, 400), 12)[1:]
ey, adv = eyelet(*pts[-1], reach=xv)
put("v", [pts + ey], adv, x + 120)
# w: dos v juntas
e, x = entry_top()
xm = x + 246; xw = xm + 276
pts = poly(*e) + [(x, 110)] + cubic((x, 110), (x, -52), (xm, -52), (xm, 200), 18)[1:] \
    + [(xm, X), (xm, 110)] + cubic((xm, 110), (xm, -52), (xw, -52), (xw, 200), 18)[1:] \
    + cubic((xw, 200), (xw, 340), (xw - 50, 400), (xw - 90, 400), 12)[1:]
ey, adv = eyelet(*pts[-1], reach=xw)
put("w", [pts + ey], adv, xm)

# e: óvalo con barra curva que sale del lado izquierdo (punto de unión) y sube al lado derecho
EC, ERX, ERY = 172, 172, 200
xl = EC - ERX * math.sqrt(1 - ((J - 200) / ERY) ** 2)
pr = (EC + ERX * math.cos(math.radians(28)), 200 + ERY * math.sin(math.radians(28)))
pts = join([(0, J), (xl, J)], cubic((xl, J), (60, 195), (pr[0] - 70, 205), pr, 16)[1:],
           arc(EC, 200, ERX, ERY, 28, 318)[1:])
end = pts[-1]
adv = end[0] + (J - end[1]) * K
put("e", [pts + [(adv, J)]], adv, EC)

# s: diagonal hasta el pico, barriga a la derecha, rizo abajo a la izquierda y salida desde la base
XP0 = (X + 40 - J) * 0.58
xp = (X - J) * KIN                          # la subida lleva la misma inclinación que las uniones
P = (xp, X)
bot = (xp + 25, 0)
pts = join(cubic((0, J), (P[0] / 3, J + (P[1] - J) / 3), (P[0] * 2 / 3, J + (P[1] - J) * 2 / 3), P, 14), cubic(P, (xp + 50, X - 40), (xp + 158, 260), (xp + 140, 140), 18)[1:],
           cubic((xp + 140, 140), (xp + 128, 30), (xp + 72, 0), bot, 12)[1:],
           cubic(bot, (xp - 18, 0), (xp - 54, 26), (xp - 44, 82), 10)[1:])
adv = bot[0] + 235 + (XP0 - xp)          # mismo ancho total que antes
# un 10 % más ancha: se ensancha la barriga y el rizo desde el pico; la subida no cambia
SW = 1.10
iP = min(range(len(pts)), key=lambda i: (pts[i][0] - xp) ** 2 + (pts[i][1] - X) ** 2)
pts = pts[:iP + 1] + [(xp + (px - xp) * SW if px > xp else px, py) for px, py in pts[iP + 1:]]
bot = (xp + (bot[0] - xp) * SW, 0)
adv = adv * SW
ex = cubic(bot, (bot[0] + 100 * SW, 5), (adv - DJ[0] * 100, J - DJ[1] * 100), (adv, J), 16)
put("s", [pts, ex], adv, xp + 44)

# r: diagonal hasta el pico (algo por encima de la altura x), bandera corta a la derecha
# y palo que baja ligeramente inclinado hasta la base, con pie y salida
# r: calcada del modelo dibujado por Santiago: pico, pequeña bajada, onda horizontal
# hacia la derecha, esquina redonda y bajada en diagonal hacia la izquierda con fondo redondo
x1 = S0
P = (x1, X)
adv = 445
pts = join([(0, J), P, (110, 346)],
           cubic((110, 346), (130, 326), (175, 330), (208, 342), 12)[1:],
           cubic((208, 342), (240, 352), (278, 356), (292, 330), 12)[1:],
           cubic((292, 330), (302, 310), (282, 282), (264, 252), 10)[1:],
           cubic((264, 252), (238, 210), (198, 160), (194, 92), 16)[1:],
           cubic((194, 92), (190, 25), (228, 0), (266, 0), 12)[1:],
           cubic((266, 0), (335, 0), (adv - 90 * DJ[0], J - 90 * DJ[1]), (adv, J), 18)[1:])
put("r", [pts], adv, 200)

# j
e, x = entry_top()
lp, adv = desc_loop(x)
put("j", [poly(*e, (x, DSC + 110)) + lp] + middot(x + 6, X + 135), adv, x)
put("ȷ", [poly(*e, (x, DSC + 110)) + lp], adv, x)

# y
st = [S0, S0 + W1]
pts = mk_u(st)
lp, adv = desc_loop(st[-1])
put("y", [pts + [(st[-1], DSC + 110)] + lp], adv, (st[0] + st[1]) / 2)

# x: «ↄc» espalda con espalda
xa = 120
s1 = join([(0, J)], cubic((0, J), (DJ[0] * 50, J + DJ[1] * 50), (60, X), (xa, X), 12), arc(xa, 200, 115, 200, 90, -90)[1:],
          cubic((xa, 0), (60, 0), (40, 15), (25, 45), 8))
xc = xa + 230
s2 = [(xc + 70, X - 40)] + arc(xc, 200, 115, 200, 60, 313.7)
end = s2[-1]
k = 60; d1 = _dir(math.degrees(TH) - CURV)
adv = end[0] + (J - end[1]) * KIN + 20
s2 += cubic(end, (end[0] + d1[0] * k, end[1] + d1[1] * k), (adv - DJ[0] * k, J - DJ[1] * k), (adv, J), 14)[1:]
put("x", [s1, s2], adv, (xa + xc) / 2)

# z
ez, zx = entry_top(None, X, 0)
zpts = poly(*ez[:-1], (zx, X, 20), (zx + 225, X, 15), (zx - 20, 0, 20), (zx + 195, 0))
ex, zadv = exit_base(zx + 195, 36)
put("z", [zpts + ex[1:]], zadv, zx + 100)

# ---------- acentos ----------
def acute(cx, base=X):
    return [(cx - 25, base + 85), (cx + 55, base + 195)]
def dier(cx, base=X):
    return middot(cx - 60, base + 140) + middot(cx + 60, base + 140)
def tilde(cx, base=X):
    return [cubic((cx - 130, base + 140), (cx - 55, base + 230), (cx + 55, base + 50), (cx + 130, base + 140), 24)]

def accented(src, dst, marks):
    s, adv, acx = G[src]
    put(dst, [list(p) for p in s] + marks(acx), adv, acx)

accented("a", "á", lambda c: [acute(c)])
accented("e", "é", lambda c: [acute(c)])
accented("ı", "í", lambda c: [acute(c)])
accented("o", "ó", lambda c: [acute(c)])
accented("u", "ú", lambda c: [acute(c)])
accented("u", "ü", lambda c: dier(c))
accented("n", "ñ", lambda c: tilde(c))
accented("a", "à", lambda c: [[(c + 30, X + 85), (c - 50, X + 195)]])

# ---------- mayúsculas de imprenta ----------
C = 760
SB = 60
def cap(ch, strokes, w, acx=None):
    sh = [[(p[0] * CAPK + SB, p[1] * CAPK) for p in s] for s in strokes]
    w = w * CAPK
    put(ch, sh, w + 2 * SB, (acx * CAPK if acx is not None else w / 2) + SB)

def hbowl(x0, y0, y1, w):
    """Semióvalo derecho entre y0 e y1 partiendo de x0."""
    cy = (y0 + y1) / 2; ry = (y1 - y0) / 2
    return [(x0, y1)] + arc(x0 + w - ry, cy, ry, ry, 90, -90) + [(x0, y0)] if w > ry else arc(x0, cy, w, ry, 90, -90)

def rbowl(x0, ya, yb, w):
    cy = (ya + yb) / 2; ry = (yb - ya) / 2
    rx = min(w, ry * 1.1)
    xs = x0 + w - rx
    return [(x0, yb), (xs, yb)] + arc(xs, cy, rx, ry, 90, -90) + [(x0, ya)]

cap("A", [[(0, 0), (250, C), (500, 0)], [(85, 250), (415, 250)]], 500)
cap("B", [[(0, 0), (0, C)], rbowl(0, 400, C, 360), rbowl(0, 0, 400, 410)], 410)
cap("C", [arc(330, C / 2, 330, C / 2, 50, 310)], 560)
cap("D", [[(0, 0), (0, C)], rbowl(0, 0, C, 480)], 480)
cap("E", [[(380, C), (0, C), (0, 0), (380, 0)], [(0, 395), (320, 395)]], 380)
cap("F", [[(380, C), (0, C), (0, 0)], [(0, 395), (320, 395)]], 380)
cap("G", [arc(340, C / 2, 340, C / 2, 50, 360) + [(680, 330)], [(430, 330), (680, 330)]], 680)
cap("H", [[(0, 0), (0, C)], [(470, 0), (470, C)], [(0, 395), (470, 395)]], 470)
cap("I", [[(20, 0), (20, C)]], 40)
cap("J", [[(330, C), (330, 220)] + arc(165, 220, 165, 220, 0, -180)[1:]], 330)
cap("K", [[(0, 0), (0, C)], [(430, C), (0, 300)], [(150, 440), (450, 0)]], 450)
cap("L", [[(0, C), (0, 0), (360, 0)]], 360)
cap("M", [[(0, 0), (30, C), (300, 120), (570, C), (600, 0)]], 600)
cap("N", [[(0, 0), (0, C), (480, 0), (480, C)]], 480)
cap("O", [arc(360, C / 2, 360, C / 2, 0, 360, 120)], 720)
cap("P", [[(0, 0), (0, C)], rbowl(0, 340, C, 380)], 380)
cap("Q", [arc(360, C / 2, 360, C / 2, 0, 360, 120), [(430, 170), (640, -60)]], 720)
cap("R", [[(0, 0), (0, C)], rbowl(0, 340, C, 380), [(170, 340), (420, 0)]], 420)
cap("S", [cubic((420, 640), (360, C + 20), (40, C + 40), (40, 570), 20)
          + cubic((40, 570), (40, 420), (420, 380), (420, 200), 20)[1:]
          + cubic((420, 200), (420, -40), (60, -40), (10, 130), 20)[1:]], 430)
cap("T", [[(0, C), (500, C)], [(250, C), (250, 0)]], 500)
cap("U", [[(0, C), (0, 230)] + arc(230, 230, 230, 230, 180, 360)[1:] + [(460, C)]], 460)
cap("V", [[(0, C), (250, 0), (500, C)]], 500)
cap("W", [[(0, C), (170, 0), (360, C - 120), (550, 0), (720, C)]], 720)
cap("X", [[(0, C), (460, 0)], [(460, C), (0, 0)]], 460)
cap("Y", [[(0, C), (240, 380), (480, C)], [(240, 380), (240, 0)]], 480)
cap("Z", [[(20, C), (440, C), (0, 0), (450, 0)]], 450)

def fit_y(ch, lo, hi):
    """Ajusta la altura de un glifo para que su trazo vaya exactamente de lo a hi."""
    st, adv, acx = G[ch]
    ys = [p[1] for s_ in st for p in s_]
    a, b = min(ys), max(ys)
    G[ch] = ([[(p[0], lo + (p[1] - a) * (hi - lo) / (b - a)) for p in s_] for s_ in st], adv, acx)
fit_y("S", 0, CAP)

def acc_cap(src, dst, marks):
    s, adv, acx = G[src]
    put(dst, [list(p) for p in s] + marks(acx), adv, acx)
acc_cap("A", "Á", lambda c: [acute(c, CAP - 75)])
acc_cap("E", "É", lambda c: [acute(c, CAP - 75)])
acc_cap("I", "Í", lambda c: [acute(c, CAP - 75)])
acc_cap("O", "Ó", lambda c: [acute(c, CAP - 75)])
acc_cap("U", "Ú", lambda c: [acute(c, CAP - 75)])
acc_cap("U", "Ü", lambda c: dier(c, CAP - 75))
acc_cap("N", "Ñ", lambda c: tilde(c, CAP - 70))

# ---------- números ----------
N = 700
def num(ch, strokes, w):
    sh = [[(p[0] * NUMK + SB, p[1] * NUMK) for p in s_] for s_ in strokes]
    put(ch, sh, w * NUMK + 2 * SB, w * NUMK / 2 + SB)
BC = (210, 190, 200, 190)      # círculo de abajo común (3, 5, 6, 8)
TC = (210, 540, 182, 160)      # círculo de arriba común (3, 8, 9)
def bot(a0, a1, n=80): return arc(BC[0], BC[1], BC[2], BC[3], a0, a1, n)
def topc(a0, a1, n=70): return arc(TC[0], TC[1], TC[2], TC[3], a0, a1, n)
num("0", [arc(215, N / 2, 205, N / 2, 90, 450, 100)], 430)
num("1", [[(40, N - 160), (230, N), (230, 0)]], 300)
num("2", [arc(210, 520, 180, 180, 165, -5) + cubic((390, 505), (385, 400), (300, 320), (0, 0), 16)[1:] + [(430, 0)]], 430)
num("3", [topc(160, -90) + bot(90, -160)[1:]], 420)
num("4", [[(330, 0), (330, N), (0, 200), (440, 200)]], 440)
num("5", [[(390, N), (60, N), (45, 410)] + bot(128, -160)], 420)
num("6", [cubic((378, 668), (316, 742), (26, 738), (10, 190), 22) + bot(180, 540)[1:]], 420)
num("7", [[(0, N), (420, N), (130, 0)]], 420)
num("8", [topc(270, 630), bot(90, 450)], 420)
num("9", [topc(0, 360) + cubic((392, 540), (392, 240), (315, -12), (40, 8), 20)[1:]], 420)

# ---------- signos ----------
TALL = set("'\"“”‘’/\\()[]{}|%$&?!@#*ºª°€")
def sym(ch, strokes, w, sb=40):
    if ch in TALL:
        strokes = [[(p[0], p[1] * SYMK) for p in s] for s in strokes]
    put(ch, [[(p[0] + sb, p[1]) for p in s] for s in strokes], w + 2 * sb, w / 2 + sb)
sym(".", bigdot(0, 26), 0, 50)
sym(",", thick((45, 45), (0, -110)), 45, 45)
sym(";", bigdot(25, X - 60) + thick((45, 45), (0, -110)), 50, 70)
sym(":", bigdot(0, X - 60) + bigdot(0, 26), 0, 70)
sym("!", [[(0, C), (0, 230)]] + bigdot(0, 26), 0, 80)
G["¡"] = (bigdot(46, X + 200) + [[(46, X + 70), (46, -130)]], 92, 46)
sym("?", [cubic((0, 560), (0, 780), (360, 790), (340, 560), 16) + cubic((340, 560), (330, 420), (170, 420), (170, 230), 16)[1:]] + bigdot(170, 26), 340, 70)
q = G["?"][0]
G["¿"] = ([[(480 - p[0], X + 40 - p[1]) for p in s] for s in q], 480, 240)
sym("-", [[(0, 250), (200, 250)]], 200)
sym("–", [[(0, 250), (400, 250)]], 400)
sym("—", [[(0, 250), (800, 250)]], 800)
sym("…", bigdot(0, 26) + bigdot(150, 26) + bigdot(300, 26), 300, 50)
sym("(", [cubic((150, C + 40), (-40, 560), (-40, 60), (150, -160), 30)], 120)
sym(")", [cubic((0, C + 40), (190, 560), (190, 60), (0, -160), 30)], 120)
sym("«", [[(150, 380), (0, 250), (150, 120)], [(320, 380), (170, 250), (320, 120)]], 320)
sym("»", [[(0, 380), (150, 250), (0, 120)], [(170, 380), (320, 250), (170, 120)]], 320)
sym("'", [[(0, C), (0, C - 180)]], 0)
sym("\"", [[(0, C), (0, C - 180)], [(120, C), (120, C - 180)]], 120)
sym("“", [[(30, C), (0, C - 130)], [(150, C), (120, C - 130)]], 150)
sym("”", [[(30, C), (0, C - 130)], [(150, C), (120, C - 130)]], 150)
sym("‘", [[(30, C), (0, C - 130)]], 30)
sym("’", [[(30, C), (0, C - 130)]], 30)
sym("/", [[(0, -100), (330, C + 40)]], 330)
sym("+", [[(0, 250), (400, 250)], [(200, 50), (200, 450)]], 400)
sym("=", [[(0, 330), (400, 330)], [(0, 170), (400, 170)]], 400)
sym("×", [[(0, 80), (340, 420)], [(0, 420), (340, 80)]], 340)
sym("%", [arc(100, 580, 100, 150, 0, 360, 60), [(520, C), (40, 0)], arc(460, 150, 100, 150, 0, 360, 60)], 560)
sym("º", [arc(110, 620, 100, 120, 0, 360, 60), [(0, 430), (220, 430)]], 220)
sym("ª", [arc(100, 620, 100, 120, 20, 380, 60) + [(200, 740), (200, 500)], [(0, 430), (220, 430)]], 220)
sym("°", [arc(100, 640, 100, 100, 0, 360, 60)], 200)
sym("·", [dot(0, 250)], 0)
sym("€", [arc(360, C / 2, 330, C / 2, 50, 310), [(0, 440), (420, 440)], [(0, 300), (380, 300)]], 600)
sym("*", [[(150, C), (150, 480)], [(20, 690), (280, 550)], [(20, 550), (280, 690)]], 300)
sym("#", [[(130, 680), (90, 0)], [(330, 680), (290, 0)], [(20, 470), (420, 470)], [(0, 220), (400, 220)]], 420)
sym("&", [cubic((480, 0), (100, 420), (80, 760), (260, 760), 20) + cubic((260, 760), (420, 760), (380, 520), (180, 420), 20)[1:]
          + cubic((180, 420), (-40, 300), (0, -20), (220, -10), 20)[1:] + [(460, 280)]], 480)
sym("@", [arc(400, 330, 380, 380, -20, 330, 80), arc(380, 330, 140, 160, 0, 360, 50), [(520, 480), (520, 140)] + arc(600, 140, 80, 80, 180, 360, 20)], 780)
sym("_", [[(0, -120), (450, -120)]], 450)
sym("[", [[(130, C + 40), (0, C + 40), (0, -160), (130, -160)]], 130)
sym("]", [[(0, C + 40), (130, C + 40), (130, -160), (0, -160)]], 130)
sym("→", [[(0, 250), (520, 250)], [(400, 360), (520, 250), (400, 140)]], 520)
sym("∧", [[(0, 0), (200, 450), (400, 0)]], 400)
sym("$", [cubic((380, 600), (320, 720), (20, 720), (40, 540), 20) + cubic((40, 540), (60, 380), (400, 400), (400, 200), 20)[1:]
          + cubic((400, 200), (400, 0), (60, -10), (10, 120), 20)[1:], [(210, 780), (210, -80)]], 410)
sym("<", [[(380, 450), (0, 250), (380, 50)]], 380)
sym(">", [[(0, 450), (380, 250), (0, 50)]], 380)
sym("|", [[(0, C + 40), (0, -160)]], 0)
sym("~", [cubic((0, 220), (60, 330), (180, 170), (300, 280), 20)], 300)
sym("^", [[(0, 500), (150, 700), (300, 500)]], 300)
sym("`", [[(0, 760), (80, 660)]], 80)
sym("\\", [[(0, C + 40), (330, -100)]], 330)
sym("{", [cubic((160, C + 40), (20, C + 40), (80, 330), (0, 300), 20) + cubic((0, 300), (80, 270), (20, -160), (160, -160), 20)[1:]], 160)
sym("}", [cubic((0, C + 40), (140, C + 40), (80, 330), (160, 300), 20) + cubic((160, 300), (80, 270), (140, -160), (0, -160), 20)[1:]], 160)

# ---------- uniones suaves ----------

# ---------- uniones: misma tangente exacta en el punto de unión ----------
from joins import smooth_joins, fix_entry
smooth_joins(G, J, DJ)

# ---------- ampliación GF Latin Core ----------
from glyphs_ext import extend_all
extend_all(G, put, X, A, CAP, 60, joined=True)

# ---------- entradas alternativas tras la o ----------
G_ALT = {}          # forma de cada minúscula cuando va detrás de una o
import numpy as _np
for _ch, (_st, _adv, _acx) in list(G.items()):
    if not (len(_ch) == 1 and _ch.isalpha() and _ch.islower()): continue
    _new, _hit = [], False
    for _s in _st:
        if len(_s) > 2 and abs(_s[0][0]) < 3 and abs(_s[0][1] - J) < 3:
            _a = _np.array(_s, float)
            _top = next((i for i in range(1, len(_a) - 1) if _a[i, 1] >= _a[i - 1, 1] and _a[i, 1] > _a[i + 1, 1] + 1e-9), len(_a) - 1)
            _cum = _np.r_[0, _np.cumsum(_np.hypot(*_np.diff(_a, axis=0).T))]
            _iq = int(_np.searchsorted(_cum, _cum[_top] * 0.82)); _iq = max(2, min(_iq, _top))
            _Q = _a[_iq]; _tq = _a[_iq] - _a[_iq - 1]; _tq = _tq / (_np.hypot(*_tq) or 1)
            _P = _np.array([0.0, J]); _la = _np.array(LA)
            _k = _np.hypot(*(_Q - _P)) * 0.42
            _c = cubic(tuple(_P), tuple(_P + _la * _k), tuple(_Q - _tq * _k), tuple(_Q), 28)
            _s = _c + [tuple(p) for p in _a[_iq + 1:]]; _hit = True
        _new.append(_s)
    if _hit: G_ALT[_ch] = (_new, _adv, _acx)
AFTER_O = "oòóôõöø"
