"""Hace sonar los presets del sinte de percusion desde INS y mide cada uno.
Uso: python tests/test_drums.py [salida.wav] [primer banco] [bancos]"""
import os
import sys
import wave

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")]
import drums
import dsp
import songs
from snes import REGION, SYM, Snes

HZ, GAP = 2048000, 62
B0, NB = int(sys.argv[2]) if len(sys.argv) > 2 else 0, int(sys.argv[3]) if len(sys.argv) > 3 else 8
names = list(drums.BANKS)
n = Snes(dsp=True).press("S+l", "S+R", "S+R", "l").wait(5).press(*"R" * ((B0 - names.index(songs.TECHNO["drums"])) % 8)).wait(90).read("ram", 0, 65536, True)
n.poke(SYM["SONG"] + 64 + 22, [0] * 11).press("S+D", "S+U").wait(60)
plan, lane = [], 7                                            # recorre las filas ida y vuelta
for b in range(B0, B0 + NB):
    if b > B0:
        n.press("R").wait(110)
    for k in range(8):
        plan.append((b, lane))
        n.press("A").wait(GAP + 40 * (lane in (3, 7)))
        if k < 7:
            n.press("l" if (b - B0) % 2 == 0 else "r")
            lane += -1 if (b - B0) % 2 == 0 else 1
    n.read(f"b{b}", SYM["SONG"] + 384, 64)
n.run()
for b in range(B0, B0 + NB):
    assert list(n.mem[f"b{b}"]) == drums.bank(names[b]), names[b]
print("ok los presets llegan a la cancion")
k = [(c, v) for c, r, v in n.log if r == 0x4C and v & 0xF8]
hits = [k[0]]                                                 # un golpe = disparos con menos de 60 ms entre si
for a in k[1:]:
    if a[0] - hits[-1][0] > .2 * HZ:
        hits.append(a)
hits = hits[-(8 * NB + NB - 1):] if len(hits) > 8 * NB + NB - 1 else hits
assert len(hits) == 9 * NB - 1, len(hits)
end = n.log[-1][0] + int(HZ * 1.6)
mix, voices, _ = dsp.render(n.log, n.mem["ram"], k[0][0] - 2000, end, HZ)
bad, out, i = [], [], 0
for b in range(B0, B0 + NB):
    if b > B0:
        i += 1                                                # al cambiar de banco suena la fila elegida
    print(f"{names[b]:8}", end="")
    for _ in range(8):
        lane = plan[len(out)][1]
        s = int((hits[i][0] - k[0][0] + 2000) / HZ * dsp.FS)
        i += 1
        x = mix[:, s:s + int(GAP / 60 * dsp.FS)].mean(0)
        out.append((b, lane, x))
        e = np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same"))
        dur = np.nonzero(e > e.max() * .1)[0].max() / 32
        f = np.abs(np.fft.rfft(x[:16000] * np.hanning(32000)[16000:])) ** 2
        cen = (f * np.arange(len(f)) * 2).sum() / f.sum()
        pk, rms = np.abs(x).max(), 20 * np.log10(np.sqrt((x[:3200] ** 2).mean()) + 1e-9)
        print(f" | {drums.LANES[lane]} {pk:.2f} {rms:3.0f}dB {cen:5.0f}Hz {dur:4.0f}ms", end="")
        if not .04 < pk < .95:
            bad.append((names[b], drums.LANES[lane], round(pk, 3)))
        if lane == 0 and cen > 900 or lane == 2 and drums.BANKS[names[b]][2][0] == "OFF" and (cen < 2500 or dur > 160):
            bad.append((names[b], drums.LANES[lane], round(cen), round(dur)))
    print()
if len(sys.argv) > 1 and sys.argv[1] != "-":
    y = np.concatenate([x for _, _, x in sorted(out, key=lambda t: t[:2])])
    with wave.open(sys.argv[1], "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(32000)
        w.writeframes((np.clip(y * 1.2, -1, 1) * 32767).astype("<i2").tobytes())
assert not bad, bad
print(f"ok {len(out)} sonidos con nivel, brillo y duracion razonables ({REGION})")
