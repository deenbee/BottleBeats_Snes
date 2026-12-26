"""Bottle Arena: enemigos, parlantes, arma, texturas, mapa y columnas compiladas.

La vista mide 64 columnas x 64 filas (4 x 2.5 pixeles cada una). Cada altura de pared tiene su propia
rutina de 65816 que dibuja la columna entera, asi el procesador no hace cuentas por pixel.
"""
import numpy as np

import art
import gfx
from art import Canvas

FOC = 140                                                     # foco: una celda a distancia 1 mide 140 pixeles
ROWS, COLS, KMAX = 64, 64, 80
LODS = [96, 72, 54, 40, 30, 22, 16, 12]                       # alto en pixeles de cada tamano de enemigo
MAP = """
1121131111311211
1..............1
2..............2
1..............1
1...4......4...1
3..............3
1......22......1
1......22......1
1......22......1
1......22......1
3..............3
1...4......4...1
1..............1
2..............2
1..............1
1121131111311211""".split()


def enemy(c, dark, light, band):
    """Botella con cara de pocos amigos, brazos y botas. 48 x 96."""
    k = Canvas(48, 96, 4)
    y, body, neck = k.y, 15.5, 5.2
    for s in (-1, 1):
        k.paint(k.box(24 + s * 8 - 5, 84, 24 + s * 8 + 5, 95, 3), "383848", "101018", "y", 84, 95)
        for t in np.linspace(0, 1, 14):                       # brazos levantados
            k.paint(k.ell(24 + s * (14 + 6.5 * t), 52 - 15 * t + 7 * np.sin(t * 3), 2.7, 2.7), dark)
        k.paint(k.ell(24 + s * 20, 35, 3.6, 3.6), light, c, "y", 31, 39)
    r = np.where(y < 14, neck + 1, np.where(y < 29, neck, np.minimum(body, neck + (y - 29) * 1.1)))
    u = (k.x - 24) / r
    m = (np.abs(u) <= 1) & (y > 6) & (y < 88)
    k.paint(m & (u < 0), light, c, "x", 9, 24)
    k.paint(m & (u >= 0), c, dark, "x", 24, 40)
    k.paint(k.box(18.4, 2, 29.6, 11, 2), "c08848", "5c3818", "x", 18, 30)
    g = m & (y > 62) & (y < 81)
    k.paint(g, "f8ecd0", "a89878", "x", 9, 40)
    k.paint(g & (y > 68) & (y < 75), band, "501010", "x", 9, 40)
    for s in (-1, 1):                                         # ojos y cejas
        k.paint(k.ell(24 + s * 6.6, 47, 5.2, 5.6), "ffffff")
        k.paint(k.ell(24 + s * 5.4, 48, 2.4, 2.8), "e01818")
        k.paint(k.ell(24 + s * 5.4, 48, 1, 1.3), "100000")
        k.paint(k.poly([(24 + s * 1, 45), (24 + s * 13, 38), (24 + s * 13, 41.5), (24 + s * 1, 48.5)]), "181010")
    k.paint(k.box(15, 54, 33, 60.5, 2.5), "200408")
    for x in range(17, 33, 4):
        k.paint(k.poly([(x - 1.8, 54), (x + 1.8, 54), (x, 57.6)]), "ffffff")
        k.paint(k.poly([(x + .2, 60.5), (x + 3.4, 60.5), (x + 1.8, 57.4)]), "ffffff")
    k.paint(m & (u > -.82) & (u < -.64) & (y > 36) & (y < 60), "ffffff")
    k.outline("08080c", .8)
    return k


def tower():
    """Torre de parlantes, 64 x 96."""
    k = Canvas(64, 96, 4)
    k.paint(k.box(3, 2, 61, 94, 3), "4c5270", "181a2c", "x", 3, 61)
    k.paint(k.box(5, 4, 59, 5.6), "a0a8d0")
    for cy, r in ((21, 13), (62, 25)):
        k.paint(k.ell(32, cy, r + 2, r + 2), "c8d0e8", "485070", "y", cy - r, cy + r)
        k.paint(k.ell(32, cy, r, r), "0c0c14", "343a54", "y", cy - r, cy + r)
        k.paint(k.ell(32, cy, r * .62, r * .62), "20f0e0", "086878", "y", cy - r * .6, cy + r * .6)
        k.paint(k.ell(32, cy, r * .3, r * .3), "f03878", "801038", "y", cy - r * .3, cy + r * .3)
        k.paint(k.ell(32 - r * .22, cy - r * .34, r * .16, r * .1), "ffffff")
    k.paint(k.box(9, 38, 55, 40), "f8d030")
    k.outline("08080c", .8)
    return k


