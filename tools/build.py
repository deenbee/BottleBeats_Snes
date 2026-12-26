"""Construye build/bottlebeats.sfc, o build/bottlebeats_fx.sfc con Super FX.   Uso: python tools/build.py [fx]"""
import os
import sys

import arena
import art
import asm
import audio
import gfx
import gsu
import songs

ROOT = audio.ROOT
BANKS = 32                                                    # 1 MB, LoROM


FX = "fx" in sys.argv[1:]
BASE = 0 if FX else 0x800000                                  # sin el chip, bancos rapidos: 3.58 MHz


def games(place, sym):
    """Graficos de los juegos: los guarda en el ROM y devuelve las tablas para el programa."""
    def put(n, d):
        a = place(d)
        sym.update({n: a, n + "_ADR": a & 0xFFFF, n + "_LEN": len(d)})

    t, m, p = art.bar()
    st, sp = art.shooter_sheet()
    rt, rp, meta = art.racer_sheet()
    hi, maps, road, data = art.circuits()
    for n, d in (("BAR_T", t), ("BAR_M", m), ("BAR_P", p), ("SH_T", st), ("SH_P", sp), ("RC_T", rt), ("RC_P", rp), ("M7_T", hi)):
        put(n, d)
    text = art.tables(meta, road) + "mtab:\n"
    mat = art.matrix()
    text += "".join(f"  .long {place(x)}\n" for x in mat)
    text += "tracks:\n"
    for m, d, s, g in zip(maps, data, art.skies(), ("day", "dusk", "night")):
        sky = s[0] + s[1] + s[2] + art.ground(g)
        text += f"  .long {place(m)}, {place(d['raw'])}, {place(sky)}\n  .word {len(s[0])}, 0\n"
    t, p, meta = arena.sheet()
    tex, tpal = arena.textures()
    for n, d in (("AR_T", t), ("AR_P", p), ("TEX", tex), ("AR_C", tpal)):
        put(n, d)
    for n, d in arena.raydata().items():
        put(n, d)
    if FX:
        tex, pal, tab = arena.fxdata()
        for n, d in (("TEXFX", tex), ("FXPL", pal), ("FXTB", tab)):
            put(n, d)
        g = gsu.GSU(0x8000, 0x2000, 0, dict(TEXFX_ADR=sym["TEXFX_ADR"], TEXFX_BANK=sym["TEXFX"] >> 16))
        g.load(os.path.join(ROOT, "src", "arena.gsu"))
        g.assemble()
        n = max(i for i, u in enumerate(g.used) if u) + 1
        sym["GSUP"] = place(bytes(n))                         # los saltos largos necesitan la direccion final
        g.org = org = sym["GSUP"] & 0xFFFF
        g.sym = dict(TEXFX_ADR=sym["TEXFX_ADR"], TEXFX_BANK=sym["TEXFX"] >> 16)
        g.assemble()
        sym["G_CLEAR"], sym["G_RAYS"] = g.sym["clear"], g.sym["rays"]
        sym["GSU_CODE"] = (org, bytes(g.out[:n]))
        print("programa del Super FX:", n, "bytes")
    text += arena.tables(meta) + "scal:\n" + "".join(f"  .long {a}\n" for a in arena.scalers(place, TP))
    text += "acol: .word " + ",".join(str((c >> 2) * 512 + (c & 3) * 2) for c in range(64)) + "\n"
    return text + "argrad: .byte " + ",".join(map(str, arena.gradient(48, 128, 4) if FX else arena.gradient())) + "\n"


TP = 0x8C                                                     # variable tp de main.s: la usan las columnas compiladas


