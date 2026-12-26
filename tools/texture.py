"""Textura del groovebox: panel de metal cepillado, en BG2.

Usa los colores 10-15 de las paletas 0 (metal) y 1 (ranuras y tornillo), que el texto deja libres.
"""
import numpy as np

RAMPS = ["101014 181820 20202a 282834 323240 3e3e4e", "080808 181820 20202a 282834 323240 4a4a5a"]
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def panel():
    h, w = 224, 256
    y, x = np.mgrid[0:h, 0:w].astype(float)
    n = np.random.default_rng(4).random((h, w))
    v = sum(np.roll(n, i, 1) for i in range(-12, 13))         # rayas del cepillado
    v = (v - v.min()) / (v.max() - v.min()) * .55 + .3 * np.exp(-((x - y * .35 - 70) / 60) ** 2) + .05
    k = np.clip(np.floor(np.clip(v, 0, 1) * 5 + (np.tile(BAYER, (56, 64)) - .5) * .9 + .5), 0, 5).astype(int)
    for r in (23, 205):                                       # ranuras del panel, en renglones de tiles propios
        k[r], k[r + 1] = 0, 5
    d = np.hypot(x - 246, y - 215)
    k[d < 5] = 0
    k[d < 4] = 5
    k[(d < 4) & (abs(x - 246 - y + 215) < 1.1)] = 1
    return k


def build():
    """Devuelve tiles y mapa."""
    k = panel() + 10
    tiles, index, rows = bytearray(), {}, []
    for ty in range(28):
        for tx in range(32):
            t = k[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            b = bytes(int(sum((int(v) >> p & 1) << (7 - i) for i, v in enumerate(t[r]))) for q in (0, 2) for r in range(8) for p in (q, q + 1))
            if b not in index:
                index[b] = len(tiles) // 32
                tiles += b
            pal = ty in (2, 3, 25) or ty > 25 and tx >= 30
            rows.append(index[b] | pal << 10)
    assert len(tiles) <= 0x7000
    return bytes(tiles), np.array(rows + rows[-128:], "<u2").tobytes()
