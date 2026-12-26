"""Canciones demo. Mismo formato de texto que Bottle Beats NES.

Baterias: 'x' = paso, 'X' = paso con acento.
Melodia: 16 celdas separadas por espacios:
    .            vacio          =            nota OFF
    C3:1         nota:instrumento             C3:1/A37   con efecto (letra + 2 hex)
"""
import re

LANES = ["KICK", "SNAR", "HATC", "HATO", "CLAP", "TOM", "PERC", "CRSH"]
FX = "-ASVRPDNC"
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Bateria, estructura y riff (C3 . D#2 . C3 C3 D#3 D#3) de "Demo - Techno" de Bottle Beats mini
T_RIFF = "C3:1/D00 . D#2:1/D01 . C3:1/D02 C3:1/D01 D#3:1/D02 D#3:1/D00 "
T_RIFF2 = "C3:1/D02 . D#2:1/D02 . C3:1/D01 C3:1/D03 D#3:1/D01 D#3:1/D03 "
T_BASS = ". . C1:0 . . . C1:0 . . . C1:0 . . . C1:0 D#1:0"
T_STAB = ". . . C4:2/A37 . . C4:2/A37 . . . . D#4:2/A47 . . . ."
TECHNO = dict(name="TECHNO", bpm=130, swing=0, kit=0, patterns=[
    dict(KICK="X...X...X...X...", HATC="..x...x...x...x.", PERC="............x...", SYN1=T_RIFF * 2),
    dict(KICK="X...X...X...X...", CLAP="....X.......X...", HATO="..x...x...x...x.", HATC="xx.x.x..x..x.x.x",
         PERC="...x......x.....", SNAR=".............x.x", BASS=T_BASS, SYN1=T_RIFF * 2),
    dict(KICK="X...X...X...X.x.", CLAP="....X.......X...", HATO="..x...x...x...x.", HATC="xx.x.x..x..x.x.x",
         PERC="x..x..x...x..x..", SNAR=".............x.x", BASS=T_BASS, SYN1=T_RIFF2 * 2, SYN2=T_STAB),
    dict(CRSH="X...............", CLAP="....X.......X...", HATC="xxxxxxxxxxxxxxxx", SNAR="........xxxxXXXX", TOM="..............xX",
         BASS="C1:0 . . . . . . . = . . . . . . .", SYN1=T_RIFF2 * 2,
         SYN2="C4:3 D#4:3 G4:3 C5:3 D#4:3 G4:3 C5:3 D#5:3 C4:3 D#4:3 G4:3 C5:3 D#4:3 G4:3 C5:3 D#5:3"),
    dict(CLAP="....x.......x...", PERC="x.x.x.x.x.x.x.x.", HATC="..x...x...x...x.",
         BASS="C1:0 . . . . . . . G#1:0/S10 . . . . . A#1:0/S10 .",
         SYN1="C4:4 . . . . . . . G#3:4 . . . . . A#3:4 .",
         SYN2="C4:3/N05 . C4:3/P08 . C4:3/N05 . . C4:3/N06 . C4:3/N05 . C4:3/P08 C4:3/N05 . C4:3/N07 ."),
    dict(KICK="X...X...X...X...", CRSH="X...............", CLAP="....X.......X...", HATO="..X...X...X...X.",
         HATC="xxxxxxxxxxxxxxxx", PERC="...x..x...x..x..", SNAR=".......x.....x.x",
         BASS=". C1:0 C1:0 C1:0 . C1:0 C1:0 C1:0 . G#1:0 G#1:0 G#1:0 . A#1:0 A#1:0 D#1:0",
         SYN1=T_RIFF2 * 2, SYN2="C4:2/A37 . . C4:2/A37 . . C4:2/A37 . G#3:2/A47 . . G#3:2/A47 . A#3:2/A47 . ."),
    ], order=[1, 1, 1, 1, 2, 2, 2, 4, 2, 2, 3, 3, 3, 3, 3, 4, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 3, 3, 2, 2, 1, 1])
SONGS = [TECHNO]


def cells(text, track):
    toks = text.split()
    assert len(toks) == 16, (len(toks), text)
    n, i, p = [0] * 16, [0] * 16, [0] * 16
    for s, t in enumerate(toks):
        if t == ".":
            continue
        if t == "=":
            n[s] = 1
            continue
        m = re.fullmatch(r"([A-G]#?)(\d):(\d)(?:/(\w)(\w\w))?", t)
        assert m, t
        idx = NOTES.index(m.group(1)) + 12 * (int(m.group(2)) - (1 if track == 0 else 2))
        assert 0 <= idx < 60, t
        n[s] = idx + 2
        i[s] = int(m.group(3)) | (FX.index(m.group(4)) if m.group(4) else 0) << 4
        p[s] = int(m.group(5), 16) if m.group(5) else 0
    return n + i + p


def pattern(d):
    hit, acc = [0] * 16, [0] * 16
    for b, lane in enumerate(LANES):
        row = d.get(lane, "." * 16)
        assert len(row) == 16, row
        for s, c in enumerate(row):
            hit[s] |= (c in "xX") << b
            acc[s] |= (c == "X") << b
    out = hit + acc
    for t, k in enumerate(("BASS", "SYN1", "SYN2")):
        out += cells(d.get(k, ". " * 16), t)
    return out + [0] * (256 - len(out))


def image(s):
    """512 bytes de cabecera y 256 por patron, igual que en la RAM con bateria (ver src/main.s)."""
    order = [o - 1 for o in s["order"]]
    head = list(b"BBS1") + [s["bpm"], s["swing"], len(order), s["kit"]] + list(s["name"].encode().ljust(8)[:8]) + [0] * 16
    head += [16] * 32 + [0] * 64 + order + [0] * (128 - len(order)) + [0] * 256
    assert len(head) == 512, len(head)
    return bytes(head + sum((pattern(p) for p in s["patterns"]), []))