def gun():
    """Escopeta de dos canos de vidrio vista desde el jugador, 64 x 64."""
    k = Canvas(64, 64, 6)
    k.paint(k.poly([(17, 64), (19, 30), (45, 30), (47, 64)]), "8088a8", "2c3048", "x", 16, 48)
    k.paint(k.box(22, 40, 42, 64), "3c4260", "181a2c", "x", 22, 42)
    for i in range(4):
        k.paint(k.box(24, 43 + i * 5, 40, 45 + i * 5), "f03878" if i % 2 else "20f0e0")
    for x in (25, 39):
        k.paint(k.box(x - 5.6, 6, x + 5.6, 36, 2), "a8f0b0", "186830", "x", x - 6, x + 6)
        k.paint(k.box(x - 3.6, 9, x - 2, 33), "f4fff4")
        k.paint(k.box(x - 6.4, 3, x + 6.4, 10, 2), "f0f4ff", "707890", "x", x - 6, x + 6)
        k.paint(k.ell(x, 5.2, 4.4, 1.7), "08140c")
    k.paint(k.box(17, 29, 47, 34, 1.5), "f0c840", "805010", "x", 17, 47)
    k.outline("08080c", .6)
    return k


def boom():
    k = Canvas(32, 32, 6)
    t, d = np.arctan2(k.y - 16, k.x - 16), np.hypot(k.x - 16, k.y - 16)
    for r, h in ((15.5, "f05010"), (12, "f8a018"), (8, "ffe860"), (4, "ffffff")):
        k.paint(d < r * (.66 + .34 * np.cos(t * 9)), h)
    return k


def aim():
    k = Canvas(16, 16, 4)
    d = np.hypot(k.x - 8, k.y - 8)
    k.paint(((d > 4.4) & (d < 5.8)) | (d < 1), "f8f850")
    k.outline("101010", .4)
    return k


