"""Datos de la pantalla de inicio: imagen de assets/splash.npz, pads que caen y pila que crece con la carga."""
import os

import numpy as np

import gfx

PADS = [(232, 40, 40), (240, 150, 30), (250, 220, 60), (60, 220, 90), (70, 170, 255), (200, 90, 240)]
STREAM, POINTS = 34, 136


def tile(t):
    return bytes(int(sum((int(v) >> p & 1) << (7 - i) for i, v in enumerate(t[r]))) for q in (0, 2) for r in range(8) for p in (q, q + 1))


def build():
    z = np.load(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "splash.npz"))
    tiles, index, cells = bytearray(), {}, []
    for px, pal in zip(z["pix"], z["who"]):
        b = tile(px.reshape(8, 8))
        if b not in index:
            index[b] = len(tiles) // 32
            tiles += b
        cells.append(index[b] | int(pal) << 10)
    word = lambda c: int(c[0]) | int(c[1]) << 5 | int(c[2]) << 10
    cg = []
    for p in z["pal"]:
        cg += [0] + [word(c) for c in p]
    for c in PADS + [(0, 0, 0)] * 2:                          # luz, color, sombra y borde
        cg += [0] + [word([min(255, v + d) >> 3 for v in c]) for d in (90, 0)] + [word([v // 2 >> 3 for v in c]), word([v // 5 >> 3 for v in c])] + [0] * 11
    sheet = np.zeros((16, 128), int)
    for f, n in enumerate((6, 8, 10, 12, 14, 11)):            # cinco tamanos al caer y el pad de la pila
        o = f * 16 + (0 if f == 5 else 8 - n // 2)
        y = 0 if f == 5 else 8 - n // 2
        s = np.full((n, n), 2)
        s[-1], s[:, -1] = 3, 3
        s[0], s[:, 0] = 1, 1
        sheet[y:y + n, o:o + n] = s
    ob = b"".join(tile(sheet[y:y + 8, x:x + 8]) for y in (0, 8) for x in range(0, 128, 8))
    t = np.arange(POINTS) / (POINTS - 1)
    x, y = np.round(166 + 26 * t ** .6 - 8).astype(int), np.round(98 + 88 * t ** 1.5 - 8).astype(int)
    size = np.minimum(4, (t * 5).astype(int))
    path = "".join(f"  .byte {a},{b - 1},{c * 2},0\n" for a, b, c in zip(x, y, size))
    sway = np.random.default_rng(3).integers(-4, 5, STREAM)
    pads = "".join(f"  .byte {int(s) & 255},{0x30 | i % 6 << 1}\n" for i, s in enumerate(sway))
    pile = [(c, 0) for c in range(132, 244, 12)] + [(c, 1) for c in range(156, 230, 12)] + [(c, 2) for c in range(180, 206, 12)]
    pile.sort(key=lambda p: (p[1], abs(p[0] - 186)))
    rows = "".join(f"  .byte {c},{212 - r * 12 - 1},10,{0x30 | (c // 12 + r) % 6 << 1}\n" for c, r in pile)
    text = f"SP_N = {STREAM}\nSP_PTS = {POINTS}\nSP_PILE = {len(pile)}\nsp_path:\n{path}sp_pads:\n{pads}sp_pile:\n{rows}"
    return dict(SPL_T=bytes(tiles), SPL_M=np.array(cells + cells[-128:], "<u2").tobytes(), SPL_O=ob, SPL_P=np.array(cg, "<u2").tobytes()), text
