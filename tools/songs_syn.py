"""Las 10 demos del sinte de percusion: todas con el kit SYN, un banco y un preset de la caja de FX.

m(instrumento, notas) escribe una fila melodica: 16 celdas, '.' vacio, '=' nota OFF, nota/efecto.
"""
DRY, ROOM, HALL, PLATE = (0, 0, 1, 0), (6, 7, 1, 1), (8, 12, 5, 2), (7, 11, 2, 3)
SPRING, SLAP, ECHO, DUB = (7, 13, 1, 3), (9, 2, 6, 0), (6, 9, 6, 0), (10, 14, 6, 2)


def m(i, text, fx=""):
    out = []
    for t in text.split():
        if t not in ".=":
            n, _, f = t.partition("/")
            t = f"{n}:{i}" + (f"/{f or fx}" if f or fx else "")
        out.append(t)
    assert len(out) == 16, (len(out), text)
    return " ".join(out)


def song(title, name, bpm, bank, fx, pc, patterns, order, swing=0, **k):
    return title, dict(name=name, bpm=bpm, swing=swing, kit=3, drums=bank, echo=fx, pc=pc, patterns=patterns, order=order, **k)


# ---------------------------------------------------------------- Trap, medio tiempo (Do menor)
G1 = dict(KICK="X.....x...X..x..", CLAP="........X.......", HATC="x.x.x.xxx.x.xxxx")
G2 = dict(KICK="X..x......X..x..", CLAP="........X......x", HATC="xxx.x.x.x.xxxx.x", HATO="......x.........")
TRAP = song("GLASS TRAP", "GLASTRAP", 140, "DEEP", HALL, "SUB BELL PLUCK PAD LEAD KEYS SINE HIT", [
    dict(HATC="x...x...x...x.x.", SYN1=m(1, "C5 . . D#5 . . G5 . . F5 . D#5 . D5 . ."), SYN2=m(3, "C3 . . . . . . . . . . . . . . .", "A37")),
    dict(HATC="x...x...x.x.xxxx", CLAP="............x.xX", SYN1=m(1, "C5 . . D#5 . . G#5 . . G5 . D#5 . F5 . ."), SYN2=m(3, "G#2 . . . . . . . G2 . . . . . . .", "A47")),
    dict(G1, BASS=m(0, "C1 . . . . . C1 . . . D#1 . . D#1/S20 . ."), SYN1=m(1, "C5 . . D#5 . . G5 . . F5 . D#5 . D5 . ."), SYN2=m(2, ". . C4 . . . C4 . . . . . D#4 . . .", "A37")),
    dict(G2, BASS=m(0, "G#1 . . G#1 . . . . . . G1 . . G1 F1/S20 ."), SYN1=m(1, "C5 . . D#5 . . G#5 . . G5 . D#5 . F5 . ."), SYN2=m(2, ". . G#3 . . . G#3 . . . . . G3 . . .", "A47")),
    dict(G1, PERC="....x......x..x.", BASS=m(0, "C1 . . . . . C1 . . . D#1 . . D#1/S20 . ."), SYN1=m(4, "G4 . . . D#4 . F4 . G4 . . . C5/V34 . . ."), SYN2=m(1, ". . G5 . . . . . . . D#5 . . . C5 .")),
    dict(G2, PERC="..x....x....x...", TOM="..............xX", BASS=m(0, "G#1 . . G#1 . . . . . . G1 . . G1 F1/S20 ."), SYN1=m(4, "D#5 . . D5 . . C5 . G4 . . . B4/V34 . . ."), SYN2=m(1, ". . D#5 . . . . . . . D5 . . . B4 .")),
], [1, 2, 3, 4, 3, 4, 5, 6, 5, 6, 1, 2, 3, 4, 5, 6, 5, 6, 3, 4, 1, 2])

