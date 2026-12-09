# Sentido y orden correctos de los trazos (para las variantes de inicio, flechas y media letra)
import numpy as np
REV_I = {"B": [0], "D": [0], "P": [0], "R": [0], "H": [0, 1], "I": [0], "K": [0]}
TOP = {"O": [0], "Q": [0]}           # óvalos cerrados: empezar arriba
NOSTART = {"s": {1}}                 # trazos que continúan otro: sin punto de inicio
import unicodedata
def fix(ch, strokes):
    st = [list(s) for s in strokes]
    nfd = unicodedata.normalize("NFD", ch)
    if len(nfd) > 1 and "\u0301" in nfd:     # tilde: de arriba a la derecha hacia abajo
        a = st[-1]
        if len(a) <= 3 and a[0][1] < a[-1][1]: st[-1] = a[::-1]
    ch = nfd[0]
    for i in REV_I.get(ch, ()): st[i] = st[i][::-1]
    for i in TOP.get(ch, ()):
        a = st[i]; closed = abs(a[0][0] - a[-1][0]) < 1 and abs(a[0][1] - a[-1][1]) < 1
        if closed: a = a[:-1]
        k = max(range(len(a)), key=lambda j: a[j][1])
        a = a[k:] + a[:k]
        st[i] = a + [a[0]]
    if ch == "4":
        st = [[(460, 849), (60, 242), (593, 242)], [(460, 849), (460, 0)]]
    return st
