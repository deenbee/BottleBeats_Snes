"""Codificador y decodificador BRR (4 bits por muestra, bloques de 16 muestras en 9 bytes)."""
import numpy as np

SH = np.repeat(np.arange(13), 4)                              # las 52 combinaciones de desplazamiento y filtro
FI = np.tile(np.arange(4), 13)


def predict(f, p1, p2):
    return np.choose(f, [0 * p1, p1 + (-p1 >> 4), p1 * 2 + (-p1 * 3 >> 5) - p2 + (p2 >> 4), p1 * 2 + (-p1 * 13 >> 6) - p2 + (p2 * 3 >> 4)])


def encode(x, loop=False):
    """x en -1..1. Con loop, el primer bloque no usa historia: cada vuelta decodifica igual."""
    x = np.concatenate([x, np.zeros(-len(x) % 16)])
    s = np.clip(np.round(np.asarray(x) * 16000), -16000, 16000).astype(np.int64)
    out, h1, h2 = bytearray(), 0, 0
    n = len(s) // 16
    for b in range(n):
        p1, p2 = np.full(52, h1), np.full(52, h2)
        err, nib = np.zeros(52), []
        for v in s[b * 16:b * 16 + 16]:
            pr = predict(FI, p1, p2)
            q = np.clip(np.round((v - pr) * 2 / (1 << SH)), -8, 7).astype(np.int64)
            y = np.clip((q << SH >> 1) + pr, -16384, 16383)
            err += (y - v) ** 2
            nib.append(q)
            p1, p2 = y, p1
        if b == 0:
            err[FI > 0] = np.inf
        k = int(np.argmin(err))
        end = b == n - 1
        out.append(SH[k] << 4 | FI[k] << 2 | (2 if loop else 0) | end)
        out += bytes((int(nib[i][k]) & 15) << 4 | int(nib[i + 1][k]) & 15 for i in range(0, 16, 2))
        h1, h2 = int(p1[k]), int(p2[k])
    return bytes(out)


def decode(d):
    out, p1, p2 = [], 0, 0
    for b in range(0, len(d), 9):
        sh, f = d[b] >> 4, d[b] >> 2 & 3
        for i in range(16):
            q = d[b + 1 + i // 2] >> (0 if i & 1 else 4) & 15
            q -= 16 * (q > 7)
            pr = [0, p1 + (-p1 >> 4), p1 * 2 + (-p1 * 3 >> 5) - p2 + (p2 >> 4), p1 * 2 + (-p1 * 13 >> 6) - p2 + (p2 * 3 >> 4)][f]
            y = max(-16384, min(16383, (q << sh >> 1) + pr))
            out.append(y)
            p1, p2 = y, p1
        if d[b] & 1:
            break
    return np.array(out) / 16384
