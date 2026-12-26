"""Mide tempo, notas, bateria y nivel de la salida.   Uso: python tests/test_audio.py KIT [POSICION] [salida.wav]
KIT: 0 = 909, 1 = 808, 2 = CHIP. POSICION: compas inicial de la cancion (toca 4)."""
import os
import sys
import wave

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")]
import dsp
import kits
import songs
from snes import REGION, SYM, Snes

kit = int(sys.argv[1]) if len(sys.argv) > 1 else 0
pos = int(sys.argv[2]) if len(sys.argv) > 2 else 20
BARS, HZ, S = 4, 2048000, SYM["SONG"]
order = [x - 1 for x in songs.TECHNO["order"]][pos:pos + BARS]
fps = 60.1 if REGION == "Ntsc" else 50.0

n = Snes(dsp=True)
for _ in range(kit):
    n.press("S+r")
n.poke(S + 128, order).poke(S + 6, [BARS]).wait(5).read("ram", 0, 65536, True).press("T")
n.wait(int((BARS * 16 + 3) * 15 / 130 * fps)).run()

# --- pasos esperados segun la cancion
want = []
for p in order:
    d = songs.pattern(songs.TECHNO["patterns"][p])
    for s in range(16):
        want.append((d[s], [d[32 + 48 * t + s] for t in range(3)], [d[48 + 48 * t + s] >> 4 for t in range(3)],
                     [d[48 + 48 * t + s] & 7 for t in range(3)]))
k = [(c, v) for c, r, v in n.log if r == 0x4C and v]
t0 = k[0][0]
first = next(i for i, w in enumerate(want) if w[0] or any(x > 1 for x in w[1]))
step = 15 / 130 * HZ
idx = np.array([(c - t0) / step for c, v in k])
hit = np.round(idx).astype(int)
bpm = 130 / np.polyfit(hit, idx, 1)[0]
jit = np.abs(idx - np.polyval(np.polyfit(hit, idx, 1), hit)).max() * step / HZ * 1000
assert abs(bpm - 130) < 0.3 and jit < 3, (bpm, jit)
print(f"ok tempo {bpm:.2f} BPM, desvio maximo {jit:.1f} ms ({REGION})")

# --- cada paso dispara lo que dice la cancion
got = {}
for (c, v), h in zip(k, hit):
    got[h] = got.get(h, 0) | v
for i, (dr, notes, fx, _) in enumerate(want[first:]):
    v = got.get(i, 0)
    mel = [bool(v >> t & 1) for t in range(3)]
    exp = [x > 1 and f != 2 for x, f in zip(notes, fx)]
    if 5 not in fx:                                           # la probabilidad puede callar una nota
        assert mel == exp, (i, mel, exp, notes, fx)
    hats = bool(dr & 12)
    others = min(3, bin(dr & 0b11110010).count("1"))
    assert bool(v & 8) == bool(dr & 1) and bool(v & 32) == hats and bin(v & 0xD0).count("1") == others, (i, f"{v:08b}", f"{dr:08b}")
print("ok bateria y notas en cada paso")

# --- tono de las notas y nivel
end = n.log[-1][0]
mix, voices, kons = dsp.render(n.log, n.mem["ram"], t0 - 2000, end, HZ)
worst = notes_ok = 0
for t, v, src, p in kons:
    if v < 3 and p:
        i = int(round((t / dsp.FS - 2000 / HZ) * HZ / step)) + first
        vib = (kits.CHIP_INST if kit == 2 else kits.PC_INST)[want[i][3][v]][11] if i < len(want) else 1
        if not vib and want[i][2][v] in (0, 6):              # sin efectos de tono ni vibrato
            f = p * 32000 / 4096 / kits.ZONES[src // 8 % 3]
            f0 = 440 * 2 ** ((want[i][1][v] - 2 + (24 if v == 0 else 36) - 69) / 12)
            notes_ok += 1
            worst = max(worst, abs(1200 * np.log2(f / f0)))
assert notes_ok and worst < 5, (notes_ok, worst)
peak, rms = np.abs(mix).max(), np.sqrt((mix ** 2).mean())
print(f"ok afinacion de {notes_ok} notas, desvio maximo {worst:.1f} cents")
print(f"kit {kits.KITS[kit]}: pico {peak:.2f}, medio {20 * np.log10(rms):.1f} dB, voces", [round(float(np.sqrt((x ** 2).mean())), 3) for x in voices])
if len(sys.argv) > 3:
    with wave.open(sys.argv[3], "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(32000)
        w.writeframes((np.clip(mix.T, -1, 1) * 32767).astype("<i2").tobytes())
assert peak < 1, "la mezcla satura"
print("ok sin saturar")
