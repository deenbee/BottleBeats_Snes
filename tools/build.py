"""Construye build/bottlebeats.sfc.   Uso: python tools/build.py"""
import os

import asm
import audio
import gfx
import songs

ROOT = audio.ROOT
BANKS = 8                                                     # 256 KB, LoROM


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
        a = (pos // 0x8000) << 16 | 0x8000 | pos % 0x8000
        pos += len(d)
        return a

    parts, spc = audio.build()
    bg, ob, pal = gfx.build()
    demos = [songs.image(s) for s in songs.SONGS + [songs.EMPTY]]
    sym = dict(GFX_BG=place(bg), GFX_BG_LEN=len(bg), GFX_OB=place(ob), GFX_OB_LEN=len(ob), GFX_PAL=place(pal))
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
    a = asm.A65816(0x8000, 0x7FC0, 0, sym)
    a.load(os.path.join(ROOT, "src", "main.s"))
    a.text(text, "tablas")
    a.assemble()
    assert a.pc["ram"] <= 0x100, hex(a.pc["ram"])
    rom[:0x7FC0] = a.out
    vec = lambda n: a.sym[n].to_bytes(2, "little")
    irq = a.sym["nmi"].to_bytes(2, "little")
    head = b"BOTTLE BEATS SNES".ljust(21) + bytes([0x20, 0x02, 8, 5, 1, 0, 0, 0, 0, 0, 0])
    rom[0x7FC0:0x7FE0] = head
    rom[0x7FE0:0x8000] = b"\xFF" * 10 + vec("nmi") + b"\xFF" * 4 + b"\xFF" * 10 + irq + vec("start") + irq
    c = (sum(rom) - sum(rom[0x7FDC:0x7FE0]) + 2 * 255) & 0xFFFF
    rom[0x7FDC:0x7FE0] = (c ^ 0xFFFF).to_bytes(2, "little") + c.to_bytes(2, "little")
    path = os.path.join(ROOT, "build", "bottlebeats.sfc")
    open(path, "wb").write(rom)
    for name, s in (("symbols.txt", a.sym), ("spc_symbols.txt", spc)):
        with open(os.path.join(ROOT, "build", name), "w", newline="\n") as f:
            f.writelines(f"{v:06X} {k}\n" for k, v in sorted(s.items(), key=lambda x: x[1]))
    print(f"programa: {sum(a.used)} de {0x7FC0} bytes; ROM usada: {pos // 1024} de {len(rom) // 1024} KB")
    return a


if __name__ == "__main__":
    main()
