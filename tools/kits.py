"""Kits de bateria, ondas de los sintetizadores e instrumentos, listos para la memoria del SPC700.

Kits: 909 y 808 (samples de Bottle Beats mini) y CHIP (con las ondas y el ruido de la NES).
Los tres estan siempre cargados: cambiar de kit no corta el sonido.
"""
import hashlib
import json
import os
import wave

import numpy as np

import brr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANES = ["kick", "snare", "hatc", "hato", "clap", "tom", "perc", "crash"]
KITS = ["909", "808", "CHIP"]

# sample: (frecuencia Hz, segundos, volumen 0-127, paneo 0-16 con 8 al centro, eco)
SPEC = {
    "909": dict(kick=(16000, .30, 127, 8, 0), snare=(20000, .19, 96, 8, 0), hatc=(32000, .055, 62, 10, 0), hato=(24000, .20, 62, 10, 0),
                clap=(20000, .15, 92, 7, 1), tom=(11025, .28, 104, 5, 0), perc=(22050, .035, 78, 4, 1), crash=(16000, .62, 66, 9, 1)),
    "808": dict(kick=(8000, .50, 127, 8, 0), snare=(20000, .11, 96, 8, 0), hatc=(32000, .055, 60, 10, 0), hato=(22050, .30, 56, 10, 0),
                clap=(20000, .15, 92, 7, 1), tom=(8000, .20, 108, 5, 0), perc=(12000, .24, 60, 4, 1), crash=(16000, .55, 66, 9, 1)),
    "CHIP": dict(kick=(8000, .16, 79, 8, 0), snare=(12000, .16, 52, 8, 0), hatc=(32000, .04, 37, 10, 0), hato=(12000, .19, 35, 10, 0),
                 clap=(12000, .13, 48, 7, 1), tom=(8000, .17, 67, 5, 0), perc=(16000, .06, 43, 4, 1), crash=(11025, .26, 37, 9, 1)),
}

# instrumentos: familia, brillo inicial, brillo final, cuadros de 8 ms por nivel (0 = fijo), ataque 0-15, caida 0-7,
#               sostenido 0-7, liberacion 0-31, volumen 0-127, paneo 0-16, eco, vibrato
SAW, SQR, PUL, TRI = range(4)
PC_INST = [
    (SAW, 4, 1, 4, 15, 5, 4, 14, 112, 8, 0, 0),      # 0 bajo
    (SQR, 5, 1, 3, 15, 5, 3, 17, 68, 6, 1, 0),       # 1 riff acido
    (SAW, 6, 2, 2, 15, 3, 1, 20, 74, 11, 1, 0),      # 2 stab
    (SQR, 3, 2, 6, 15, 3, 1, 21, 72, 12, 1, 0),      # 3 pluck
    (SAW, 1, 4, 9, 9, 5, 6, 9, 74, 5, 1, 2),         # 4 pad
    (SQR, 6, 3, 5, 15, 4, 4, 15, 78, 9, 1, 2),       # 5 lead
    (TRI, 7, 7, 0, 15, 4, 5, 13, 100, 8, 1, 0),      # 6 seno
    (SAW, 7, 0, 1, 15, 2, 0, 24, 80, 8, 1, 0),       # 7 golpe
]
CHIP_INST = [
    (TRI, 0, 0, 0, 15, 7, 7, 0, 64, 8, 0, 0),
    (PUL, 1, 1, 0, 15, 4, 3, 17, 62, 6, 1, 0),
    (PUL, 2, 2, 0, 15, 4, 1, 19, 58, 11, 1, 0),
    (PUL, 0, 0, 0, 15, 3, 1, 21, 60, 12, 1, 0),
    (PUL, 0, 0, 0, 11, 6, 5, 11, 54, 5, 1, 2),
    (PUL, 3, 3, 0, 15, 5, 4, 15, 58, 9, 1, 2),
    (PUL, 2, 2, 0, 9, 6, 5, 12, 50, 8, 1, 3),
    (PUL, 0, 0, 0, 15, 1, 0, 26, 64, 8, 1, 0),
]


