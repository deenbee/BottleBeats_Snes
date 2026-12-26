"""Arma la imagen de memoria del SPC700: motor, tablas y samples."""
import os

import asm
import kits

ROOT = kits.ROOT
ORG, DIR, SAMPLES, ECHO = 0x0200, 0x0E00, 0x0FE0, 0xD000


def rows(d):
    d = list(d)
    return "".join("  .byte " + ",".join(str(v & 255) for v in d[i:i + 24]) + "\n" for i in range(0, len(d), 24))


def build():
    blob, dirs, kit, inst = kits.build(SAMPLES)
    assert len(dirs) <= SAMPLES - DIR and len(kit) <= 256 and len(inst) <= 256
    assert SAMPLES + len(blob) <= ECHO, f"los samples se pasan {SAMPLES + len(blob) - ECHO} bytes"
    # tono de cada semitono desde C1 para ondas de 128 muestras; las otras zonas duplican o dividen
    pt = [min(32767, round(32.7031957 * 2 ** (n / 12) * 128 * 4096 / 32000)) for n in range(96)]
    a = asm.SPC700(ORG, DIR - ORG, 0x00, dict(DIR=DIR))
    a.load(os.path.join(ROOT, "src", "driver.s"))
    a.text("KITS:\n" + rows(kit) + "INST:\n" + rows(inst) + "PTL:\n" + rows(p & 255 for p in pt) + "PTH:\n" + rows(p >> 8 for p in pt), "tablas")
    a.assemble()
    assert a.pc["ram"] <= 0xE0, hex(a.pc["ram"])
    code = bytes(a.out[:a.pc["code"] - ORG])
    print(f"motor: {len(code)} de {DIR - ORG} bytes; samples hasta ${SAMPLES + len(blob):04X}")
    return [(ORG, code), (DIR, dirs), (SAMPLES, blob)], a.sym


if __name__ == "__main__":
    build()