# ---------------------------------------------------------------- Dub (La menor)
U1 = dict(KICK="........X.......", SNAR="........x.......", HATC="..x...x...x...x.")
UB = m(0, "A1 . . A1 . . C1 . . . E1 . D1 . C1 .")
UB2 = m(0, "F1 . . F1 . . A1 . G1 . . G1 . . E1 .")
UK, UK2 = m(1, ". . . . A3 . . . . . . . A3 . . .", "A37"), m(1, ". . . . F3 . . . . . . . G3 . . .", "A47")
DUBW = song("DUB CELLAR", "DUBCELAR", 142, "ANALOG", DUB, "SUB STAB ORGAN PLUCK LEAD KEYS SINE HIT", [
    dict(HATC="..x...x...x...x.", BASS=UB),
    dict(U1, BASS=UB, SYN1=UK),
    dict(U1, PERC="...x.......x....", BASS=UB2, SYN1=UK2),
    dict(U1, HATO="..............x.", BASS=UB, SYN1=UK, SYN2=m(4, "E4 . . G4 . . A4/V34 . . . . . G4 . E4 .")),
    dict(U1, TOM="............x.xX", BASS=UB2, SYN1=UK2, SYN2=m(4, "C5 . . A4 . . F4 . B4/V34 . . . G4 . D4 .")),
    dict(SNAR="X...............", PERC="......x.....x...", CRSH="X...............", BASS=UB, SYN2=m(2, "A3 . . . . . . . . . E4 . . . . .", "A37")),
], [1, 1, 2, 2, 3, 2, 4, 5, 4, 5, 6, 6, 2, 3, 4, 5, 4, 5, 2, 3, 6, 1], mix=dict(BASS=14))

# ---------------------------------------------------------------- Synthwave (Fa# menor: F#m D A E)
def sw(a, b):
    return m(0, " ".join(f"{n} . {n} {n}" for n in (a, a, b, b)))


N1 = dict(KICK="X...X...X...X...", SNAR="....X.......X...", HATC="x.xxx.xxx.xxx.xx")
NA1 = m(1, "F#4 A4 C#5 A4 F#4 A4 C#5 F#5 D4 F#4 A4 F#4 D4 F#4 A4 D5")
NA2 = m(1, "A4 C#5 E5 C#5 A4 C#5 E5 A5 E4 G#4 B4 G#4 E4 G#4 B4 E5")
NEON = song("NEON BOTTLE", "NEONBOTL", 106, "PUNCH", PLATE, "BASS PLUCK SWELL LEAD SYNC PAD BELL HIT", [
    dict(BASS=sw("F#1", "D1"), SYN2=m(2, "F#3 . . . . . . . D3/A47 . . . . . . .", "A37")),
    dict(BASS=sw("A1", "E1"), SYN2=m(2, "A3 . . . . . . . E3 . . . . . . .", "A47")),
    dict(N1, BASS=sw("F#1", "D1"), SYN1=NA1, SYN2=m(2, "F#3 . . . . . . . D3/A47 . . . . . . .", "A37")),
    dict(N1, TOM=".............xxX", BASS=sw("A1", "E1"), SYN1=NA2, SYN2=m(2, "A3 . . . . . . . E3 . . . . . . .", "A47")),
    dict(N1, HATO="..x...x...x...x.", BASS=sw("F#1", "D1"), SYN1=m(3, "C#5 . . . A4 . B4 . C#5 . . D5 . . C#5 ."), SYN2=NA1),
    dict(N1, HATO="..x...x...x...x.", TOM="............x.xX", BASS=sw("A1", "E1"), SYN1=m(3, "E5 . . . C#5 . A4 . B4/V34 . . . . . G#4 ."), SYN2=NA2),
], [1, 2, 1, 2, 3, 4, 3, 4, 5, 6, 5, 6, 1, 2, 3, 4, 5, 6, 5, 6, 3, 4, 1, 2], mix=dict(BASS=13, SYN1=13, SYN2=13))

