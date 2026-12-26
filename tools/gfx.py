"""Graficos: fuente, celdas de 12x16, sprites y paletas (4 bits por pixel)."""
import numpy as np

# Fuente 5x7 por columnas (bit 0 = arriba), ASCII 32..95. La misma de Bottle Beats NES
F = """0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649552250 0005030000 001C224100 0041221C00
14083E0814 08083E0808 0050300000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31
1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0056360000 0814224100 1414141414
0041221408 0201510906 324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E41495A3A
7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E
7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543 007F414100
0204081020 0041417F00 0402010204 4040404040""".split()

KINDS = ["off", "offb", "on", "acc", "note", "stop", "dim"]
NAMES = " KICSNARHTOLPMEBY12"                                 # letras usadas en los nombres de fila
CELLS = 64                                                    # primer tile de las celdas


def glyph(h):
    cols = [int(h[i:i + 2], 16) for i in range(0, 10, 2)]
    px = np.zeros((8, 8), int)
    for x, c in enumerate(cols):
        for y in range(7):
            if c >> y & 1:
                px[y, x + 1] = px[y, x + 2] = 1
    for y in range(7):                                        # la negrita no tapa los huecos de 1 pixel
        for x in range(1, 4):
            if cols[x - 1] >> y & 1 and not cols[x] >> y & 1 and cols[x + 1] >> y & 1:
                px[y, x + 1] = 0
    for y in range(7, 0, -1):                                 # sombra
        for x in range(7, 0, -1):
            if not px[y, x] and px[y - 1, x - 1] == 1:
                px[y, x] = 2
    shade = np.array([7, 7, 8, 8, 8, 9, 9, 9])[:, None]       # relieve: claro arriba, oscuro abajo
    return np.where(px == 1, shade, px)


def cell(kind):
    """Pad de 12x16 con relieve: 3 claro, 4 medio, 5 oscuro (apagado); 6-9 encendido; 10 blanco."""
    p = np.zeros((16, 12), int)
    if kind == "dim":
        p[7:9, 5:7] = 5
        return p
    hi, mid, lo = {"off": (3, 4, 5), "offb": (11, 12, 13)}.get(kind, (6, 7, 9))
    p[1:15, 0:11] = mid
    if mid == 7:
        p[8:15, 0:11] = 8
    p[1, :11] = p[1:15, 0] = hi
    p[14, :11] = p[1:15, 10] = lo
    for y, x in ((1, 0), (1, 10), (14, 0), (14, 10)):
        p[y, x] = 0
    if kind == "acc":
        p[5:11, 3:8] = 10
        p[5, 3] = p[5, 7] = p[10, 3] = p[10, 7] = 7
    if kind == "note":
        p[3:5, 2:9] = 10
    if kind == "stop":
        p[1:15, 0:11] = np.where(p[1:15, 0:11] > 0, 13, 0)
        p[7:9, 2:9] = 10
    return p


def tiles_bg():
    t = [glyph(h) for h in F]
    c = [cell(k) for k in KINDS]
    n = len(KINDS)
    for y in (0, 8):                                          # parte de arriba y de abajo: izquierda, union, derecha
        t += [a[y:y + 8, :8] for a in c]
        t += [np.hstack([a[y:y + 8, 8:], b[y:y + 8, :4]]) for a in c for b in c]
        t += [b[y:y + 8, 4:] for b in c]
    # letras de los nombres de fila, bajadas 4 pixeles para centrarlas en las celdas de 16
    low = [np.vstack([np.zeros((4, 8), int), glyph(F[ord(ch) - 32]), np.zeros((4, 8), int)]) for ch in NAMES]
    led = np.zeros((8, 8), int)                               # led con el relieve de los pads; el color lo da la paleta
    led[0:7, 0:7] = 4
    led[4:7, 0:7] = 5
    led[0, 0:7] = led[0:7, 0] = 3
    led[6, 0:7] = led[0:7, 6] = 6
    led[0, 0] = led[0, 6] = led[6, 0] = led[6, 6] = 0
    return t + [g[:8] for g in low] + [g[8:] for g in low] + [led, led]


def lane_rows(lanes):
    """Texto de cada fila como numeros de tile de la mitad de arriba (la de abajo esta len(NAMES) despues)."""
    first = CELLS + 2 * (2 * len(KINDS) + len(KINDS) ** 2)
    return f"BAR = {first + 2 * len(NAMES)}\nt_lanes:\n" + "".join("  .byte " + ",".join(str(first + NAMES.index(c)) for c in l.ljust(4)) + "\n" for l in lanes)


