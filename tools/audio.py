"""Arma la imagen de memoria del SPC700: motor, tablas y samples."""
import math
import os

import asm
import kits

ROOT = kits.ROOT
ORG, DIR, SAMPLES, ECHO = 0x0200, 0x0E00, 0x0FF0, 0xD000


# filtro del eco: suave (el de siempre), calido, oscuro y brillante. Suman 128 o menos, para que la repeticion no crezca
FIRS = [[12, 33, 43, 43, 19, -2, -13, -7], [6, 14, 24, 30, 26, 16, 8, 3], [16, 16, 16, 16, 16, 16, 16, 15], [112, 14, -8, 4, -2, 0, 0, 0]]


def rows(d):
    d = list(d)
    return "".join("  .byte " + ",".join(str(v & 255) for v in d[i:i + 24]) + "\n" for i in range(0, len(d), 24))


def build():
    blob, dirs, kit = kits.build(SAMPLES)
    assert len(dirs) <= SAMPLES - DIR and len(kit) == 192
    assert SAMPLES + len(blob) <= ECHO, f"los samples se pasan {SAMPLES + len(blob) - ECHO} bytes"
    # tono de cada semitono desde C1 para ondas de 128 muestras; las otras zonas duplican o dividen
    pt = [min(32767, round(32.7031957 * 2 ** (n / 12) * 128 * 4096 / 32000)) for n in range(96)]
    at = lambda fam, lv: fam * 24 + 16 + lv                     # ondas de 64 muestras
    waves = [0, at(kits.TRI, 7), at(kits.TRI, 0), at(kits.SQR, 7), at(kits.SAW, 7), at(kits.PUL, 0), at(kits.SAW, 3), 121]
    synth = "dwav:\n" + rows(waves) + "dnsr:\n" + rows([120, 121, 122, waves[3]])
    synth += "dmt:\n" + rows(round(256 * math.exp(-2 / (3 * 1.38 ** i))) for i in range(16))
    synth += "firs:\n" + "".join(rows(f) for f in FIRS)
    a = asm.SPC700(ORG, DIR - ORG, 0x00, dict(DIR=DIR))
    a.load(os.path.join(ROOT, "src", "driver.s"))
    a.text(synth + "KITS:\n" + rows(kit) + "DPAR:\n" + rows([0] * 64) + "PTL:\n" + rows(p & 255 for p in pt) + "PTH:\n" + rows(p >> 8 for p in pt), "tablas")
    a.assemble()
    assert a.pc["ram"] <= 0xE0, hex(a.pc["ram"])
    code = bytes(a.out[:a.pc["code"] - ORG])
    print(f"motor: {len(code)} de {DIR - ORG} bytes; samples hasta ${SAMPLES + len(blob):04X}")
    return [(ORG, code), (DIR, dirs), (SAMPLES, blob)], a.sym


if __name__ == "__main__":
    build()
