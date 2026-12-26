"""Reconstruye la salida del chip de sonido (S-DSP) a partir de los registros que escribio el motor.

Aproximado pero fiel en lo que importa: samples BRR reales, tono, envolventes, volumen, paneo y eco con FIR.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import brr

FS = 32000
PERIOD = [0, 2048, 1536, 1280, 1024, 768, 640, 512, 384, 320, 256, 192, 160, 128, 96, 80, 64, 48, 40, 32, 24, 20, 16, 12, 10, 8, 6, 5, 4, 3, 2, 1]
s8 = lambda v: v - 256 if v > 127 else v


def envelope(a1, a2, gain, n):
    """Envolvente de 0 a 1 durante n muestras desde el disparo."""
    if not a1 & 0x80:
        return np.full(n, (gain & 127) / 128)
    ar, dr, sl, sr = a1 & 15, a1 >> 4 & 7, (a2 >> 5) + 1, a2 & 31
    na = 2 if ar == 15 else 64 * PERIOD[ar * 2 + 1]
    t = np.arange(n)
    e = np.minimum(1, (t + 1) / na)
    kd = np.log(255 / 256) / PERIOD[dr * 2 + 16]
    td = np.log(sl / 8) / kd if sl < 8 else 0
    d = t - na
    ks = np.log(255 / 256) / PERIOD[sr] if sr else 0
    return np.where(d < 0, e, np.where(d < td, np.exp(kd * np.maximum(d, 0)), sl / 8 * np.exp(ks * np.maximum(d - td, 0))))


def render(log, ram, t0, t1, hz):
    """log = [(ciclo, registro, valor)], ram = 64 KB. Devuelve (mezcla estereo, voces mono, disparos)."""
    n = int((t1 - t0) / hz * FS)
    reg, tl = [0] * 128, []
    for c, r, v in log:
        if c < t0:
            reg[r & 127] = v
        elif c < t1:
            tl.append((int((c - t0) / hz * FS), r, v))
    base = (reg[0x5D] or 0) << 8
    cache = {}

    def sample(src):
        if src not in cache:
            a, l = (ram[base + src * 4 + k] | ram[base + src * 4 + k + 1] << 8 for k in (0, 2))
            e = a
            while not ram[e] & 1:
                e += 9
            cache[src] = (brr.decode(ram[a:e + 9]), bool(ram[e] & 2))
        return cache[src]

    dry, wet, voices, kons = np.zeros((2, n)), np.zeros((2, n)), [], []
    for v in range(8):
        R = lambda k: v << 4 | k
        cur = list(reg)
        ev = [e for e in tl if e[1] >> 4 == v and e[1] & 15 < 10 or e[1] in (0x4C, 0x5C, 0x4D) and (e[1] == 0x4D or e[2] >> v & 1)]
        out, start = np.zeros(n), None
        marks = []                                            # tramos con registros constantes desde cada KON
        for t, r, val in ev + [(n, None, 0)]:
            if start is not None and t > marks[-1][0]:
                marks[-1][1] = t
            if r == 0x4C or r is None or r == 0x5C:
                if start is not None and r != 0x5C or start is not None and r == 0x5C and rel is None:
                    if r == 0x5C:
                        rel = t
                        continue
                    _voice(marks, start, rel, t, sample, dry, wet, out)
                if r == 0x4C:
                    start, rel = t, None
                    marks = [[t, t, list(cur[R(0):R(8)]), cur[0x4D] >> v & 1]]
                    kons.append((t, v, cur[R(4)], cur[R(2)] | cur[R(3)] << 8))
            else:
                cur[r] = val
                if start is not None:
                    marks.append([t, t, list(cur[R(0):R(8)]), cur[0x4D] >> v & 1])
        voices.append(out)
    # eco: retardo EDL x 16 ms, FIR de 8 y realimentacion
    d = max(1, reg[0x7D] & 15) * 512
    fir = np.array([s8(reg[k << 4 | 15]) for k in range(8)])[::-1] / 128
    fb = s8(reg[0x0D]) / 128
    echo = np.zeros((2, n + d + 8))
    for i in range(0, n, d):                                  # lo leido depende solo de lo escrito un retardo antes
        for ch in range(2):
            j = min(n, i + d)
            seg = echo[ch, max(0, i - 7):j]
            seg = np.concatenate([np.zeros(7 - min(i, 7)), seg])
            f = np.convolve(seg, fir, "valid")[:j - i]
            k = slice(i + d, i + d + len(f))
            echo[ch, k] = (wet[ch, i:j] + f * fb)[:len(echo[ch, k])]
            dry[ch, i:j] = dry[ch, i:j] * s8(reg[ch << 4 | 0x0C]) / 128 + f * s8(reg[ch << 4 | 0x2C]) / 128
    return dry, np.array(voices), sorted(kons)


def _voice(marks, start, rel, end, sample, dry, wet, out):
    m = end - start
    if m <= 0:
        return
    pitch, src, vol, ech = np.zeros(m), np.zeros(m, int), np.zeros((2, m)), np.zeros(m)
    for a, b, r, e in marks:
        k = slice(a - start, max(b, a) - start)
        pitch[k], src[k], ech[k] = r[2] | (r[3] & 63) << 8, r[4], e
        vol[0, k], vol[1, k] = s8(r[0]) / 128, s8(r[1]) / 128
    # las escrituras justo antes del disparo ya estan en la primera marca
    pos = np.concatenate([[0], np.cumsum(pitch)[:-1]]) / 4096
    x = np.zeros(m)
    for s in np.unique(src):
        w, loop = sample(s)
        k = src == s
        p = pos[k] % len(w) if loop else pos[k]
        i = p.astype(int)
        w2 = np.concatenate([w, w[:1] if loop else [0]])
        ok = i < len(w)
        i = np.minimum(i, len(w) - 1)
        x[k] = np.where(ok, w2[i] + (w2[i + 1] - w2[i]) * (p - np.floor(p)), 0)
    r = marks[0][2]
    env = envelope(r[5], r[6], r[7], m)
    if rel is not None:
        q = rel - start
        env[q:] = np.maximum(0, env[q] - np.arange(m - q) / 256)
    x = x * env
    out[start:end] += x * np.abs(vol).max(0)
    dry[:, start:end] += x * vol
    wet[:, start:end] += x * vol * ech
