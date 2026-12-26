"""Sinte de percusion: bancos de presets.

Cada sonido suma un tono con barrido (WAVE TUNE SWEEP SPEED DECAY LEVEL) y un ruido (NOISE COLOR DECAY LEVEL BURST).
Ocupa 8 bytes, y se guarda en la cancion.
"""
LANES = ["KICK", "SNAR", "HATC", "HATO", "CLAP", "TOM", "PERC", "CRSH"]
WAVES = ["OFF", "SINE", "TRI", "SQUARE", "SAW", "PULSE", "RESO", "METAL"]
NOISES = ["WHITE", "METAL", "CHIP", "TONE"]
MARK = 0xD5                                                   # la cancion trae sonidos del sinte

# tono: onda, nota (semitonos desde C1), barrido hacia abajo en semitonos, velocidad 0-15, caida 0-15, nivel 0-15
# ruido: tipo, color 0-31, caida, nivel, golpes extra 0-3
O = ("OFF", 0, 0, 0, 0, 0)
N = ("WHITE", 0, 0, 0, 0)
BANKS = {
    "ANALOG": [
        ("SINE", 7, 24, 5, 12, 15, "WHITE", 14, 0, 4, 0), ("SINE", 31, 12, 3, 5, 10, "WHITE", 21, 6, 10, 0),
        (*O, "METAL", 23, 2, 9, 0), (*O, "METAL", 22, 9, 8, 0), (*O, "WHITE", 15, 7, 12, 3),
        ("SINE", 19, 8, 9, 10, 14, *N), ("SQUARE", 52, 0, 0, 7, 7, "TONE", 23, 7, 6, 0), (*O, "METAL", 21, 14, 9, 0)],
    "PUNCH": [
        ("SINE", 9, 40, 3, 9, 15, "WHITE", 24, 0, 7, 0), ("TRI", 35, 18, 2, 4, 12, "WHITE", 24, 7, 11, 0),
        (*O, "METAL", 26, 1, 10, 0), (*O, "METAL", 25, 8, 9, 0), (*O, "WHITE", 18, 6, 13, 2),
        ("SINE", 24, 14, 6, 8, 15, "WHITE", 16, 1, 4, 0), ("SINE", 62, 4, 0, 3, 11, "WHITE", 20, 0, 5, 0), (*O, "WHITE", 27, 14, 9, 0)],
    "ELECTRO": [
        ("SINE", 5, 32, 4, 13, 15, "TONE", 20, 0, 3, 0), ("SAW", 28, 24, 3, 4, 8, "WHITE", 26, 8, 11, 0),
        (*O, "CHIP", 27, 1, 7, 0), (*O, "METAL", 27, 10, 8, 0), ("SINE", 43, 0, 0, 3, 5, "WHITE", 19, 8, 12, 3),
        ("RESO", 17, 20, 7, 9, 11, *N), ("SINE", 40, 31, 5, 6, 12, *N), (*O, "METAL", 24, 15, 9, 0)],
    "DEEP": [
        ("SINE", 4, 18, 6, 13, 15, *N), ("TRI", 26, 6, 4, 6, 10, "WHITE", 12, 7, 8, 0),
        (*O, "WHITE", 24, 1, 8, 0), (*O, "WHITE", 21, 8, 7, 0), (*O, "WHITE", 11, 8, 11, 2),
        ("SINE", 14, 5, 9, 11, 14, *N), ("SINE", 55, 0, 0, 4, 10, *N), (*O, "WHITE", 17, 15, 8, 0)],
    "LATIN": [
        ("SINE", 12, 14, 4, 8, 15, "WHITE", 12, 0, 4, 0), ("TRI", 45, 6, 1, 4, 11, "WHITE", 22, 3, 7, 0),
        (*O, "WHITE", 28, 2, 7, 0), (*O, "WHITE", 26, 5, 8, 1), ("SINE", 60, 0, 0, 2, 13, "WHITE", 24, 0, 5, 0),
        ("SINE", 31, 4, 3, 7, 14, "WHITE", 14, 0, 4, 0), ("SQUARE", 51, 0, 0, 6, 7, "TONE", 22, 6, 6, 0), (*O, "METAL", 26, 12, 7, 0)],
    "METAL": [
        ("TRI", 6, 48, 4, 9, 15, "METAL", 10, 3, 9, 0), ("SQUARE", 22, 30, 3, 5, 8, "METAL", 17, 7, 11, 0),
        (*O, "CHIP", 30, 2, 8, 0), ("METAL", 60, 0, 0, 8, 7, "CHIP", 28, 8, 6, 0), ("METAL", 44, 0, 0, 5, 9, "WHITE", 13, 7, 11, 3),
        ("SAW", 14, 26, 6, 9, 10, "METAL", 8, 5, 6, 0), ("METAL", 63, 9, 6, 8, 11, *N), ("METAL", 50, 0, 0, 13, 8, "METAL", 18, 14, 9, 0)],
    "ARCADE": [
        ("TRI", 9, 30, 4, 7, 15, "CHIP", 14, 0, 6, 0), ("PULSE", 30, 12, 3, 3, 8, "WHITE", 16, 6, 10, 0),
        (*O, "CHIP", 31, 0, 8, 0), (*O, "CHIP", 29, 6, 7, 0), (*O, "CHIP", 20, 5, 10, 2),
        ("SQUARE", 24, 24, 7, 7, 9, *N), ("PULSE", 56, 15, 8, 6, 9, *N), (*O, "WHITE", 14, 13, 9, 0)],
    "SPACE": [
        ("SINE", 7, 60, 6, 11, 15, *N), ("SINE", 38, 25, 5, 6, 12, "WHITE", 27, 9, 8, 0),
        ("SINE", 63, 0, 0, 1, 7, "METAL", 29, 1, 6, 0), (*O, "METAL", 30, 11, 7, 2), (*O, "METAL", 14, 9, 11, 3),
        ("SINE", 20, 40, 10, 11, 13, *N), ("SINE", 50, 13, 12, 10, 10, *N), ("RESO", 63, 0, 0, 12, 4, "METAL", 25, 15, 8, 1)],
}


def pack(p):
    w, tune, sweep, speed, dec, lev, noise, color, nd, nl, burst = p
    assert tune < 64 and sweep < 64 and color < 32 and burst < 4 and max(speed, dec, lev, nd, nl) < 16, p
    return [WAVES.index(w), tune, sweep, speed | dec << 4, lev | nl << 4, color | NOISES.index(noise) << 6, nd | burst << 4, 0]


def bank(name):
    return sum((pack(p) for p in BANKS[name]), [])


def block(name):
    """128 bytes de la cancion: 8 sonidos, marca, banco y preset de cada fila."""
    b = list(BANKS).index(name)
    return bank(name) + [MARK, b] + [b] * 8 + [0] * 54