def bottle():
    """Botella de 16x32 con brillo."""
    p = np.zeros((32, 16), int)
    for y in range(1, 32):
        r = 2.1 if y < 5 else 1.6 if y < 11 else min(5.6, 1.6 + (y - 11) * 1.0)
        for x in range(16):
            d = x - 7.5
            if abs(d) <= r:
                k = d / max(r, 1)
                p[y, x] = 7 if y < 5 else 1 if k < -0.75 else 2 if k < -0.35 else 3 if k < 0.35 else 4 if k < 0.75 else 5
                if 18 <= y <= 25 and abs(d) < r:
                    p[y, x] = 6 if y in (18, 25) else 8 if (y - 18) % 3 == 1 and abs(d) < 3 else 7
    p[13:17, 5] = p[27:30, 3] = 7
    p[31, 2] = p[31, 13] = 0
    return p


def sprites():
    """Hoja de sprites: 16 tiles por fila. 0 botella, 2 cursor, 4 luz, 5 flecha, 6 parlante."""
    s = np.zeros((32, 128), int)
    s[:, :16] = bottle()
    c = np.zeros((16, 16), int)
    c[0, :13] = c[15, :13] = c[:, 0] = c[:, 12] = 1
    c[1, 1:12] = c[14, 1:12] = c[1:15, 1] = c[1:15, 11] = 2
    s[:16, 16:32] = c
    for y in range(8):
        for x in range(8):
            d = np.hypot(x - 3, y - 3.5)
            s[y, 32 + x] = 3 if d < 1.3 else 4 if d < 2.4 else 5 if d < 3.2 else 0
    for y in range(5):
        s[y, 40 + y:51 - y] = 1
    s[:8, 48:56] = 6                                          # fondo del cursor de texto
    return s


def enc(t):
    t = np.asarray(t)
    b = lambda y, k: int(sum((int(v) >> k & 1) << (7 - x) for x, v in enumerate(t[y])))
    return bytes(b(y, k) for y in range(8) for k in (0, 1)) + bytes(b(y, k) for y in range(8) for k in (2, 3))


def rgb(h):
    r, g, b = (int(h[i:i + 2], 16) >> 3 for i in (0, 2, 4))
    return r | g << 5 | b << 10


GRAY = "a8a8a8 8c8c8c 585858"
DARK = "787878 5c5c5c 383838"


def palettes():
    # 0-2 fondo, color y sombra; 3-6 led con relieve; 7-9 degradado de las letras
    text = lambda c, led, letters: ["08080c", c, "202028"] + led.split() + letters.split()
    pad = lambda on: ["08080c", "ffffff", "202024"] + GRAY.split() + on.split() + ["ffffff"] + DARK.split()
    bg = [text("ffffff", "ffffff e8e8e8 c8c8c8 888888", "ffffff d8dcec 98a0bc"), text("f83028", "ff8070 e81818 c00808 700000", "ffa898 ff4838 c01818"),
          text("8c8c8c", "606060 404040 343434 202020", "a8a8b0 80808c 585864"), text("38e838", "a0ffa0 38d838 20a820 0c600c", "c0ffc0 40e840 189c30"),
          text("f8c020", "ffe890 f0b818 c88c08 704800", "fff4b0 f8c428 c87c10"),
          pad("ff7060 e81818 c00808 700000"), pad("ffc860 f09018 c86c08 703800"), text("60c0ff", "c0e8ff 60c0ff 3090e0 104880", "d0f0ff 60c0ff 3078d8")]
    ob = [["000000", "b8ffb8", "60e860", "20b830", "108020", "085010", "a06010", "f8f8f8", "d02020"],       # botella
          ["000000", "fff060", "a07000", "ffffff", "40ff40", "108010", "203070"]]                                       # cursor y luces
    out = b""
    for p in bg + [[]] * 0 + ob:
        out += b"".join(rgb(c).to_bytes(2, "little") for c in p).ljust(32, b"\0")
    return out[:256].ljust(256, b"\0") + out[256:].ljust(256, b"\0")


def build():
    bg = b"".join(enc(t) for t in tiles_bg())
    s = sprites()
    ob = b"".join(enc(s[y:y + 8, x:x + 8]) for y in range(0, 32, 8) for x in range(0, 128, 8))
    assert len(bg) <= 0x2000
    return bg, ob, palettes()