# ------------------------------------------------------------------ samples
def read_wav(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768, w.getframerate()


def resample(x, a, b):
    """Cambio de frecuencia con filtro sinc (corta por debajo de la nueva mitad)."""
    t = np.arange(int(len(x) * b / a)) * a / b
    fc, w = min(1, b / a) * 0.94, 48
    k = np.floor(t).astype(int)[:, None] + np.arange(-w, w + 1)
    d = t[:, None] - k
    h = fc * np.sinc(fc * d) * (0.5 + 0.5 * np.cos(np.pi * np.clip(d / (w + 1), -1, 1)))
    return (np.where((k >= 0) & (k < len(x)), x[np.clip(k, 0, len(x) - 1)], 0) * h).sum(1)


def fade(x, part=0.3):
    n = max(1, int(len(x) * part))
    x = x.copy()
    x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return x


def lfsr(n, period, fs, short=False):
    """Ruido de la NES: un paso cada 'period' ciclos de CPU."""
    s, out, prev = 1, np.zeros(n), 0
    idx = (np.arange(n) * 1789773 / fs / period).astype(int)
    seq = []
    for _ in range(idx[-1] + 1):
        seq.append(1 - 2 * (s & 1))
        s = s >> 1 | ((s ^ s >> (6 if short else 1)) & 1) << 14
    return np.array(seq)[idx]


def chip(kind, fs, dur):
    n = int(fs * dur)
    t = np.arange(n) / fs
    fr = np.floor(t * 60)                                     # la NES cambia una vez por cuadro
    tri = lambda f: 2 * np.abs(2 * ((np.cumsum(f) / fs) % 1) - 1) - 1
    steps = lambda x: np.round((x + 1) * 7.5) / 7.5 - 1
    env = lambda v: np.array(v + [0] * 60)[fr.astype(int)] / 15
    if kind == "kick":
        f = np.array([260, 170, 115, 85, 68, 58, 52, 48, 46, 45, 45, 45])[np.minimum(fr, 11).astype(int)]
        return steps(tri(f)) * np.clip((dur - t) / 0.03, 0, 1) + 0.35 * lfsr(n, 202, fs) * env([11, 6, 3])
    if kind == "tom":
        f = np.array([210, 180, 155, 138, 124, 112, 103, 95, 88, 82, 80, 80])[np.minimum(fr, 11).astype(int)]
        return steps(tri(f)) * np.clip((dur - t) / 0.03, 0, 1)
    per, short, vol = dict(snare=(160, 0, [15, 12, 10, 8, 7, 5, 4, 3, 2, 1]), hatc=(16, 0, [12, 7, 3]),
                           hato=(16, 0, [11, 10, 9, 8, 7, 6, 5, 5, 4, 3, 2, 1]), clap=(202, 0, [12, 3, 12, 3, 13, 10, 7, 4]),
                           perc=(96, 1, [12, 8, 5, 2]), crash=(64, 0, [14, 13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 4, 3, 2, 2, 1]))[kind]
    return lfsr(n, per, fs, short) * env(vol)


def drum(kit, lane):
    fs, dur = SPEC[kit][lane][:2]
    if kit == "CHIP":
        x = chip(lane, fs, dur)
    else:
        x, r = read_wav(os.path.join(ROOT, "samples", kit, lane + ".wav"))
        x = resample(x[:int(r * (dur + 0.02))], r, fs)[:int(fs * dur)]
        x = fade(x)
    return x / np.abs(x).max() * 0.92


# ------------------------------------------------------------------ ondas de un ciclo
def cycle(fam, level, n):
    """Ciclo de n muestras. SAW y SQR traen 8 brillos: un filtro resonante hecho con samples."""
    h = np.arange(1, n // 2)
    t = np.arange(n) / n
    if fam in (SAW, SQR):
        amp = np.where((h % 2 == 1) | (fam == SAW), 1 / h, 0)
        kc = [1.6, 3, 5, 8, 12, 18, 28, 60][level]
        amp = amp / np.sqrt(1 + (h / kc) ** 8) * (1 + 2.2 * np.exp(-((h - kc) / (0.22 * kc + 0.4)) ** 2))
        x = (amp[:, None] * np.sin(2 * np.pi * h[:, None] * t)).sum(0)
    elif fam == PUL:
        d = [1 / 8, 1 / 4, 1 / 2, 3 / 4][level & 3]
        x = np.where(t < d, 1.0, -1.0)
        x = x - x.mean()
    elif level < 6:
        x = np.abs(np.round((1 - 4 * np.abs(t - 0.5)) * 7.5 + 7.5) - 7.5) * np.sign(1 - 4 * np.abs(t - 0.5)) / 7.5
    else:
        x = np.sin(2 * np.pi * t)
    x = x * 0.5 / np.sqrt((x ** 2).mean())
    return x * min(1, 0.85 / np.abs(x).max())


ZONES = [256, 128, 64]                                        # muestras por ciclo: graves, medios, agudos


# ------------------------------------------------------------------ armado
def cached(x, loop):
    d = os.path.join(ROOT, "build", "cache")
    os.makedirs(d, exist_ok=True)
    src = open(brr.__file__, "rb").read()
    p = os.path.join(d, hashlib.sha1(np.round(x * 32768).astype("<i4").tobytes() + bytes([loop]) + src).hexdigest())
    if not os.path.exists(p):
        with open(p, "wb") as f:
            f.write(brr.encode(x, loop))
    return open(p, "rb").read()


def build(base):
    """Devuelve (samples en BRR, directorio, tabla de kits, tabla de instrumentos). Direcciones desde 'base'."""
    blob, dirs, seen, sizes = bytearray(), [], {}, {}

    def add(x, loop):
        b = cached(x, loop)
        if b not in seen:
            seen[b] = base + len(blob)
            blob.extend(b)
        dirs.append(seen[b])
        return len(dirs) - 1

    for fam in range(4):
        for n in ZONES:
            for lv in range(8):
                add(cycle(fam, lv, n), True)
    sizes["ondas"] = len(blob)
    kits = []
    for k in KITS:
        a = len(blob)
        for l in LANES:
            fs, _, vol, pan, echo = SPEC[k][l]
            p = round(fs * 4096 / 32000)
            kits += [add(drum(k, l), False), p & 255, p >> 8, vol, pan, echo, 0, 0]
        sizes[k] = len(blob) - a
    inst = []
    for bank in (PC_INST, PC_INST, CHIP_INST):
        for fam, b0, b1, rate, at, de, su, re, vol, pan, echo, vib in bank:
            inst += [fam * 24, b0 | b1 << 4, rate, 0x80 | de << 4 | at, su << 5 | re, vol, pan, echo | vib << 4]
    d = b"".join(bytes([a & 255, a >> 8] * 2) for a in dirs)
    print("memoria de audio:", ", ".join(f"{k} {v}" for k, v in sizes.items()), f"= {len(blob)} bytes")
    return bytes(blob), d, kits, inst
