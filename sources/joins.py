# Uniones suaves: tramo recto en el ángulo común a ambos lados del punto de unión,
# fundido con el resto de la letra mediante una curva con tangentes continuas.
import math, numpy as np

def _cum(a):
    return np.r_[0, np.cumsum(np.hypot(*np.diff(a, axis=0).T))]

def _at(a, cum, s):
    i = int(np.clip(np.searchsorted(cum, s), 1, len(a) - 1))
    t = (s - cum[i - 1]) / max(cum[i] - cum[i - 1], 1e-9)
    p = a[i - 1] + (a[i] - a[i - 1]) * t
    d = a[i] - a[i - 1]; d = d / (np.hypot(*d) or 1)
    return p, d, i

def _cubic(p0, p1, p2, p3, n=16):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

def fix_entry(st, J, DJ, L=10, B=38):
    a = np.array(st, float); cum = _cum(a)
    B = min(B, cum[-1] * 0.45)
    if B <= L + 10: return st
    p0 = np.array([0.0, J]); p1 = p0 + DJ * L
    q, tq, i = _at(a, cum, B)
    k = np.hypot(*(q - p1)) / 3
    c = _cubic(p1, p1 + DJ * k, q - tq * k, q)
    return [tuple(p0)] + [tuple(x) for x in c] + [tuple(x) for x in a[i:]]

def fix_exit(st, adv, J, DJ, L=10, B=38):
    a = np.array(st, float); cum = _cum(a)
    B = min(B, cum[-1] * 0.45)
    if B <= L + 10: return st
    pe = np.array([adv, J]); p1 = pe - DJ * L
    q, tq, i = _at(a, cum, cum[-1] - B)
    k = np.hypot(*(p1 - q)) / 3
    c = _cubic(q, q + tq * k, p1 - DJ * k, p1)
    return [tuple(x) for x in a[:i]] + [tuple(x) for x in c] + [tuple(pe)]

def entry_blend(ch, st):
    """Distancia de fusión de la entrada; la e entra subiendo hasta el lado derecho del ojo."""
    if ch != "e": return 38
    a = np.array(st, float); cum = _cum(a)
    n = len(a) // 2
    i = int(np.argmax(a[:n, 0]))
    return cum[i] + 25

def smooth_joins(G, J, DJ, lowercase_only=True):
    DJ = np.array(DJ, float); DJ = DJ / np.hypot(*DJ)
    for ch, (strokes, adv, acx) in list(G.items()):
        if not (len(ch) == 1 and ch.isalpha() and ch.islower()): continue
        new = []
        for s in strokes:
            s = list(s)
            if ch not in "eéèêë" and len(s) > 2 and abs(s[0][0]) < 3 and abs(s[0][1] - J) < 3:
                s = fix_entry(s, J, DJ)
            import unicodedata
            base = unicodedata.normalize("NFD", ch)[0]
            if base not in "bovwø" and len(s) > 2 and abs(s[-1][0] - adv) < 3 and abs(s[-1][1] - J) < 3:
                s = fix_exit(s, adv, J, DJ)
            new.append(s)
        G[ch] = (new, adv, acx)