# ---------------------------------------------------------------- Electro (Re menor)
R1 = dict(KICK="X.....X...X.....", SNAR="....X.......X...", HATC="x.x.xxx.x.x.xxxx")
R2 = dict(KICK="X..X..X...X..X..", SNAR="....X.......X..x", HATC="xxxxx.x.xxxxx.x.", HATO="......x.......x.")
RB = m(0, "D1 . D2 D1 . D1 D2 . D1 . F1 . D2 . C1 .")
RB2 = m(0, "A#1 . A#1 A#1 . F1 A#1 . C1 . C2 C1 . G1 C2 .")
ROBOT = song("ROBOT BAR", "ROBOTBAR", 126, "ELECTRO", SLAP, "ROUND SYNC PLUCK STAB LEAD PAD BELL HIT", [
    dict(R1, SYN1=m(2, "D4 . . D4 . . F4 . D4 . . C4 . . A3 .")),
    dict(R1, BASS=RB, SYN1=m(2, "D4 . . D4 . . F4 . D4 . . C4 . . A3 .")),
    dict(R2, BASS=RB, PERC="..x..x.x..x..x..", SYN1=m(1, "D4 . . . A4 . . G4 . F4 . . D4 . F4 ."), SYN2=m(3, ". . . . D4 . . . . . . . D4 . D4 .", "A37")),
    dict(R2, BASS=RB2, CLAP="....x.......x...", SYN1=m(1, "F4 . . . D5 . . C5 . A#4 . . G4 . E4 ."), SYN2=m(3, ". . . . A#3 . . . . . . . C4 . C4 .", "A47")),
    dict(KICK="X...............", CLAP="....x..x....x.xx", PERC="x.x.x.x.x.x.xxxx", BASS=m(0, "D1 . . . . . . . . . . . . . . ."), SYN1=m(1, "D5/R04 . . . F5/R04 . . . A5/R03 . . . D6/R02 . . .")),
    dict(R2, BASS=RB, TOM="..x.....x..x....", SYN1=m(4, "A4 . D5 . . F5 . E5 . D5 . C5 . A4 . ."), SYN2=m(2, "D4 F4 A4 D5 D4 F4 A4 D5 D4 F4 A4 D5 D4 F4 A4 D5")),
    dict(R2, BASS=RB2, TOM="............x.xX", SYN1=m(4, "A#4 . D5 . . F5 . D5 . E5 . G5 . E5 . ."), SYN2=m(2, "A#3 D4 F4 A#4 A#3 D4 F4 A#4 C4 E4 G4 C5 C4 E4 G4 C5")),
], [1, 1, 2, 2, 3, 3, 4, 3, 5, 6, 7, 6, 7, 5, 3, 4, 3, 4, 5, 6, 7, 6, 7, 2, 1])

# ---------------------------------------------------------------- Reggaeton (Si menor: Bm G D A)
P1 = dict(KICK="X...X...X...X...", SNAR="...X..X....X..X.", HATC="x.x.x.x.x.x.x.x.")
PB1, PB2 = m(0, "B1 . . B1 . . B1 . G1 . . G1 . . G1 ."), m(0, "D1 . . D1 . . D1 . A1 . . A1 . . A1 .")
PC1 = m(2, ". . B3/A37 . . . B3/A37 . . . G3 . . . G3 .", "A47")
PC2 = m(2, ". . D4 . . . D4 . . . A3 . . . A3 .", "A47")
PERREO = song("PERREO GLASS", "PERREO", 94, "LATIN", ROOM, "ROUND PLUCK KEYS LEAD BELL SOFT ORGAN HIT", [
    dict(HATC="x.x.x.x.x.x.x.x.", SYN1=m(1, "F#4 . . D4 . . F#4 . G4 . . D4 . . B3 .")),
    dict(P1, BASS=PB1, SYN1=m(1, "F#4 . . D4 . . F#4 . G4 . . D4 . . B3 .")),
    dict(P1, BASS=PB2, SYN1=m(1, "F#4 . . D4 . . A4 . G4 . . E4 . . C#4 ."), PERC="..............xx"),
    dict(P1, PERC="..x..x....x..x..", BASS=PB1, SYN1=m(3, "B4 . . F#4 . B4 . D5 . . B4 . G4 . . ."), SYN2=PC1),
    dict(P1, PERC="..x..x....x.xxxx", BASS=PB2, SYN1=m(3, "A4 . . F#4 . A4 . D5 . . C#5 . A4/V34 . . ."), SYN2=PC2),
    dict(SNAR="...x..x....x..x.", TOM="............x.xX", BASS=PB1, SYN1=m(4, "D5 . F#5 . . D5 . . D5 . G5 . . F#5 . ."), SYN2=PC1),
], [1, 1, 2, 3, 2, 3, 4, 5, 4, 5, 6, 6, 4, 5, 4, 5, 2, 3, 6, 1])

