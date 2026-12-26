"""Arte de los juegos: sprites de Bottle Shooter y Bottle Racer, fondos y circuitos en Modo 7.

Todo se dibuja con formulas a gran tamano y se reduce, asi cada escala sale suavizada.
"""
import numpy as np

import gfx

SS = 8                                                        # muestras por pixel al dibujar


def col(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


class Canvas:
    """Lienzo de w x h unidades; las figuras se dan en esas unidades."""

    def __init__(self, w, h, s=SS):
        self.w, self.h, self.s = w, h, s
        self.rgb = np.zeros((h * s, w * s, 3))
        self.a = np.zeros((h * s, w * s))
        self.y, self.x = (np.mgrid[0:h * s, 0:w * s] + 0.5) / s

    def paint(self, m, c, c2=None, axis="y", lo=0, hi=1):
        """Pinta la mascara m con el color c, o un degradado de c a c2 entre lo y hi."""
        c = col(c)
        if c2 is None:
            self.rgb[m] = c
        else:
            v = self.y if axis == "y" else self.x
            t = np.clip((v[m] - lo) / (hi - lo), 0, 1)[:, None]
            self.rgb[m] = c + (col(c2) - c) * t
        self.a[m] = 1

    def ell(self, cx, cy, rx, ry):
        return ((self.x - cx) / rx) ** 2 + ((self.y - cy) / ry) ** 2 <= 1

    def box(self, x0, y0, x1, y1, r=0):
        dx = np.maximum(np.maximum(x0 + r - self.x, self.x - x1 + r), 0)
        dy = np.maximum(np.maximum(y0 + r - self.y, self.y - y1 + r), 0)
        inside = (self.x >= x0) & (self.x <= x1) & (self.y >= y0) & (self.y <= y1)
        return inside & (dx * dx + dy * dy <= r * r if r else True)

    def poly(self, pts):
        m = np.zeros(self.x.shape, bool)
        for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
            if ya != yb:
                c = (self.y >= min(ya, yb)) & (self.y < max(ya, yb))
                m ^= c & (self.x < xa + (self.y - ya) * (xb - xa) / (yb - ya))
        return m

    def outline(self, c, t):
        """Contorno oscuro de grosor t alrededor de lo dibujado."""
        n = max(1, int(t * self.s))
        g = np.pad(self.a > 0, n)                             # con margen: np.roll da la vuelta
        e = g.copy()
        for dy in range(-n, n + 1):
            for dx in range(-n, n + 1):
                if dx * dx + dy * dy <= n * n:
                    e |= np.roll(np.roll(g, dy, 0), dx, 1)
        self.paint((e & ~g)[n:-n, n:-n], c)

    def shrink(self, w, h):
        """Reduce a w x h pixeles: (rgb, opaco)."""
        H, W = self.a.shape
        ey, ex = np.linspace(0, H, h + 1), np.linspace(0, W, w + 1)

        def area(v):
            c = np.pad(np.cumsum(np.cumsum(v, 0), 1), ((1, 0), (1, 0)))
            iy, ix = np.round(ey).astype(int), np.round(ex).astype(int)
            s = c[np.ix_(iy, ix)]
            n = np.outer(np.diff(iy), np.diff(ix))
            return (s[1:, 1:] - s[:-1, 1:] - s[1:, :-1] + s[:-1, :-1]) / np.maximum(n, 1)

        a = area(self.a)
        rgb = np.stack([area(self.rgb[..., k] * self.a) for k in range(3)], -1) / np.maximum(a, 1e-6)[..., None]
        return rgb, a > 0.45


def palette(parts, n=15):
    """Paleta de n colores para una lista de (rgb, opaco), por agrupamiento."""
    px = np.concatenate([r[m] for r, m in parts])
    px = np.round(px / 8.226).clip(0, 31)
    u, k = np.unique(px, axis=0, return_counts=True)
    c = [u[k.argmax()]]
    w = np.sqrt(k)
    while len(c) < min(n, len(u)):                            # arranca con los mas distintos
        d = np.min([((u - q) ** 2).sum(1) for q in c], 0)
        c.append(u[(d * w).argmax()])
    c = np.array(c)
    for _ in range(12):
        g = ((u[:, None] - c[None]) ** 2).sum(-1).argmin(1)
        c = np.array([np.average(u[g == i], axis=0, weights=k[g == i]) if (g == i).any() else c[i] for i in range(len(c))])
    return np.round(c)


def index(part, pal):
    r, m = part
    d = ((r[..., None, :] / 8.226 - pal) ** 2).sum(-1)
    return np.where(m, d.argmin(-1) + 1, 0)


def words(pal, first=0):
    v = [first] + [int(r) | int(g) << 5 | int(b) << 10 for r, g, b in pal]
    return b"".join(x.to_bytes(2, "little") for x in (v + [0] * 16)[:16])


# ------------------------------------------------------------------ botellas
def bottle(c, dark, light, label="f4ecd8", band="c82020", body=5.6, neck=2.0, shoulder=11, cork="b07838", lab=(17, 25)):
    """Botella de 16 x 32 con brillo."""
    k = Canvas(16, 32)
    y = k.y
    r = np.where(y < 5, neck + .35, np.where(y < shoulder, neck, np.minimum(body, neck + (y - shoulder) * 1.15)))
    r = np.where(y > 30, body - (y - 30) ** 2 * 0.8, r)
    u = (k.x - 8) / np.maximum(r, .1)
    m = (np.abs(u) <= 1) & (y > 2) & (y < 31.3)
    k.paint(m & (u < 0), light, c, "x", 8 - body, 8)
    k.paint(m & (u >= 0), c, dark, "x", 8, 8 + body)
    if lab:
        g = m & (y > lab[0]) & (y < lab[1])
        k.paint(g, label, "a89c80", "x", 6, 8 + body)
        k.paint(g & (y > lab[0] + 2.4) & (y < lab[0] + 5.4), band, "701010", "x", 6, 8 + body)
    k.paint(m & (u > -.72) & (u < -.5) & (y > shoulder + 2) & (y < 29), "ffffff")
    k.paint(k.box(8 - neck - .3, .8, 8 + neck + .3, 4.6, .8), cork, dark, "x", 6, 11)
    k.outline("101018", .55)
    return k


def bottles():
    """Los 7 tipos de Bottle Shooter: clasica, vino, pocion, hielo, jarra, oro y bomba."""
    out = [bottle("28a838", "0c4c18", "78e878"), bottle("8c1838", "380818", "d85078", band="d8b040", shoulder=9, body=5)]
    k = Canvas(16, 32)                                        # pocion: frasco redondo
    k.paint(k.box(6, 4, 10, 16), "e0b8f0", "9058b0", "x", 6, 10)
    k.paint(k.ell(8, 21.5, 7, 7.8), "d8a8e8", "a060c0", "x", 1, 15)
    k.paint(k.ell(8, 21.8, 6, 6.8) & (k.y > 18), "f850c0", "8010a0", "y", 18, 29)
    k.paint(k.ell(5.4, 19, 1.2, 2.2) | k.ell(9.5, 23, .9, .9) | k.ell(7, 25.5, .7, .7), "ffe0ff")
    k.paint(k.box(5.2, 1.4, 10.8, 5, 1), "b07838", "60401c", "x", 5, 11)
    k.outline("180820", .55)
    out.append(k)
    k = bottle("58b8f0", "1850a0", "d0f4ff", lab=None)         # hielo
    for cx, cy, r in ((8, 20, 4),):
        for a in range(3):
            t = a * np.pi / 3
            d = np.abs((k.x - cx) * np.sin(t) - (k.y - cy) * np.cos(t))
            k.paint((d < .45) & k.ell(cx, cy, r, r), "ffffff")
    out.append(k)
    k = Canvas(16, 32)                                        # jarra con asa
    k.paint(k.ell(13, 13, 2.8, 4.4) & ~k.ell(13, 13, 1.4, 2.8), "704018")
    k.paint(k.box(5, 4, 11, 12), "d89048", "804818", "x", 5, 11)
    k.paint(k.box(1.4, 11, 14.6, 31, 4.5), "f0b060", "783c10", "x", 1, 15)
    k.paint(k.box(3, 17, 13, 25, 1), "f8e8c0", "b89868", "x", 3, 13)
    for x in (5.6, 8, 10.4):
        k.paint(k.box(x - .7, 18.6, x + .7, 23.4), "783c10")
    k.paint(k.box(4.4, 1.6, 11.6, 5.4, 1), "604020", "301808", "x", 4, 12)
    k.outline("201008", .55)
    out.append(k)
    k = bottle("f8c020", "a05808", "fff8b0", label="fffce0", band="f89000", cork="fff0a0")
    out.append(k)
    k = Canvas(16, 32)                                        # bomba
    k.paint(k.ell(8, 21, 7.2, 7.6), "50506c", "0c0c18", "y", 13, 28)
    k.paint(k.ell(5, 17, 2, 1.6), "b8b8d8")
    k.paint(k.box(6, 10.6, 10, 14.5, .6), "707088", "303040", "x", 6, 10)
    k.paint((np.abs(k.x - 8 - np.sin(k.y * .7) * 1.2) < .7) & (k.y > 5) & (k.y < 11), "c8a060")
    k.paint(k.ell(8.4, 4.2, 2.6, 2.8), "ff8010")
    k.paint(k.ell(8.4, 4.4, 1.4, 1.6), "fff080")
    k.paint(k.ell(5.6, 21, 1.5, 1.8) | k.ell(10.4, 21, 1.5, 1.8) | k.box(5.4, 24.4, 10.6, 25.6), "f4f4f4")
    k.paint(k.ell(5.8, 21.2, .7, .9) | k.ell(10.2, 21.2, .7, .9), "e01010")
    k.outline("000008", .5)
    out.append(k)
    return out


def cannon():
    """Un parlante con canon de vidrio, 32 x 32."""
    k = Canvas(32, 32)
    k.paint(k.box(12.4, 1, 19.6, 14, 1), "a0e8a8", "187030", "x", 12, 20)
    k.paint(k.box(13.4, 2, 14.6, 13), "f0fff0")
    k.paint(k.box(11.4, .8, 20.6, 3.4, 1), "f0f0f8", "8088a0", "x", 11, 21)
    k.paint(k.box(3, 12, 29, 29, 2.5), "50566c", "1c2030", "y", 12, 29)
    k.paint(k.box(4, 12.8, 28, 14), "8c94b0")
    for x in (9.6, 22.4):
        k.paint(k.ell(x, 21.3, 5.3, 5.3), "a8b0c8", "505870", "y", 16, 27)
        k.paint(k.ell(x, 21.3, 4.3, 4.3), "181820", "343848", "y", 17, 26)
        k.paint(k.ell(x, 21.3, 1.9, 1.9), "f03838", "881010", "y", 19, 23)
    k.paint(k.ell(7.4, 29, 2.6, 2.6) | k.ell(24.6, 29, 2.6, 2.6), "14141c")
    k.paint(k.ell(7.4, 29, 1.1, 1.1) | k.ell(24.6, 29, 1.1, 1.1), "a0a8b8")
    k.outline("08080c", .5)
    return k


def bits():
    """Corcho, astilla de vidrio y destello, de 16 x 16."""
    a, b, c = Canvas(16, 16), Canvas(16, 16), Canvas(16, 16)
    a.paint(a.box(5.6, 3, 10.4, 12, 1.4), "f0c080", "805020", "x", 5, 11)
    a.paint(a.box(6.4, 4, 7.3, 11), "fff0c8")
    a.outline("201008", .5)
    b.paint(b.poly([(4, 5), (11, 3), (9, 9), (6, 12)]), "ffffff", "60d880", "y", 3, 12)
    b.outline("106020", .4)
    for r, h in ((6.5, "f8a018"), (4.2, "ffe860"), (2, "ffffff")):
        t = np.arctan2(c.y - 8, c.x - 8)
        d = np.hypot(c.x - 8, c.y - 8)
        c.paint(d < r * (.62 + .38 * np.cos(t * 6)), h)
    return a, b, c


# ------------------------------------------------------------------ carrera
def car(body, dark, light, turn=0, brake=False):
    """Auto deportivo visto desde atras, 48 x 30."""
    k = Canvas(48, 30, 6)
    s = turn * 2.4                                            # al doblar el techo se corre y asoma el costado
    if turn:
        side = 1 if turn > 0 else -1
        k.paint(k.poly([(24 - side * 20, 12), (24 - side * 23.4, 15), (24 - side * 23.4, 24), (24 - side * 18, 25)]), dark)
    for x in (7.5, 40.5):
        k.paint(k.box(x - 5, 17, x + 5, 29.4, 2), "20202c", "0a0a10", "y", 17, 29)
    k.paint(k.poly([(14 + s, 2.4), (34 + s, 2.4), (39 + s * .4, 12), (9 + s * .4, 12)]), light, dark, "y", 1, 13)
    k.paint(k.poly([(15.6 + s, 4), (32.4 + s, 4), (36 + s * .5, 11), (12 + s * .5, 11)]), "283c60", "0c1424", "y", 3, 11)
    k.paint(k.poly([(17 + s, 4.4), (21 + s, 4.4), (17 + s * .6, 10.6), (13.6 + s * .6, 10.6)]), "7898c8")
    k.paint(k.box(3, 11, 45, 25, 3.4), light, dark, "y", 10, 25)
    k.paint(k.box(3, 13.6, 45, 21, 2), body, dark, "y", 13, 25)
    k.paint(k.box(1.6, 8.4, 46.4, 11, 1), light, body, "y", 8, 11)                                       # aleron
    k.paint(k.box(7, 10.6, 9, 13.4) | k.box(39, 10.6, 41, 13.4), dark)
    k.paint(k.box(5, 15, 43, 19.8, 1), "181820")
    lamp = ("ffd0b0", "ff4020") if brake else ("e83020", "801008")
    for x0, x1 in ((6, 15.6), (32.4, 42)):
        k.paint(k.box(x0, 15.7, x1, 19.2, .8), *lamp, "y", 15, 20)
    k.paint(k.box(18.6, 15.6, 29.4, 19.4), "f0f0e0", "b0b0a0", "y", 15, 20)
    k.paint(k.box(20, 16.8, 28, 18.2), "303848")
    k.paint(k.box(6, 21.6, 42, 25.4, 1), "282830", "101018", "y", 21, 26)
    k.paint(k.ell(13, 24.2, 1.8, 1.4) | k.ell(35, 24.2, 1.8, 1.4), "a0a8b0")
    k.paint(k.ell(13, 24.3, 1, .8) | k.ell(35, 24.3, 1, .8), "100808")
    k.outline("08080c", .45)
    return k


def speaker():
    """Parlante con ruedas, 40 x 32."""
    k = Canvas(48, 32, 6)
    for x in (10, 38):
        k.paint(k.box(x - 4, 22, x + 4, 31.4, 2), "20202c", "0a0a10", "y", 22, 31)
    k.paint(k.box(13, .8, 35, 6, 2.4) & ~k.box(15, 2.6, 33, 8, 1.6), "a8b0c0")
    k.paint(k.box(5, 4.6, 43, 28, 2.6), "5c6480", "20243c", "y", 4, 28)
    k.paint(k.box(6.4, 5.6, 41.6, 7), "98a4c8")
    for x in (14.6, 33.4):
        k.paint(k.ell(x, 17.6, 8.4, 8.4), "d0d8e8", "606880", "y", 9, 26)
        k.paint(k.ell(x, 17.6, 7.1, 7.1), "101018", "3c4058", "y", 10, 25)
        k.paint(k.ell(x, 17.6, 4.2, 4.2), "20f0e0", "087078", "y", 13, 22)
        k.paint(k.ell(x - 1.2, 16, 1.2, .9), "ffffff")
    k.paint(k.box(22, 9, 26, 11.4), "f83060")
    k.paint(k.box(22, 13, 26, 15), "f8d030")
    k.outline("08080c", .45)
    return k


def tree():
    """Palmera, 32 x 32."""
    k = Canvas(32, 32, 8)
    bend = 1.6 * np.sin(k.y / 32 * 3)
    k.paint((np.abs(k.x - 16 - bend) < 1.1 + k.y * .025) & (k.y > 9) & (k.y < 31.6), "b87c40", "503014", "x", 14, 20)
    k.paint((np.abs(k.x - 16 - bend) < 1.1 + k.y * .025) & (k.y > 9) & (k.y < 31.6) & ((k.y * .8) % 1 < .25), "402410")
    for i, (a, ln) in enumerate(((-2.75, 13), (-.4, 13), (-2.2, 12), (-.95, 12), (3.0, 12), (.15, 12), (-1.57, 9))):
        t = np.linspace(0, 1, 40)
        px = 17 + np.cos(a) * ln * t
        py = 9.5 + np.sin(a) * ln * .62 * t + 7.5 * t ** 2.2
        w = 2.1 * np.sin(np.pi * np.clip(t * .93 + .07, 0, 1)) + .15
        m = np.zeros(k.x.shape, bool)
        for x, y, r in zip(px, py, w):
            m |= k.ell(x, y, r, r * .8)
        k.paint(m, ("48c850", "38a840", "60d860")[i % 3], "0c5020", "y", 4, 20)
    k.paint(k.ell(15.4, 10.6, 1.4, 1.4) | k.ell(18.4, 11, 1.4, 1.4), "704018")
    k.outline("08200c", .3)
    return k


class Sheet:
    """Hoja de sprites de 128 x 256: reparte celdas de 16 x 16."""

    def __init__(self):
        self.px = np.zeros((256, 128), int)
        self.free = np.ones((16, 8), bool)

    def put(self, im):
        """Guarda la imagen (indices) y devuelve [(dx, dy, tile de 9 bits)], sin las celdas vacias."""
        h, w = im.shape
        im = np.pad(im, ((0, -h % 16), (0, -w % 16)))
        out = []
        for y in range(0, im.shape[0], 16):
            for x in range(0, im.shape[1], 16):
                c = im[y:y + 16, x:x + 16]
                if c.any():
                    r, k = np.argwhere(self.free)[0]
                    self.free[r, k] = False
                    self.px[r * 16:r * 16 + 16, k * 16:k * 16 + 16] = c
                    out.append((x, y, r * 32 + k * 2))
        return out

    def bytes(self):
        return b"".join(gfx.enc(self.px[y:y + 8, x:x + 8]) for y in range(0, 256, 8) for x in range(0, 128, 8))


def shooter_sheet():
    """Bottle Shooter: canon en 0 (32 x 32), botellas en 4 + 2n (16 x 32), corcho 64, astilla 66 y destello 68."""
    s = Sheet()
    pals, art = [], np.zeros((256, 128), int)
    c = cannon().shrink(32, 32)
    p = palette([c])
    art[:32, :32] = index(c, p)
    pals.append(p)
    pos = [(0, 32), (0, 48), (0, 64), (0, 80), (0, 96), (0, 112), (32, 112)]
    for (y, x), b in zip(pos, bottles()):
        b = b.shrink(16, 32)
        p = palette([b])
        art[y:y + 32, x:x + 16] = index(b, p)
        pals.append(p)
    b = [k.shrink(16, 16) for k in bits()]
    for i, (k, pal) in enumerate(((b[0], 5), (b[1], 1), (b[2], 6))):      # usan paletas de jarra, clasica y oro
        art[32:48, i * 16:i * 16 + 16] = index(k, pals[pal])
    s.px = art
    return s.bytes(), b"".join(words(p) for p in pals)


LODS = [2.2, 1.7, 1.3, 1.0, .77, .59, .45, .33]                # pixeles de pantalla por pixel de mapa


def racer_sheet():
    """Devuelve (sprites, paletas, metasprites). Metasprites: nombre -> por cada tamano, [(dx, dy, tile, espejo)]."""
    s, meta = Sheet(), {}
    red = [car("e02020", "700808", "ff8070", t, b) for t, b in ((0, False), (1, False), (0, True))]
    size = lambda w, h, l: (max(5, round(w * l / 2.2)), max(4, round(h * l / 2.2)))
    parts = [k.shrink(48, 30) for k in red]
    pr = palette(parts)
    names = ["CAR", "CART", "CARB"]
    for n, part in zip(names, parts):
        cells = s.put(index(part, pr))
        meta[n] = [[(x - 24, y - 29, t, 0) for x, y, t in cells]]
    meta["CARL"] = [[(24 - 16 - x, y - 29, t, 1) for x, y, t in [(a + 24, b + 29, c) for a, b, c, _ in meta["CART"][0]]]]

    def lods(name, k, w, h, pal=None, extra=()):
        ims = [k.shrink(*size(w, h, l)) for l in LODS]
        if pal is None:
            pal = palette(ims)
        out = []
        for im in ims:
            hh, ww = im[1].shape
            out.append([(x - ww // 2, y - hh + 1, t, 0) for x, y, t in s.put(index(im, pal))])
        meta[name] = out
        return pal

    green, yellow = [car(*c) for c in (("18b038", "085018", "90ff90"), ("f0b810", "785008", "fff090"))]
    pg = lods("RIVAL", green, 48, 29)
    idx = index(green.shrink(48, 29), pg)                     # el amarillo usa los mismos dibujos con otra paleta
    yr = yellow.shrink(48, 29)[0] / 8.226
    py = np.array([np.round(yr[idx == i + 1].mean(0)) if (idx == i + 1).any() else pg[i] for i in range(len(pg))])
    ps = lods("SPK", speaker(), 48, 31)
    pt = lods("TREE", tree(), 62, 62)
    b = bottles()
    pb = lods("BOTTLE", b[0], 16, 31)
    gi = index(b[0].shrink(16, 31), pb)
    gr = b[5].shrink(16, 31)[0] / 8.226
    pgold = np.array([np.round(gr[gi == i + 1].mean(0)) if (gi == i + 1).any() else pb[i] for i in range(len(pb))])
    spark = bits()[2].shrink(16, 16)
    meta["BOOM"] = [[(x - 8, y - 12, t, 0) for x, y, t in s.put(index(spark, pgold))]]
    print("sprites de la carrera:", 128 - int(s.free.sum()), "de 128 celdas")
    lit = np.array([[31, 31, 12] if c[1] > c[0] + 6 and c[2] > c[0] + 6 else np.minimum(31, c * 1.15 + 1) for c in ps])
    return s.bytes(), b"".join(words(p) for p in (pr, py, pg, ps, pt, pb, pgold, lit)), meta


# ------------------------------------------------------------------ fondos
def tileset(im, limit, pal_of=None):
    """Imagen en indices -> (tiles unicos, mapa)."""
    seen, tiles, mp = {}, [], np.zeros((im.shape[0] // 8, im.shape[1] // 8), int)
    for y in range(mp.shape[0]):
        for x in range(mp.shape[1]):
            t = im[y * 8:y * 8 + 8, x * 8:x * 8 + 8]
            k = t.tobytes()
            if k not in seen:
                seen[k] = len(tiles)
                tiles.append(t.copy())
            mp[y, x] = seen[k]
    assert len(tiles) <= limit, f"{len(tiles)} tiles de {limit}"
    return tiles, mp


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47


def dither(rgb, pal, amount=1.0):
    h, w = rgb.shape[:2]
    b = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None] * amount
    return ((np.asarray(rgb)[..., None, :] / 8.226 + b[..., None] - pal) ** 2).sum(-1).argmin(-1) + 1


def skyline(kind):
    """Paisaje de 128 x 96 que se repite: cielo en degradado, cerros y ciudad con botellas."""
    sky, hill, city, lit = dict(day=(("3878e0", "b8e0ff"), "5898a8", "38688c", "d8f0ff"),
                                dusk=(("482878", "ff9850"), "a04860", "582850", "ffd860"),
                                night=(("080820", "283878"), "1c2850", "10142c", "ffe878"))[kind]
    k = Canvas(128, 96, 1)
    k.paint(k.box(0, 0, 128, 96), sky[0], sky[1], "y", 0, 88)
    h = 78 - 7 * np.sin(k.x / 128 * 2 * np.pi) - 4 * np.sin(k.x / 128 * 6 * np.pi + 1)
    k.paint(k.y > h, hill)
    for x, w, t in ((4, 10, 62), (15, 7, 70), (44, 9, 58), (54, 12, 67), (84, 8, 64), (110, 11, 60)):
        k.paint(k.box(x, t, x + w, 96), city)
    for x, t in ((30, 52), (72, 48), (98, 56)):               # edificios con forma de botella
        r = np.where(k.y < t + 9, 1.6, np.minimum(6, 1.6 + (k.y - t - 9)))
        k.paint((np.abs(k.x - x) <= r) & (k.y > t), city)
    grid = (k.x.astype(int) % 3 == 1) & (k.y.astype(int) % 4 == 1) & ((k.x.astype(int) * 7 + k.y.astype(int) * 5) % 11 < 5)
    k.paint(grid & (np.abs(k.rgb - col(city)).sum(-1) < 1) & (k.y < 90), lit)
    if kind == "night":
        for i in range(26):
            x, y = (i * 53 + 7) % 128, (i * 29 + 5) % 50
            k.paint(k.box(x, y, x + 1, y + 1), "f0f0ff" if i % 3 else "8890c0")
    return k.rgb


def skies():
    """Un solo juego de tiles por paisaje. Devuelve [(tiles, mapa 32x32, paletas 5 y 6)]."""
    out = []
    for kind in ("day", "dusk", "night"):
        rgb = skyline(kind)
        pal = palette([(rgb, np.ones(rgb.shape[:2], bool))])
        # el cielo se trama por filas de a 4 pixeles, asi se repite y ocupa pocos tiles
        im = dither(rgb, pal, 1.6)
        tiles, mp = tileset(im, 192)
        m = np.zeros((32, 32), int)
        for y in range(32):
            for x in range(32):
                m[y, x] = mp[min(y, 11), x % 16]
        out.append((b"".join(gfx.enc(t) for t in tiles), (m | 5 << 10).astype("<u2").tobytes(), words(pal, 0)))
    return out


def bar():
    """Fondo de Bottle Shooter: pared de ladrillos con estantes de botellas y luces."""
    k = Canvas(256, 224, 1)
    k.paint(k.box(0, 0, 256, 224), "1c1430", "0c0a18", "y", 0, 200)
    row = (k.y // 8).astype(int)
    brick = (k.y % 8 < 1) | ((k.x + (row % 2) * 8) % 16 < 1)
    k.paint(brick, "100c1e", "08060e", "y", 0, 200)
    glow = np.exp(-(((k.x % 64) - 32) / 26) ** 2 - ((k.y - 30) / 46) ** 2)[..., None]
    k.rgb += glow * np.array([70, 26, 60])
    for sy in (92, 152):
        for i in range(16):                                   # botellas en penumbra
            x, c = i * 16 + 8, ("204c30", "4c2030", "283c5c", "54401c")[(i * 3 + sy // 60) % 4]
            t = sy - 30 + (i * 5 % 3) * 3
            r = np.where(k.y < t + 9, 1.8, np.minimum(4.8, 1.8 + (k.y - t - 9) * .9))
            m = (np.abs(k.x - x) <= r) & (k.y > t) & (k.y < sy)
            k.paint(m, c)
            k.paint(m & (k.x < x - r * .45) & (k.x > x - r * .8), "586878")
        k.paint(k.box(0, sy, 256, sy + 5), "6c4424", "2c180c", "y", sy, sy + 5)
    k.paint(k.box(0, 216, 256, 224), "a06830", "3c200c", "y", 214, 224)
    k.paint(k.box(0, 214, 256, 216), "e8a858")
    pal = palette([(k.rgb, np.ones((224, 256), bool))])
    tiles, mp = tileset(dither(k.rgb, pal, 1.0), 256)
    m = np.zeros((32, 32), int)
    m[:28] = mp
    return b"".join(gfx.enc(t) for t in tiles), (m | 5 << 10).astype("<u2").tobytes(), words(pal, 0)


# ------------------------------------------------------------------ circuitos
RC, HALF = 88, 40                                             # radio de las curvas y medio ancho de la ruta
TRACKS = [
    [(128, 128), (896, 128), (896, 896), (640, 896), (640, 432), (384, 432), (384, 896), (128, 896)],
    [(128, 128), (896, 128), (896, 400), (400, 400), (400, 640), (896, 640), (896, 896), (128, 896)],
    [(128, 128), (480, 128), (480, 352), (704, 352), (704, 128), (896, 128), (896, 896), (640, 896), (640, 608), (384, 608), (384, 896), (128, 896)],
]
GROUND = {"day": "48b040 3c9c38 70d060 6c6c78 60606c f8f8f8 e02828 f0f0f0 101018 8c8c98",
          "dusk": "a07838 8c6830 c89850 5c5064 524858 ffe8d0 d03030 f0d8c8 100c18 786880",
          "night": "1c5048 184440 2c6c5c 383c54 32364c c8d0f0 a02850 a8b0d0 04040c 545878"}
G1, G2, TUFT, ROAD, ROAD2, LINE, CURB, CURB2, BLACK, SEAM = range(113, 123)


def path(corners):
    """Linea central: arcos de radio RC en cada esquina. Devuelve puntos cada ~1 px y rumbo, desde la recta izquierda hacia arriba."""
    P = [np.array(p, float) for p in corners]
    n, pts = len(P), []
    unit = lambda v: v / np.hypot(*v)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        d0, d1 = unit(b - a), unit(c - b)
        s, e = b - d0 * RC, b + d1 * RC
        o = s + d1 * RC
        prev = P[i - 1] + d0 * RC
        for t in np.arange(0, np.hypot(*(s - prev)), 1):
            pts.append(prev + d0 * t)
        for t in np.arange(0, np.pi / 2, 1 / RC):
            pts.append(o - d1 * RC * np.cos(t) + d0 * RC * np.sin(t))
    pts = np.array(pts)
    k = int(np.argmin(np.abs(pts - np.array([corners[-1][0], 640])).sum(1)))       # salida en la recta de la izquierda
    return np.roll(pts, -k, 0)


def draw_track(corners):
    """Imagen de 1024 x 1024 en indices de color."""
    P = [np.array(p, float) for p in corners]
    y, x = np.mgrid[0:1024, 0:1024] + .5
    best, along = np.full(x.shape, 1e9), np.zeros(x.shape)
    n = len(P)
    unit = lambda v: v / np.hypot(*v)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        d0, d1 = unit(b - a), unit(c - b)
        prev, s = a + d0 * RC, b - d0 * RC
        u = (x - prev[0]) * d0[0] + (y - prev[1]) * d0[1]
        v = np.abs((x - prev[0]) * d0[1] - (y - prev[1]) * d0[0])
        m = (u >= 0) & (u <= np.hypot(*(s - prev))) & (v < best)
        best[m], along[m] = v[m], (x * abs(d0[0]) + y * abs(d0[1]))[m]
        o = s + d1 * RC
        dx, dy = x - o[0], y - o[1]
        q = (dx * d1[0] + dy * d1[1] <= 0) & (dx * d0[0] + dy * d0[1] >= 0)
        r = np.abs(np.hypot(dx, dy) - RC)
        m = q & (r < best)
        best[m] = r[m]
        along[m] = (np.arctan2(np.abs(dy), np.abs(dx)) / (np.pi / 2) * 128)[m]
    im = np.full(x.shape, G1)
    by, bx = (y // 8).astype(int), (x // 8).astype(int)
    far = best.reshape(128, 8, 128, 8).min((1, 3)).repeat(8, 0).repeat(8, 1) > HALF + 14
    im[far & (((x // 32) + (y // 32)) % 2 == 0)] = G2
    tuft = far & ((bx * 5 + by * 3) % 17 == 0) & (np.hypot(x % 8 - 4, (y % 8 - 4)) < 2.2)
    im[tuft] = TUFT
    im[best < HALF + 5] = np.where((along // 16) % 2 == 0, CURB, CURB2)[best < HALF + 5]
    im[best < HALF] = ROAD
    im[(best < HALF - 2) & (best > HALF - 5)] = LINE
    im[(best < 1.6) & ((along // 16) % 2 == 0)] = LINE
    sx = corners[-1][0]
    g = (np.abs(x - sx) < HALF - 5) & (y > 608) & (y < 624)     # meta
    im[g] = np.where(((x // 8) + (y // 8)) % 2 == 0, CURB2, BLACK)[g]
    return im, best


def circuits():
    """Devuelve (256 tiles de Modo 7, [mapa de 128 x 128], es_ruta[256], [datos del recorrido])."""
    ims, tiles, seen, maps, data = [], [], {}, [], []
    count = {}
    drawn = [draw_track(c) for c in TRACKS]
    for im, _ in drawn:
        for t in im.reshape(128, 8, 128, 8).transpose(0, 2, 1, 3).reshape(-1, 64):
            k = t.astype(np.uint8).tobytes()
            count[k] = count.get(k, 0) + 1
    keys = sorted(count, key=lambda k: -count[k])
    print("tiles distintos en los circuitos:", len(keys))
    pal = np.array([col(h) for h in ["000000"] + GROUND["day"].split()])
    A = np.array([np.frombuffer(k, np.uint8) for k in keys])
    F = pal[A.astype(int) - 112].reshape(len(keys), -1)
    keep = list(range(len(keys)))
    alias = {}
    w = np.array([count[k] for k in keys], float)
    while len(keep) > 256:                                    # une los pares mas parecidos
        f = F[keep]
        d = (f ** 2).sum(1)[:, None] + (f ** 2).sum(1)[None] - 2 * f @ f.T
        np.fill_diagonal(d, np.inf)
        cost = d.min(1) * w[keep]
        i = int(cost.argmin())
        j = int(d[i].argmin())
        a, b = keep[i], keep[j]
        alias[a] = b
        w[b] += w[a]
        keep.remove(a)

    def root(i):
        while i in alias:
            i = alias[i]
        return i

    slot = {k: n for n, k in enumerate(keep)}
    num = {k: slot[root(i)] for i, k in enumerate(keys)}
    T = A[keep]
    road = [int((t >= ROAD).mean() > .5 and (np.isin(t, (G1, G2, TUFT))).mean() < .5) for t in T]
    for (im, best), corners in zip(drawn, TRACKS):
        maps.append(bytes(num[t.astype(np.uint8).tobytes()] for t in im.reshape(128, 8, 128, 8).transpose(0, 2, 1, 3).reshape(-1, 64)))
        p = path(corners)
        L = len(p)
        q = p[(np.arange(256) * L / 256).astype(int)]
        d = p[(np.arange(256) * L / 256 + 3).astype(int) % L] - p[(np.arange(256) * L / 256 - 3).astype(int) % L]
        d /= np.hypot(d[:, 0], d[:, 1])[:, None]
        nx, ny = np.round(-d[:, 1] * 64), np.round(d[:, 0] * 64)       # hacia la derecha
        th = np.round(np.arctan2(d[:, 0], -d[:, 1]) * 256 / np.pi).astype(int) % 512
        trees = []
        for i in range(32):                                   # un arbol cada 8 puntos, del lado que quede libre
            c, side = q[i * 8], 1 if i * 7 % 3 else -1
            nn = np.array([nx[i * 8], ny[i * 8]]) / 64
            for o in (side * 68, -side * 68, side * 62, -side * 62, 0):
                a, b = (c + nn * o).astype(int)
                if o == 0 or best[b % 1024, a % 1024] > HALF + 16:
                    break
            trees.append(o & 255)
        w16 = lambda v: np.asarray(v, int).astype("<u2").tobytes()
        data.append(dict(raw=w16(np.round(q[:, 0] * 64)) + w16(np.round(q[:, 1] * 64)) + w16(th) + bytes(trees), trees=trees, length=L))
    hi = T.reshape(-1).tobytes().ljust(16384, b"\0")
    return hi, maps, road + [0] * (256 - len(road)), data


def ground(kind):
    return b"\0\0" + b"".join(gfx.rgb(h).to_bytes(2, "little") for h in GROUND[kind].split()).ljust(30, b"\0")


def tables(meta, road):
    """Tablas de la carrera y de los juegos en ensamblador."""
    rows = lambda n, d, v: f"{n}:\n" + "".join(f"  {d} " + ",".join(str(int(x)) for x in v[i:i + 16]) + "\n" for i in range(0, len(v), 16))
    z = np.maximum(np.arange(512), 41)
    o = rows("sint", ".byte", np.round(255 * np.sin(np.pi * np.arange(256) / 256)))
    o += rows("scalet", ".word", np.round(256 * FOCAL / z))
    o += rows("ytab", ".byte", np.minimum(255, np.round(HOR + K * FOCAL / z)))
    lim = [np.sqrt(a * b) for a, b in zip(LODS, LODS[1:])]
    o += rows("lodt", ".byte", [sum(FOCAL / max(4 * i + 2, 1) < l for l in lim) for i in range(128)])
    o += rows("vramp", ".word", [(1023 - FOCAL - TOP - 1 - j) & 0x1FFF for j in range(1024 + LINES)])
    o += rows("roadt", ".byte", road)
    o += rows("falls", ".word", [round(256 * 1.15 * (0.45 + 0.125 * lv) * k) for k in (1, .75, .95, .9, .6, 1.7, 1.1) for lv in range(1, 11)])

    def cells(name, l):
        return f"{name}: .byte {len(l)}\n" + "".join(f"  .byte {x & 255},{y & 255},{t & 255},{t >> 8 | f << 6}\n" for x, y, t, f in l)

    for n in ("CAR", "CART", "CARL", "CARB", "BOOM"):
        o += cells("m_" + n.lower(), meta[n][0])
    for n in ("BOTTLE", "TREE", "SPK", "RIVAL"):
        for i, l in enumerate(meta[n]):
            o += cells(f"m_{n.lower()}{i}", l)
    o += "metas:\n"
    for n in ("BOTTLE", "BOTTLE", "TREE", "SPK", "RIVAL", "RIVAL"):
        o += "  .word " + ",".join(f"m_{n.lower()}{i}" for i in range(8)) + "\n"
    return o


# ------------------------------------------------------------------ perspectiva
HOR, TOP, LINES, K, FOCAL, ZCAR = 72, 85, 140, 58, 160, 80    # horizonte, primera linea en Modo 7, altura de camara, foco


def matrix():
    """Por cada uno de 512 rumbos, 140 valores 8.8: coseno x escala de la linea. La HDMA los lee directo del ROM."""
    lam = K / (np.arange(TOP, TOP + LINES) - HOR)
    c = np.cos(np.arange(512) * 2 * np.pi / 512)
    return [np.round(256 * lam * v).astype("<i2").tobytes() for v in c]


if __name__ == "__main__":
    import sys
    from PIL import Image
    out = sys.argv[1]

    def show(data, pals, name, scale=3):
        s = np.zeros((256, 128), int)
        for n in range(512):
            b = data[n * 32:n * 32 + 32]
            for y in range(8):
                for x in range(8):
                    v = sum((b[(y * 2 + p) if p < 2 else (16 + y * 2 + p - 2)] >> (7 - x) & 1) << p for p in range(4))
                    s[n // 16 * 8 + y, n % 16 * 8 + x] = v
        return s

    d, p = shooter_sheet()
    a = show(d, p, "")
    pal = lambda p, i: np.array([[(v & 31) * 8, (v >> 5 & 31) * 8, (v >> 10 & 31) * 8] for v in np.frombuffer(p, "<u2")[i * 16:i * 16 + 16]], np.uint8)
    sh = np.zeros((64, 128, 3), np.uint8)
    which = np.zeros((64, 128), int)
    for i, x in enumerate((32, 48, 64, 80, 96, 112)):
        which[:32, x:x + 16] = i + 1
    which[32:, 112:] = 7
    which[32:48, :16], which[32:48, 16:32], which[32:48, 32:48] = 5, 1, 6
    for i in range(8):
        sh[which == i] = pal(p, i)[a[:64]][which == i]
    d, p, meta = racer_sheet()
    a = show(d, p, "")
    use = np.zeros((256, 128), int)
    for n, i in (("CAR", 0), ("CART", 0), ("CARB", 0), ("RIVAL", 2), ("SPK", 3), ("TREE", 4), ("BOTTLE", 5), ("BOOM", 6)):
        for l in meta[n]:
            for _, _, t, _ in l:
                use[t // 16 * 8:t // 16 * 8 + 16, t % 16 * 8:t % 16 * 8 + 16] = i
    rs = np.zeros((256, 128, 3), np.uint8)
    for i in range(8):
        rs[use == i] = pal(p, i)[a][use == i]
    sheet = Image.new("RGB", (1400, 1040), (90, 90, 110))
    sheet.paste(Image.fromarray(sh).resize((512, 256), 0), (0, 0))
    sheet.paste(Image.fromarray(rs).resize((384, 768), 0), (0, 266))

    def bgshow(t, m, p, h):
        m = np.frombuffer(m, "<u2").reshape(32, 32) & 1023
        im = np.zeros((256, 256), int)
        for y in range(32):
            for x in range(32):
                b = t[m[y, x] * 32:m[y, x] * 32 + 32]
                for yy in range(8):
                    for xx in range(8):
                        im[y * 8 + yy, x * 8 + xx] = sum((b[(yy * 2 + q) if q < 2 else (16 + yy * 2 + q - 2)] >> (7 - xx) & 1) << q for q in range(4))
        return Image.fromarray(pal(p, 0)[im][:h])

    sheet.paste(bgshow(*bar(), 224).resize((512, 448), 0), (400, 266))
    for i, k in enumerate(skies()):
        sheet.paste(bgshow(*k, 96).resize((384, 144), 0), (520, i * 0) if i == 0 else (912, (i - 1) * 146))
    hi, maps, road, data = circuits()
    T = np.frombuffer(hi, np.uint8).reshape(256, 8, 8)
    for i, (m, kind) in enumerate(zip(maps, ("day", "dusk", "night"))):
        im = T[np.frombuffer(m, np.uint8).reshape(128, 128)].transpose(0, 2, 1, 3).reshape(1024, 1024)
        g = np.array([[(v & 31) * 8, (v >> 5 & 31) * 8, (v >> 10 & 31) * 8] for v in np.frombuffer(ground(kind), "<u2")], np.uint8)
        sheet.paste(Image.fromarray(g[im - 112]).resize((320, 320)), (400 + i * 330, 720))
        print("largo", data[i]["length"], "arboles", sum(t != 0 for t in data[i]["trees"]))
    sheet.paste(Image.fromarray(g[im - 112][:300, :300]), (930, 400))
    sheet.save(out)