def sheet():
    """Devuelve (sprites, paletas, metasprites): paletas 0 arma, 1-4 enemigos, 5 parlante, 6 parlante encendido, 7 fuego."""
    s, meta = art.Sheet(), {}
    colors = [("30b848", "0c4c1c", "90ff98", "d02020"), ("b02850", "480c20", "ff80a0", "e0b840"),
              ("f8c828", "a06008", "fff8b0", "f07810"), ("50b0f8", "184c98", "c8f0ff", "3060d0")]
    ks = [enemy(*c) for c in colors]
    ims = [ks[0].shrink(max(6, h // 2), h) for h in LODS]
    pal = art.palette(ims)
    base = art.index(ims[0], pal)
    pals = [pal]
    for k in ks[1:]:
        v = k.shrink(48, 96)[0] / 8.226
        pals.append(np.array([np.round(np.median(v[base == i + 1], 0)) if (base == i + 1).any() else pal[i] for i in range(len(pal))]))

    def put(name, ims, pal, foot=True):
        meta[name] = []
        for im in ims:
            h, w = im[1].shape
            meta[name].append([(x - w // 2, y - (h if foot else h // 2) + 1, t, 0) for x, y, t in s.put(art.index(im, pal))])

    put("ENE", ims, pal)
    meta["ENEF"] = [[(-x - 16 + (0 if LODS[i] // 2 % 2 == 0 else 1), y, t, 1) for x, y, t, _ in l] for i, l in enumerate(meta["ENE"])]
    t = tower()
    tims = [t.shrink(max(8, h * 2 // 3), h) for h in LODS]
    ps = art.palette(tims)
    put("TOW", tims, ps)
    lit = np.array([[31, 31, 12] if c[1] > c[0] + 6 and c[2] > c[0] + 6 else np.minimum(31, c * 1.2 + 1) for c in ps])
    g, b, a = gun().shrink(64, 64), boom().shrink(32, 32), aim().shrink(16, 16)
    pg = art.palette([g])
    put("GUN", [g], pg)
    pb = art.palette([b, a])
    put("FIRE", [b], pb, False)
    put("AIM", [a], pb, False)
    print("sprites de la arena:", 128 - int(s.free.sum()), "de 128 celdas")
    return s.bytes(), b"".join(art.words(p) for p in (pg, *pals, ps, lit, pb)), meta


def textures():
    """4 texturas x 4 tonos x 32 columnas x 32 filas, en palabras (dos pixeles iguales). Colores 80 a 127."""
    ims = []
    k = Canvas(32, 32, 4)                                     # ladrillo
    k.paint(k.box(0, 0, 32, 32), "a04838", "783028", "y", 0, 32)
    row = (k.y // 8).astype(int)
    k.paint(((row * 5 + ((k.x + (row % 2) * 8) // 16).astype(int) * 3) % 4 == 0), "b86048")
    k.paint((k.y % 8 < 1.2) | ((k.x + (row % 2) * 8) % 16 < 1.2), "382028")
    ims.append(k)
    k = Canvas(32, 32, 4)                                     # estante con botellas
    k.paint(k.box(0, 0, 32, 32), "382028")
    for sy in (15, 31):
        for i, c in enumerate(("30a048", "c02848", "e8b028", "3088d0")):
            x = i * 8 + 4
            r = np.where(k.y < sy - 8, 1.1, 2.9)
            k.paint((np.abs(k.x - x) < r) & (k.y > sy - 13) & (k.y < sy), c)
            k.paint((np.abs(k.x - x + 1.6) < .5) & (k.y > sy - 7) & (k.y < sy - 1), "f0e8d8")
        k.paint(k.box(0, sy - 1, 32, sy + 1), "b87840")
    ims.append(k)
    k = Canvas(32, 32, 4)                                     # cartel de neon con una nota
    k.paint(k.box(0, 0, 32, 32), "281838")
    k.paint(k.box(2, 2, 30, 30, 4) & ~k.box(4, 4, 28, 28, 3), "f03898")
    k.paint(k.ell(11, 22, 3.6, 2.8) | k.ell(21, 20, 3.6, 2.8) | k.box(13, 8, 15, 22) | k.box(23, 7, 25, 20) | k.poly([(13, 8), (25, 6), (25, 10), (13, 12)]), "40f0e8")
    ims.append(k)
    k = Canvas(32, 32, 4)                                     # columna de metal
    k.paint(k.box(0, 0, 32, 32), "6870a0", "303458", "x", 0, 32)
    k.paint((k.x % 8 < 1), "202440")
    k.paint((k.y < 3) | (k.y > 29) | ((k.y > 14.5) & (k.y < 17.5)), "e8b028")
    ims.append(k)
    parts = [i.shrink(32, 32) for i in ims]
    pal = art.palette(parts, 12)
    pals, out = [], b""
    for s in (1, .74, .52, .34):
        pals += [np.round(c * s + np.array([0, 0, 1.4 * (1 - s)])) for c in pal]
    for p in parts:
        ix = art.index(p, pal) - 1
        for s in range(4):
            v = (80 + s * 12 + ix).T.astype(int)
            out += (v * 257).astype("<u2").tobytes()
    raw = b"".join((int(r) | int(g) << 5 | int(b) << 10).to_bytes(2, "little") for r, g, b in pals)
    return out, raw


def scalers(place, tp):
    """Una rutina por altura (2, 4 ... 160 filas): X = columna en el bufer, [tp] = columna de textura."""
    adr = []
    for k in range(1, KMAX + 1):
        h, c, last = 2 * k, bytearray(), -1
        for r in range(ROWS):
            a = (r * 8).to_bytes(2, "little")
            v = r - (ROWS - h) // 2
            if not 0 <= v < h:
                c += b"\x9e" + a                              # stz a,x: se ve el degradado del fondo
                continue
            t = int((v + .5) * 32 / h) * 2
            if t != last:
                c += bytes([0xA0, t, 0, 0xB7, tp])            # ldy #t; lda [tp],y
                last = t
            c += b"\x9d" + a
        adr.append(place(bytes(c) + b"\x6b"))
    return adr


def tables(meta):
    cells = lambda name, l: f"{name}: .byte {len(l)}\n" + "".join(f"  .byte {x & 255},{y & 255},{t & 255},{t >> 8 | f << 6}\n" for x, y, t, f in l)
    rows = lambda n, d, v: f"{n}:\n" + "".join(f"  {d} " + ",".join(str(int(x)) for x in v[i:i + 16]) + "\n" for i in range(0, len(v), 16))
    o = ""
    for n in ("ENE", "ENEF", "TOW", "GUN", "FIRE", "AIM"):
        for i, l in enumerate(meta[n]):
            o += cells(f"ma_{n.lower()}{i}", l)
    o += "ametas:\n" + "".join("  .word " + ",".join(f"ma_{n}{i}" for i in range(8)) + "\n" for n in ("ene", "enef", "tow"))
    o += "amap:\n" + "".join("  .byte " + ",".join("0" if c == "." else c for c in l) + "\n" for l in MAP)
    z = np.maximum(np.arange(640) * 8 + 4, 60)                # distancia 8.8 en pasos de 1/32 de celda
    o += rows("ascale", ".word", np.round(256 * FOC / 32 * 256 / z))
    o += rows("abase", ".byte", np.minimum(192, np.round(112 + FOC / 2 * 256 / z)))
    lim = [np.sqrt(a * b) for a, b in zip(LODS, LODS[1:])]
    o += rows("alod", ".byte", [sum(FOC * .7 * 256 / v < l for l in lim) for v in z])
    return o


def raydata():
    """Tablas largas: 1/|seno| y |seno| de 2560 rumbos (el coseno va 512 mas adelante), correccion por columna, alturas."""
    a = np.arange(2560) * np.pi / 1024
    s = np.abs(np.sin(a))
    dl = np.minimum(0x7FFF, np.round(256 / np.maximum(s, 1e-6)))
    x = (np.arange(COLS) - 31.5) * 4
    off = np.round(np.arctan(x / FOC) * 1024 / np.pi)
    w = lambda v: np.asarray(v, int).astype("<i2").tobytes()
    p = np.maximum(np.arange(1024) * 16 + 8, 1)
    return dict(RDEL=w(dl), RSIN=np.round(255 * s).astype(np.uint8).tobytes(), ROFF=w(off),
                RCOS=w(np.round(255 * np.cos(off * np.pi / 1024))), RHGT=w(np.clip(np.round(FOC / 2.5 * 256 / p / 2), 1, KMAX) * 3 - 3))


def gradient(top=32, rows=160, step=5):
    """HDMA del color de fondo: techo violeta y piso ambar, mas oscuros a lo lejos."""
    o = bytes([top, 0, 0, 0, 0])
    for i in range(0, rows, step):
        d = abs(i + step / 2 - rows / 2) / 80
        c = np.array([9, 3, 16]) * d ** 1.2 if i < rows // 2 else np.array([17, 9, 5]) * d ** 1.1
        v = int(c[0]) | int(c[1]) << 5 | int(c[2]) << 10
        o += bytes([step, 0, 0, v & 255, v >> 8])
    return o + bytes([1, 0, 0, 0, 0, 0])


def fxdata():
    """Super FX: texturas de 4 bits (4 tipos x 4 tonos x 32 x 32), su paleta y las tablas que van a la RAM del cartucho."""
    raw, pal = textures()
    v = np.frombuffer(pal, "<u2").astype(int)
    rgb = np.stack([v & 31, v >> 5 & 31, v >> 10 & 31], -1).astype(float)
    im = rgb[(np.frombuffer(raw, "<u2") & 255).astype(int) - 80].reshape(16, 32, 32, 3)          # [tono][columna][fila]
    p = art.palette([(im.reshape(-1, 32, 3) * 8.226, np.ones((512, 32), bool))])
    b = np.tile(art.BAYER, (8, 8))[None, :, :, None] * 1.1
    tex = (((im + b)[..., None, :] - p) ** 2).sum(-1).argmin(-1) + 1
    a = np.arange(2560) * np.pi / 1024
    s = np.abs(np.sin(a))
    w = lambda x: np.asarray(x, int).astype("<u2").tobytes()
    off = np.round(np.arctan((np.arange(112) - 55.5) * 2 / FOC) * 1024 / np.pi)
    d = np.maximum(np.arange(640) * 8 + 4, 60)
    h = FOC * 256 / d
    n = np.maximum(2, np.minimum(128, 2 * np.round(h / 2)))
    dv = np.floor(32 * 256 / h)
    ht = np.stack([64 - n // 2, n, np.clip(16 * 256 - n / 2 * dv, 0, None), dv], -1)
    tab = w(np.minimum(0x7FFF, np.round(256 / np.maximum(s, 1e-6)))) + w(np.round(32767 * s)) + w(ht.reshape(-1))
    tab += w(off) + w(np.round(32767 * np.cos(off * np.pi / 1024))) + bytes(224)
    tab += bytes(0 if c == "." else int(c) for l in MAP for c in l)
    return tex.astype(np.uint8).tobytes(), art.words(p), tab


if __name__ == "__main__":
    import sys
    from PIL import Image
    im = Image.new("RGB", (900, 420), (90, 90, 110))
    x = 0
    for k in [enemy("30b848", "0c4c1c", "90ff98", "d02020"), enemy("f8c828", "a06008", "fff8b0", "f07810"), tower(), gun(), boom()]:
        r, m = k.shrink(k.w, k.h)
        v = np.where(m[..., None], r, 100).astype(np.uint8)
        im.paste(Image.fromarray(v).resize((k.w * 3, k.h * 3), 0), (x, 0))
        x += k.w * 3 + 6
    t, p = textures()
    p = np.array([[(v & 31) * 8, (v >> 5 & 31) * 8, (v >> 10 & 31) * 8] for v in np.frombuffer(p, "<u2")], np.uint8)
    t = np.frombuffer(t, "<u2").reshape(4, 4, 32, 32) & 255
    for i in range(4):
        im.paste(Image.fromarray(p[t[i, 0].T - 80]).resize((120, 120), 0), (i * 124, 296))
        im.paste(Image.fromarray(p[t[i, 2].T - 80]).resize((100, 100), 0), (500 + i * 100, 316))
    im.save(sys.argv[1])
    sheet()