# ---------------------------------------------------------------- Candombe (Mi menor). Madera 3-2, chico, repique y piano
K1 = dict(CLAP="X..X..X...X.X...", PERC=".Xxx.Xxx.Xxx.Xxx")
K2 = dict(K1, KICK="X..x..X.....X...")
K3 = dict(K2, TOM="X.xx..X.X.xx..x.")
KB1, KB2 = m(0, "E1 . . E1 . . B1 . . . E1 . G1 . . ."), m(0, "C1 . . C1 . . G1 . . . B1 . D1 . D#1 .")
KO1 = m(1, ". . . E3 . . E3 . . . E3 . E3 . . .", "A37")
KO2 = m(1, ". . . C3 . . C3 . . . B2 . B2 . . .", "A47")
CANDOMBE = song("CANDOMBE BEAT", "CANDOMBE", 112, "LATIN", ROOM, "ROUND ORGAN LEAD KEYS PLUCK BELL SOFT HIT", [
    dict(CLAP="X..X..X...X.X..."),
    K1,
    K3,
    dict(K3, BASS=KB1, SYN2=KO1),
    dict(K3, TOM="X.xx.xX.X.xxXxX.", BASS=KB2, SYN2=KO2),
    dict(K3, BASS=KB1, SYN1=m(2, "B4 . . G4 . . E4 . . F#4 G4 . B4 . . ."), SYN2=KO1, HATC="..x...x...x...x."),
    dict(K3, TOM="X.xx.xX.X.xxXxX.", BASS=KB2, SYN1=m(2, "C5 . . B4 . . G4 . . A4 F#4 . D#4/V34 . . ."), SYN2=KO2, HATC="..x...x...x...x."),
    dict(K1, TOM="XxX.XxX.X.X.xXXX", KICK="X.....X.....X..."),
], [1, 2, 3, 3, 4, 5, 4, 5, 6, 7, 6, 7, 8, 3, 4, 5, 6, 7, 6, 7, 8, 8, 2, 1], swing=1, mix=dict(KICK=13, TOM=13, CLAP=13, BASS=13))

# ---------------------------------------------------------------- Trance (La menor: Am F C G)
S1 = dict(KICK="X...X...X...X...", HATO="..X...X...X...X.", HATC="x.xxx.xxx.xxx.xx")


def off(a, b):
    return m(0, f". {a} {a} {a} . {a} {a} {a} . {b} {b} {b} . {b} {b} {b}")


def gate(a, fa, b, fb):
    return m(2, " ".join(f"{n}/A{f} . {n}/A{f} {n}/A{f}" for n, f in ((a, fa), (a, fa), (b, fb), (b, fb))))


SP1, SP2 = m(1, "A4 E4 C5 E4 A4 E4 C5 E5 F4 C4 A4 C4 F4 C4 A4 C5"), m(1, "G4 E4 C5 E4 G4 E4 C5 E5 G4 D4 B4 D4 G4 D4 B4 D5")
SKY = song("SKY BOTTLE", "SKYBOTTL", 138, "PUNCH", ECHO, "BASS PLUCK STAB LEAD PAD SYNC BELL HIT", [
    dict(KICK="X...X...X...X...", SYN1=SP1),
    dict(KICK="X...X...X...X...", HATO="..x...x...x...x.", BASS=off("A1", "F1"), SYN1=SP1),
    dict(KICK="X...X...X...X...", HATO="..x...x...x...x.", BASS=off("C1", "G1"), SYN1=SP2),
    dict(HATC="..x...x...x...x.", SYN1=m(3, "E5 . . . . . D5 . C5 . . . A4 . . ."), SYN2=m(4, "A3 . . . . . . . F3/A47 . . . . . . .", "A37")),
    dict(SNAR="x...x...x.x.xxXX", SYN1=m(3, "G5 . . . . . E5 . D5/V34 . . . . . B4 ."), SYN2=m(4, "C4 . . . . . . . G3 . . . . . . .", "A47")),
    dict(S1, CLAP="....X.......X...", BASS=off("A1", "F1"), SYN1=m(3, "E5 . . E5 . . D5 . C5 . . C5 . . A4 ."), SYN2=gate("A3", "37", "F3", "47")),
    dict(S1, CLAP="....X.......X...", BASS=off("C1", "G1"), SYN1=m(3, "G5 . . G5 . . E5 . D5 . . D5 . B4 D5 ."), SYN2=gate("C4", "47", "G3", "47")),
], [1, 1, 2, 3, 2, 3, 4, 5, 6, 7, 6, 7, 6, 7, 4, 5, 6, 7, 6, 7, 2, 3, 1], mix=dict(SYN2=13))