def main():
    rom = bytearray(b"\xFF" * (BANKS * 0x8000))
    pos = 0x8000                                              # los datos van desde el banco 1

    def place(d):
        """Guarda d sin cruzar de banco y devuelve su direccion en la SNES."""
        nonlocal pos
        assert len(d) <= 0x8000
        if pos // 0x8000 != (pos + len(d) - 1) // 0x8000:
            pos = (pos // 0x8000 + 1) * 0x8000
        rom[pos:pos + len(d)] = d
        a = BASE | (pos // 0x8000) << 16 | 0x8000 | pos % 0x8000
        pos += len(d)
        return a

    parts, spc = audio.build()
    bg, ob, pal = gfx.build()
    demos = [songs.image(s) for s in songs.SONGS + [songs.EMPTY]]
    sym = dict(BASE=BASE, FX=int(FX), GFX_BG=place(bg), GFX_BG_LEN=len(bg), GFX_OB=place(ob), GFX_OB_LEN=len(ob), GFX_PAL=place(pal))
    text = gfx.lane_rows(songs.LANES + ["BASS", "SYN1", "SYN2"]) + f"NLOW = {len(gfx.NAMES)}\n" + "blocks:\n"
    for dest, d in parts:
        for i in range(0, len(d), 0x4000):
            p = d[i:i + 0x4000]
            text += f"  .long {place(p)}\n  .word {dest + i}, {len(p)}\n"
    text += f"  .long 0\n  .word {audio.ORG}, 0\nsteplen: .word " + ",".join(str(round(480000 / b)) for b in range(40, 251)) + "\n"
    text += "demos:\n" + "".join(f"  .long {place(d)}\n  .word {len(d)}\n" for d in demos)
    text += "t_demos:\n" + "".join(f'  .byte "{t}",0\n' for t in songs.TITLES)
    for k in ("GFX_BG", "GFX_OB", "GFX_PAL"):                 # la DMA usa la parte de 16 bits y el banco por separado
        sym[k + "_ADR"] = sym[k] & 0xFFFF
    text += games(place, sym)
    code = sym.pop("GSU_CODE", None)
    a = asm.A65816(0x8000, 0x7FC0, 0, sym)
    a.load(os.path.join(ROOT, "src", "main.s"))
    a.text(text, "tablas")
    a.assemble()
    assert a.sym["zpend"] <= 0x100, hex(a.sym["zpend"])
    assert a.sym["tp"] == TP, hex(a.sym["tp"])
    assert a.pc["ram"] <= 0x1E00, hex(a.pc["ram"])
    rom[:0x7FC0] = a.out
    vec = lambda n: a.sym[n].to_bytes(2, "little")
    irq = a.sym["nmi"].to_bytes(2, "little")
    head = b"BOTTLE BEATS SNES".ljust(21) + bytes([0x30, 0x02, 10, 5, 1, 0, 0, 0, 0, 0, 0])
    rom[0x7FC0:0x7FE0] = head
    rom[0x7FE0:0x8000] = b"\xFF" * 10 + vec("nmi") + b"\xFF" * 4 + b"\xFF" * 10 + irq + vec("start") + irq
    if FX:                                                    # GSU con RAM y bateria: 64 KB en la cabecera extendida
        b = (sym["GSUP"] & 0x7FFFFF) >> 16
        p = b * 0x8000 + code[0] - 0x8000
        rom[p:p + len(code[1])] = code[1]
        rom[0x7FB0:0x7FC0] = b"\0" * 13 + b"\x06\0\0"
        rom[0x7FD5:0x7FDB] = bytes([0x20, 0x15, 10, 0, 1, 0x33])
    c = (sum(rom) - sum(rom[0x7FDC:0x7FE0]) + 2 * 255) & 0xFFFF
    rom[0x7FDC:0x7FE0] = (c ^ 0xFFFF).to_bytes(2, "little") + c.to_bytes(2, "little")
    path = os.path.join(ROOT, "build", "bottlebeats_fx.sfc" if FX else "bottlebeats.sfc")
    open(path, "wb").write(rom)
    for name, s in (("symbols_fx.txt" if FX else "symbols.txt", a.sym), ("spc_symbols.txt", spc)):
        with open(os.path.join(ROOT, "build", name), "w", newline="\n") as f:
            f.writelines(f"{v:06X} {k}\n" for k, v in sorted(s.items(), key=lambda x: x[1]))
    assert len(rom) == BANKS * 0x8000, "ROM llena"
    print(f"programa: {sum(a.used)} de {0x7FC0} bytes; ROM usada: {pos // 1024} de {len(rom) // 1024} KB")
    return a


if __name__ == "__main__":
    main()
