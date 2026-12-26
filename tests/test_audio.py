"""Carga una demo desde el menu y mide tempo, notas, bateria y nivel de la salida.
Uso: python tests/test_audio.py DEMO [KIT|-] [salida.wav] [compases]   DEMO 0-7; KIT 0 = 909, 1 = 808, 2 = CHIP, 3 a 10 = SYN con cada banco.
Toca una vez cada patron de la demo."""
import os
import sys
import wave

import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")]
import drums
import dsp
import kits
import songs
from snes import REGION, SYM, Snes

demo = int(sys.argv[1]) if len(sys.argv) > 1 else 0
song = songs.SONGS[demo]
kit = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "-" else song["kit"] + list(drums.BANKS).index(song["drums"]) * (song["kit"] == 3)
bank_syn, kit = max(0, kit - 3), min(kit, 3)
HZ, S = 2048000, SYM["SONG"]
order = list(range(len(song["patterns"])))
if len(sys.argv) > 4:
    order = [x - 1 for x in song["order"]][:int(sys.argv[4])]
fps = 60.1 if REGION == "Ntsc" else 50.0
bpm, sw = song["bpm"], song["swing"]

n = Snes(dsp=True).press("S+L", "S+L").press(*"D" * demo).press("A", "A").wait(20).press("S+R", "S+R")
for _ in range((kit - song["kit"]) % 4):
    n.press("S+r")
if kit == 3:
    n.press("S+R", "S+R", "l")
    for _ in range((bank_syn - list(drums.BANKS).index(song["drums"])) % 8):
        n.press("R").wait(3)
    n.press("S+L", "S+L").wait(70)
n.poke(S + 128, order).poke(S + 6, [len(order)]).wait(5).read("ram", 0, 65536, True).press("T")
n.wait(int((len(order) * 16 + 2) * 15 / bpm * fps)).run()

want = []                                                     # pasos esperados segun la cancion
for p in order:
    d = songs.pattern(song["patterns"][p])
    for s in range(16):
        want.append((d[s], *[[d[32 + 16 * k + 48 * t + s] for t in range(3)] for k in range(2)]))
step = 15 / bpm * HZ
grid = np.array([(i + (sw / 32 if i % 2 else 0)) * step for i in range(len(want) + 4)])
k = [(c, v) for c, r, v in n.log if r == 0x4C and v]
first = next(i for i, w in enumerate(want) if w[0] or any(x > 1 for x in w[1]))
if kit == 3:                                                  # los sonidos que se oyen al elegir el banco no cuentan
    k = k[max([i + 1 for i in range(min(40, len(k) - 1)) if k[i + 1][0] - k[i][0] > HZ] or [0]):]
t0 = k[0][0] - grid[first]
near = lambda c: int(np.abs(grid - (c - t0)).argmin())
retrig = any(i >> 4 == 4 for w in want for i in w[2])
pairs = [(near(c), c - t0) for c, v in k if v & 0xF8]          # el tempo se mide con la bateria
if kit == 3:                                                  # sin los golpes extra de BURST
    pairs = [(i, c) for i, c in pairs if abs(grid[i] - c) < .0055 * HZ]
h, c = np.array(pairs).T
slope, base = np.polyfit(grid[h.astype(int)], c, 1)
jit = np.abs(c - base - slope * grid[h.astype(int)]).max() / HZ * 1000
assert abs(bpm / slope - bpm) < 0.3 and jit < (6 if kit == 3 else 3.2), (bpm / slope, jit)
print(f"ok {song['name']}: {bpm / slope:.2f} BPM, swing {sw}, desvio maximo {jit:.1f} ms ({REGION})")

got = {}
for c, v in k:
    i = near(c)
    if abs(grid[i] - (c - t0)) < (.007 * HZ if kit == 3 else step * .06):
        got[i] = got.get(i, 0) | v
    else:
        assert retrig and not v & 0xF8 or kit == 3 and v & 0xF8 and (retrig or not v & 7), ("disparo fuera de lugar", i, v)
act, fxs = [False] * 3, [0] * 3
for i, (dr, notes, ins) in enumerate(want):
    v = got.get(i, 0)
    for t in range(3):
        fx = ins[t] >> 4
        exp = notes[t] > 1 and not (fx == 2 and act[t])
        if notes[t]:
            act[t], fxs[t] = notes[t] > 1, fx
        if fxs[t] != 4 and fx != 5:                           # repeticion y probabilidad
            assert bool(v >> t & 1) == exp, (i, t, notes, ins, v)
    if kit == 3:                                              # cada golpe suena; las voces dependen del preset
        assert bool(v & 8) >= bool(dr & 1) and bool(v & 0xF8) == bool(dr), (i, f"{v:08b}", f"{dr:08b}")
        continue
    others = min(3, bin(dr & 0b11110010).count("1"))
    assert bool(v & 8) == bool(dr & 1) and bool(v & 32) == bool(dr & 12) and bin(v & 0xD0).count("1") == others, (i, f"{v:08b}", f"{dr:08b}")
print("ok bateria y notas en cada paso")

end = n.log[-1][0]
mix, voices, kons = dsp.render(n.log, n.mem["ram"], k[0][0] - 2000, end, HZ)
bank = songs.image(song)[256 + (64 if kit == 2 else 0):]
worst = count = 0
for t, v, src, p in kons:
    i = near(t * HZ / dsp.FS - 2000 + k[0][0])
    if v < 3 and p and i < len(want) and want[i][1][v] > 1:
        ins = want[i][2][v]
        if not bank[(ins & 7) * 8 + 7] >> 4 and ins >> 4 in (0, 6):   # sin vibrato ni efectos de tono
            f = p * 32000 / 4096 / kits.ZONES[src // 8 % 3]
            f0 = 440 * 2 ** ((want[i][1][v] - 2 + (24 if v == 0 else 36) - 69) / 12)
            worst, count = max(worst, abs(1200 * np.log2(f / f0))), count + 1
assert count and worst < 6, (count, worst)
peak, rms = np.abs(mix).max(), np.sqrt((mix ** 2).mean())
print(f"ok afinacion de {count} notas, desvio maximo {worst:.1f} cents")
print(f"nivel {(kits.KITS + ['SYN ' + list(drums.BANKS)[bank_syn]])[kit]}: pico {peak:.2f}, medio {20 * np.log10(rms):.1f} dB, voces", [round(float(np.sqrt((x ** 2).mean())), 3) for x in voices])
if len(sys.argv) > 3 and sys.argv[3] != "-":
    with wave.open(sys.argv[3], "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(32000)
        w.writeframes((np.clip(mix.T, -1, 1) * 32767).astype("<i2").tobytes())
assert peak < 1, "la mezcla satura"
print("ok sin saturar")
