# «Cole Imprenta»: minúsculas de imprenta escolar (a y g de un solo ojo, palos rectos),
# con las mismas alturas que «Cole Ligada». Mayúsculas, números y signos se comparten.
import glyphs as L
from glyphs import X, A, DSC, CAP, J, arc, cubic, middot, acute, dier, tilde

G = {ch: v for ch, v in L.G.items() if not (ch.isalpha() and ch.islower() and ch not in "ªºµƒ") and ch not in "ıȷ"}

def put(ch, strokes, adv, acx=None):
    G[ch] = ([list(s) for s in strokes], adv, adv / 2 if acx is None else acx)

SB = 58                 # margen a cada lado (línea central)
RX, RY = 165, 200       # óvalo de a, b, d, g, o, p, q
CY = X / 2
W = 2 * RX
XR = SB + W             # lado derecho del óvalo
CX = SB + RX
ADV = XR + SB

def oval_ccw(cx=CX, a0=50):          # empieza arriba a la derecha y gira hacia la izquierda
    return arc(cx, CY, RX, RY, a0, a0 + 360, 120)
def oval_cw(cx=CX, a0=165):          # para b y p: sale del palo y gira hacia la derecha
    return arc(cx, CY, RX, RY, a0, a0 - 360, 120)

AW, AH = 145, 150       # puente de n, m, h, r
def bridge(x0, w=2 * AW):
    return [(x0, X - AH)] + arc(x0 + w / 2, X - AH, w / 2, AH, 180, 0, 40)[1:] + [(x0 + w, 0)]

# ---- redondas ----
put("o", [oval_ccw(a0=90)], ADV, CX)
put("a", [oval_ccw(), [(XR, X), (XR, 0)]], ADV, CX)
put("d", [oval_ccw(), [(XR, A), (XR, 0)]], ADV, CX)
put("q", [oval_ccw(), [(XR, X), (XR, DSC)]], ADV, CX)
put("g", [oval_ccw(), [(XR, X), (XR, -250)] + cubic((XR, -250), (XR, -470), (SB + 40, -480), (SB + 5, -360), 20)[1:]], ADV, CX)
put("b", [[(SB, A), (SB, 0)], oval_cw()], ADV, CX)
put("p", [[(SB, X), (SB, DSC)], oval_cw()], ADV, CX)
RC = 155
put("c", [arc(SB + RC, CY, RC, RY, 50, 312, 90)], SB + RC + RC * 0.66 + SB, SB + RC)
put("e", [[(SB, CY), (SB + 2 * RC, CY)] + arc(SB + RC, CY, RC, RY, 0, 318, 100)[1:]], SB + 2 * RC + SB, SB + RC)

# ---- palos y puentes ----
put("ı", [[(SB, X), (SB, 0)]], 2 * SB, SB)
put("i", [[(SB, X), (SB, 0)], *middot(SB, X + 170)], 2 * SB, SB)
put("l", [[(SB, A), (SB, 0)]], 2 * SB, SB)
put("n", [[(SB, X), (SB, 0)] + bridge(SB)], SB + 2 * AW + SB)
put("h", [[(SB, A), (SB, 0)] + bridge(SB)], SB + 2 * AW + SB)
MW = 125
put("m", [[(SB, X), (SB, 0)] + bridge(SB, 2 * MW) + bridge(SB + 2 * MW, 2 * MW)], SB + 4 * MW + SB)
put("r", [[(SB, X), (SB, 0), (SB, X - AH)] + arc(SB + 130, X - AH, 130, AH, 180, 45, 30)[1:]], SB + 130 + 92 + SB - 10)
put("u", [[(SB, X), (SB, AH)] + arc(SB + AW, AH, AW, AH, 180, 360, 40)[1:] + [(SB + 2 * AW, X), (SB + 2 * AW, 0)]], SB + 2 * AW + SB)
XJ = SB + 175
JH = cubic((XJ, -270), (XJ, -480), (XJ - 190, -480), (XJ - 225, -365), 20)
put("ȷ", [[(XJ, X), (XJ, -270)] + JH[1:]], XJ + SB, XJ)
put("j", [[(XJ, X), (XJ, -270)] + JH[1:], *middot(XJ, X + 170)], XJ + SB, XJ)
XT = SB + 100
put("t", [[(XT, 650), (XT, 110)] + cubic((XT, 110), (XT, 10), (XT + 70, -5), (XT + 150, 30), 14)[1:], [(XT - 100, X), (XT + 130, X)]], XT + 150 + SB, XT)
XF = SB + 100
put("f", [cubic((XF + 190, A - 60), (XF + 140, A + 10), (XF, A + 10), (XF, A - 140), 20) + [(XF, 0)], [(XF - 100, X), (XF + 130, X)]], XF + 190 + SB, XF)
put("k", [[(SB, A), (SB, 0)], [(SB + 270, X), (SB, 150)], [(SB + 85, 215), (SB + 285, 0)]], SB + 285 + SB, SB + 140)

# ---- diagonales ----
put("v", [[(SB, X), (SB + 175, 0), (SB + 350, X)]], SB + 350 + SB)
put("w", [[(SB, X), (SB + 130, 0), (SB + 260, X), (SB + 390, 0), (SB + 520, X)]], SB + 520 + SB)
put("x", [[(SB, X), (SB + 320, 0)], [(SB + 320, X), (SB, 0)]], SB + 320 + SB)
yk = 175 / 400
put("y", [[(SB, X), (SB + 175, 0)], [(SB + 350, X), (SB + 350 - (X - DSC) * yk, DSC)]], SB + 350 + SB, SB + 175)
put("z", [[(SB, X), (SB + 310, X), (SB, 0), (SB + 310, 0)]], SB + 310 + SB)

# ---- s: la S mayúscula reducida a la altura x ----
S = L.G["S"][0]
xs = [p[0] for s in S for p in s]; ys = [p[1] for s in S for p in s]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
SW = 290
put("s", [[(SB + (p[0] - x0) * SW / (x1 - x0), (p[1] - y0) * X / (y1 - y0)) for p in s] for s in S], SB + SW + SB)

# ---- acentos ----
def acc(src, dst, marks):
    s, adv, acx = G[src]
    put(dst, [list(p) for p in s] + marks(acx), adv, acx)
acc("a", "á", lambda c: [acute(c)])
acc("e", "é", lambda c: [acute(c)])
acc("ı", "í", lambda c: [acute(c)])
acc("o", "ó", lambda c: [acute(c)])
acc("u", "ú", lambda c: [acute(c)])
acc("u", "ü", lambda c: dier(c))
acc("n", "ñ", lambda c: tilde(c))
acc("a", "à", lambda c: [[(c + 30, X + 85), (c - 50, X + 195)]])
from glyphs_ext import extend_lower
extend_lower(G, X, A, put, SB)
for ch in L.G:
    if ch.isalpha() and ch.islower() and ch not in G:
        print("falta", ch)
