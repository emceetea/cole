# Convierte contornos poligonales (muchos segmentos) en curvas Bézier cúbicas (algoritmo de Schneider)
# y los dibuja como curvas cuadráticas TrueType mediante cu2qu.
import math
import numpy as np
from fontTools.pens.cu2quPen import Cu2QuPen

TOL = 0.5          # error máximo permitido (unidades)
CORNER = 42        # ángulo (grados) a partir del cual hay esquina

def _bez(ctrl, t):
    t = t[:, None]; mt = 1 - t
    return mt**3 * ctrl[0] + 3 * mt**2 * t * ctrl[1] + 3 * mt * t**2 * ctrl[2] + t**3 * ctrl[3]

def _bez_d1(c, t):
    t = t[:, None]; mt = 1 - t
    return 3 * mt**2 * (c[1] - c[0]) + 6 * mt * t * (c[2] - c[1]) + 3 * t**2 * (c[3] - c[2])

def _bez_d2(c, t):
    t = t[:, None]
    return 6 * (1 - t) * (c[2] - 2 * c[1] + c[0]) + 6 * t * (c[3] - 2 * c[2] + c[1])

def _param(pts):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    return d / d[-1] if d[-1] > 0 else d

def _fit_one(pts, u, t1, t2):
    p0, p3 = pts[0], pts[-1]
    A1 = t1[None, :] * (3 * (1 - u)**2 * u)[:, None]
    A2 = t2[None, :] * (3 * (1 - u) * u**2)[:, None]
    C = np.array([[np.sum(A1 * A1), np.sum(A1 * A2)], [np.sum(A1 * A2), np.sum(A2 * A2)]])
    tmp = pts - _bez(np.array([p0, p0, p3, p3]), u)
    Xv = np.array([np.sum(A1 * tmp), np.sum(A2 * tmp)])
    det = C[0, 0] * C[1, 1] - C[0, 1] ** 2
    seg = np.hypot(*(p3 - p0))
    if abs(det) > 1e-12:
        a1 = (Xv[0] * C[1, 1] - C[0, 1] * Xv[1]) / det
        a2 = (C[0, 0] * Xv[1] - C[0, 1] * Xv[0]) / det
    else:
        a1 = a2 = seg / 3
    if a1 < seg * 1e-3 or a2 < seg * 1e-3:
        a1 = a2 = seg / 3
    return np.array([p0, p0 + t1 * a1, p3 + t2 * a2, p3])

def _reparam(c, pts, u):
    d = _bez(c, u) - pts; d1 = _bez_d1(c, u); d2 = _bez_d2(c, u)
    num = np.sum(d * d1, 1); den = np.sum(d1 * d1 + d * d2, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        nu = u - np.where(np.abs(den) > 1e-12, num / den, 0)
    return np.clip(nu, 0, 1)

def _unit(v):
    n = np.hypot(*v); return v / n if n > 1e-9 else v

def _sane(c, pts):
    """La curva no debe salirse del entorno de los puntos que aproxima (evita picos disparatados)."""
    lo = pts.min(0); hi = pts.max(0); m = max(8.0, 0.35 * float(np.hypot(*(hi - lo))))
    return bool(np.all(c >= lo - m) and np.all(c <= hi + m))

def _lines(pts):
    return [np.array([a, a + (b - a) / 3, a + (b - a) * 2 / 3, b]) for a, b in zip(pts[:-1], pts[1:])]

def fit(pts, t1, t2, tol=TOL, depth=0):
    r = _fit(pts, t1, t2, tol, depth)
    out = []
    for c in r:
        out.append(c)
    return out

def _fit(pts, t1, t2, tol=TOL, depth=0):
    if len(pts) == 2:
        seg = np.hypot(*(pts[1] - pts[0])) / 3
        return [np.array([pts[0], pts[0] + t1 * seg, pts[1] + t2 * seg, pts[1]])]
    u = _param(pts)
    c = _fit_one(pts, u, t1, t2)
    for _ in range(6):
        err = np.hypot(*(_bez(c, u) - pts).T)
        if err.max() <= tol and _sane(c, pts): return [c]
        u = _reparam(c, pts, u)
        c = _fit_one(pts, u, t1, t2)
    err = np.hypot(*(_bez(c, u) - pts).T)
    if (err.max() <= tol or depth > 12) and _sane(c, pts): return [c]
    if depth > 12 or len(pts) < 4: return _lines(pts)
    k = int(np.clip(err.argmax(), 1, len(pts) - 2)) if err.max() > tol else len(pts) // 2
    tc = _unit(pts[k - 1] - pts[k + 1])
    return _fit(pts[:k + 1], t1, tc, tol, depth + 1) + _fit(pts[k:], -tc, t2, tol, depth + 1)

def corners(poly):
    n = len(poly); out = []
    for i in range(n):
        a = poly[i] - poly[i - 1]; b = poly[(i + 1) % n] - poly[i]
        if np.hypot(*a) < 1e-9 or np.hypot(*b) < 1e-9: continue
        ang = math.degrees(math.acos(np.clip(np.dot(a, b) / np.hypot(*a) / np.hypot(*b), -1, 1)))
        if ang > CORNER: out.append(i)
    return out

def smooth(poly, it=2):
    p = poly.copy()
    for _ in range(it):
        p = 0.25 * np.roll(p, 1, 0) + 0.5 * p + 0.25 * np.roll(p, -1, 0)
    return p

def resample(seg, step=4.0):
    out = [seg[0]]
    for a, b in zip(seg[:-1], seg[1:]):
        L = np.hypot(*(b - a)); n = max(1, int(L // step))
        for i in range(1, n + 1): out.append(a + (b - a) * i / n)
    return np.array(out)

def draw(pen, poly, tol=TOL, max_err=0.6):
    """poly: array Nx2 de un contorno cerrado (sin repetir el primer punto)."""
    poly = np.asarray(poly, float)
    keep = np.hypot(*(poly - np.roll(poly, 1, 0)).T) > 1e-6
    poly = poly[keep]
    def R(p): return (round(float(p[0])), round(float(p[1])))
    if len(poly) < 4:
        pen.moveTo(R(poly[0]))
        for q in poly[1:]: pen.lineTo(R(q))
        pen.closePath(); return
    cs = corners(poly)
    if not cs: cs = [int(np.argmax(poly[:, 1]))]
    n = len(poly)
    qpen = Cu2QuPen(pen, max_err, reverse_direction=False)
    qpen.moveTo(R(poly[cs[0]]))
    cl = cs + [cs[0] + n]
    ext = np.vstack([poly, poly, poly[:1]])
    for a, b in zip(cl[:-1], cl[1:]):
        seg = ext[a:b + 1]
        if len(seg) == 2:
            qpen.lineTo(R(seg[1])); continue
        d = seg[-1] - seg[0]; L = np.hypot(*d)
        if L > 1e-6:
            v = seg - seg[0]; dist = np.abs(d[0] * v[:, 1] - d[1] * v[:, 0]) / L
            if dist.max() < 0.5:
                qpen.lineTo(R(seg[-1])); continue
        k = min(4, len(seg) - 1)
        t1 = _unit(seg[k] - seg[0]); t2 = _unit(seg[-1 - k] - seg[-1])
        dense = resample(seg)
        for c in fit(dense, t1, t2, tol):
            qpen.curveTo(R(c[1]), R(c[2]), R(c[3]))
    qpen.closePath()