# ---------------------------------------------------------------- Industrial (Mi frigio)
I1 = dict(KICK="X..X..X.X..X..X.", SNAR="....X.......X...", HATC="x.x.x.x.x.x.x.x.")
IB, IB2 = m(0, "E1 E1 . E1 E1 . E1 . E1 E1 . E1 F1 . E1 ."), m(0, "E1 E1 . E1 E1 . G1 . F1 F1 . F1 D1 . D1 .")
FORGE = song("METAL FORGE", "METFORGE", 124, "METAL", SPRING, "REESE SYNC STAB HIT ACIDSAW PAD BELL SINE", [
    dict(KICK="X...X...X...X...", PERC="..x..x....x..x.."),
    dict(I1, PERC="..x..x....x..x..", BASS=IB),
    dict(I1, HATO="..............x.", BASS=IB2, SYN2=m(2, "E3 . . . . . E3 . . . . . F3 . . .", "A07")),
    dict(I1, PERC="x..x..x.x..x..x.", BASS=IB, SYN1=m(4, "E3/D00 . E3/D02 E4/D04 . E3/D03 . F3/D05 E3/D01 . E3/D03 E4/D06 . D4/D04 . F3/D07")),
    dict(I1, TOM="..........x.xxXX", BASS=IB2, SYN1=m(1, "E4 . . . B4/S10 . . . C5 . . . A#4/S10 . . ."), SYN2=m(2, "E3 . . . . . E3 . . . . . F3 . . .", "A07")),
    dict(CRSH="X...............", PERC="x...x...x.x.xxxx", BASS=m(0, "E1 . . . . . . . . . . . . . . ."), SYN1=m(3, "E4/R04 . . . F4/R04 . . . G4/R03 . . . A#4/R02 . . .")),
], [1, 1, 2, 2, 3, 3, 4, 4, 5, 4, 5, 6, 3, 4, 5, 4, 5, 6, 2, 2, 1], mix=dict(BASS=14))

# ---------------------------------------------------------------- Arcade (Do mayor: C Am F G)
def jump(a, b):
    up = lambda n: n[:-1] + str(int(n[-1]) + 1)
    return m(0, " ".join(f"{n} . {up(n)} ." for n in (a, a, b, b)))


