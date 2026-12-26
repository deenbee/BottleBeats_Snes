"""Potes, faders y dibujos de onda de los editores: formas de 3 x 4 tiles, en 16 posiciones.

Colores: 10-15 metal (los comparten todas las paletas de texto), 3-9 los del grupo.
"""
import numpy as np

WAVES = ["OFF", "SINE", "TRI", "SQUARE", "SAW", "PULSE", "RESO", "METAL", "WHITE", "METALN", "CHIP", "TONE"]


def knob(v):
    p = np.zeros((32, 24), int)
    y, x = np.mgrid[0:24, 0:24]
    dx, dy = x - 11.5, y - 11.5
    r = np.hypot(dx, dy)
    a = (np.degrees(np.arctan2(dx, -dy)) + 360) % 360         # 0 arriba, en sentido horario
    pos = np.where(a >= 225, a - 225, a + 135)                # 0 a 270 desde abajo a la izquierda
    k = np.zeros((24, 24), int)
    ring = (r > 9.6) & (r < 11.7) & (pos <= 272)
    k[ring] = 11
    k[ring & (v > 0) & (pos <= v * 18 + 2)] = 4
    k[r < 9.1] = 10
    k[r < 8.2] = 13
    k[(r < 8.2) & (dx + dy < -4)] = 14
    k[(r < 8.2) & (r > 6.8) & (dx + dy < -5)] = 15
    k[(r < 8.2) & (dx + dy > 5)] = 12
    k[(r < 5.6)] = 14
    k[(r < 5.6) & (dx + dy > 1)] = 13
    t = np.radians(v * 18 - 135)
    along, side = dx * np.sin(t) - dy * np.cos(t), dx * np.cos(t) + dy * np.sin(t)
    k[(along > 1.5) & (along < 8.3) & (abs(side) < 1.1)] = 7
    p[8:] = k
    return p


def fader(v):
    p = np.zeros((32, 24), int)
    for i in range(6):                                        # marcas
        p[4 + i * 5, 3:21] = 11
    p[2:31, 9:15] = 0
    p[2:31, 10:14] = 10
    p[2:31, 13] = 14
    c = 26 - round(v * 22 / 15)
    p[c + 1:30, 11:13] = 4                                    # recorrido encendido
    p[c - 3:c + 5, 5:19] = 10
    p[c - 2:c + 4, 5:18] = 13
    p[c - 2, 5:18] = 15
    p[c - 1, 5:18] = 14
    p[c + 3, 5:18] = 12
    p[c, 6:17] = 7
    p[c + 1, 6:17] = 9
    return p


def wave(name):
    p = np.zeros((32, 24), int)
    s = np.full((24, 24), 10)
    s[0] = s[:, 0] = 11
    s[23] = s[:, 23] = 14
    s[12, 2:22:2] = 12
    t = np.arange(20) / 20
    rng = np.random.default_rng(5)
    y = {"OFF": t * 0, "SINE": np.sin(2 * np.pi * t), "TRI": 1 - 4 * abs((t + .25) % 1 - .5), "SQUARE": np.where(t < .5, 1, -1), "SAW": 1 - 2 * ((t * 2) % 1),
         "PULSE": np.where((t * 2) % 1 < .25, 1, -1), "RESO": np.sin(2 * np.pi * t * 4) * np.exp(-t * 2.5), "METAL": np.sign(np.sin(19 * t + 1)) * .5 + np.sign(np.sin(31 * t)) * .5,
         "WHITE": rng.uniform(-1, 1, 20), "METALN": np.sign(np.sin(40 * t)) * np.exp(-t * 1.5), "CHIP": np.where(rng.random(20) < .5, 1, -1), "TONE": np.where((t * 3) % 1 < .5, .8, -.8)}[name]
    q = np.round(12 - y * 8).astype(int)
    for i in range(20):
        a, b = q[i], q[i - 1] if i else q[i]
        s[min(a, b):max(a, b) + 1, i + 2] = 5
        s[a, i + 2] = 7
    p[8:] = s
    return p


def build():
    """Tiles, tabla de formas (12 palabras cada una; 0-15 potes, 16-31 faders, 32 en adelante ondas)."""
    shapes = [knob(v) for v in range(16)] + [fader(v) for v in range(16)] + [wave(w) for w in WAVES]
    tiles, index, tab = bytearray(), {}, []
    for s in shapes:
        for ty in range(4):
            for tx in range(3):
                t = s[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
                b = bytes(int(sum((int(v) >> p & 1) << (7 - i) for i, v in enumerate(t[r]))) for q in (0, 2) for r in range(8) for p in (q, q + 1))
                if b not in index:
                    index[b] = len(tiles) // 32
                    tiles += b
                tab.append(576 + index[b] if any(b) else 0)
    assert len(tiles) // 32 <= 448, len(tiles) // 32
    return bytes(tiles), np.array(tab, "<u2").tobytes()