J1 = dict(KICK="X...X...X...X...", SNAR="....X.......X...", HATC="..x...x...x...x.")
COIN = song("COIN RUSH", "COINRUSH", 160, "ARCADE", DRY, "ROUND LEAD PLUCK SOFT BELL KEYS ORGAN HIT", [
    dict(HATC="x.x.x.x.x.x.x.x.", SYN1=m(4, "C5 E5 G5 C6 . . . . A4 C5 E5 A5 . . . .")),
    dict(J1, BASS=jump("C1", "A1"), SYN1=m(1, "E5 . E5 G5 . E5 . C5 . . E5 . A4 . C5 ."), SYN2=m(2, "C4 . . C4 . . C4 . A3/A37 . . A3/A37 . . A3/A37 .", "A47")),
    dict(J1, BASS=jump("F1", "G1"), SYN1=m(1, "F5 . F5 A5 . F5 . D5 . . G5 . B4 . D5 ."), SYN2=m(2, "F3 . . F3 . . F3 . G3 . . G3 . . G3 .", "A47")),
    dict(J1, PERC="..x...x...x..x.x", BASS=jump("C1", "A1"), SYN1=m(1, "G5 . . E5 . . C5 . E5 . . C5 . . A4 ."), SYN2=m(3, "C4 E4 G4 C5 G4 E4 C4 E4 A3 C4 E4 A4 E4 C4 A3 C4")),
    dict(J1, TOM="............xxXX", BASS=jump("F1", "G1"), SYN1=m(1, "A5 . . F5 . . C5 . B4 . D5 . G5 . B5 ."), SYN2=m(3, "F3 A3 C4 F4 C4 A3 F3 A3 G3 B3 D4 G4 D4 B3 G3 B3")),
    dict(KICK="X.......X.......", PERC="x.x.x.x.x.x.x.x.", BASS=m(0, "A1 . . . A1 . . . F1 . . . G1 . . ."), SYN1=m(4, "A5 . E5 . C5 . E5 . F5 . C5 . G5 . D5 ."), SYN2=m(2, "A3/A37 . . . . . . . F3 . . . G3 . . .", "A47")),
], [1, 1, 2, 3, 2, 3, 4, 5, 4, 5, 6, 6, 2, 3, 4, 5, 4, 5, 6, 6, 1], mix=dict(BASS=13))

# ---------------------------------------------------------------- Espacial, tranquila (Mi menor / Do)
O1 = dict(KICK="X.........x.....", SNAR="........X.......", HATC="..x.x...x.x...x.")
OA1, OA2 = m(1, "E4 B4 G4 E5 B4 F#5 E5 B4 E4 B4 G4 E5 D5 B4 G4 F#4"), m(1, "C4 G4 E4 C5 G4 D5 C5 G4 D4 A4 F#4 D5 A4 E5 D5 A4")
ORBIT = song("ORBIT", "ORBIT", 96, "SPACE", HALL, "SINE BELL PAD SWELL LEAD SOFT PLUCK HIT", [
    dict(SYN1=OA1, SYN2=m(2, "E3 . . . . . . . . . . . . . . .", "A37")),
    dict(PERC="........x.......", SYN1=OA2, SYN2=m(2, "C3 . . . . . . . D3 . . . . . . .", "A47")),
    dict(O1, BASS=m(0, "E1 . . . . . E1 . . . B1 . . . . ."), SYN1=OA1, SYN2=m(2, "E3 . . . . . . . . . . . . . . .", "A37")),
    dict(O1, PERC=".....x.......x..", BASS=m(0, "C1 . . . . . C1 . D1 . . . . . A1 ."), SYN1=OA2, SYN2=m(2, "C3 . . . . . . . D3 . . . . . . .", "A47")),
    dict(O1, HATO="............x...", BASS=m(0, "E1 . . . . . E1 . . . B1 . . . . ."), SYN1=m(4, "B4 . . . . . G4 . F#4 . . . E4/V34 . . ."), SYN2=m(5, "E4 G4 B4 . E4 G4 B4 . E4 G4 B4 . D4 G4 B4 .")),
    dict(O1, TOM="............x..x", BASS=m(0, "C1 . . . . . C1 . D1 . . . . . A1 ."), SYN1=m(4, "E5 . . . . . D5 . A4/V34 . . . . . F#4 ."), SYN2=m(5, "C4 E4 G4 . C4 E4 G4 . D4 F#4 A4 . D4 F#4 A4 .")),
], [1, 2, 1, 2, 3, 4, 3, 4, 5, 6, 5, 6, 1, 2, 3, 4, 5, 6, 5, 6, 3, 4, 1, 2])

LIST = [TRAP, DUBW, NEON, ROBOT, PERREO, CANDOMBE, SKY, FORGE, COIN, ORBIT]
SONGS = [s for _, s in LIST]
TITLES = [f"{t:<14} {s['bpm']:>3} SYN" for t, s in LIST]
