"""Ensamblador minimo del Super FX (GSU).

Usa los nombres oficiales: to/with/from Rn, add, lmult, plot... La instruccion que sigue a un salto se ejecuta siempre.
"""
import re

from asm import AsmError, Base, split

ONE = dict(stop=0x00, nop=0x01, cache=0x02, lsr=0x03, rol=0x04, loop=0x3C, plot=0x4C, swap=0x4D, color=0x4E, merge=0x70, sbk=0x90,
           sex=0x95, asr=0x96, ror=0x97, lob=0x9E, fmult=0x9F, hib=0xC0, getc=0xDF, getb=0xEF, rpix=0x13D4C, cmode=0x13D4E, div2=0x13D96,
           lmult=0x13D9F, ramb=0x13EDF, romb=0x13FDF, getbh=0x13DEF, getbl=0x13EEF, getbs=0x13FEF)
ONE["not"] = 0x4F
BR = dict(bra=5, bge=6, blt=7, bne=8, beq=9, bpl=10, bmi=11, bcc=12, bcs=13, bvc=14, bvs=15)
REG = {"to": 0x10, "with": 0x20, "from": 0xB0, "inc": 0xD0, "dec": 0xE0, "jmp": 0x90}
# operacion: (base, prefijo con registro, prefijo con inmediato)
ALU = {"add": (0x50, 0, 0x3E), "adc": (0x50, 0x3D, 0x3F), "sub": (0x60, 0, 0x3E), "sbc": (0x60, 0x3D, None), "cmp": (0x60, 0x3F, None),
       "and": (0x70, 0, 0x3E), "bic": (0x70, 0x3D, 0x3F), "mult": (0x80, 0, 0x3E), "umult": (0x80, 0x3D, 0x3F), "or": (0xC0, 0, 0x3E),
       "xor": (0xC0, 0x3D, 0x3F)}
MEM = dict(stw=(0, 0x30), stb=(0x3D, 0x30), ldw=(0, 0x40), ldb=(0x3D, 0x40))


class GSU(Base):
    def reg(self, a):
        m = re.fullmatch(r"\(?r(\d+)\)?", a.strip(), re.I)
        if not m or int(m.group(1)) > 15:
            raise AsmError(f"registro: {a}")
        return int(m.group(1))

    def instr(self, i, op, a):
        at, slot = self.pc["code"], getattr(self, "slot", False)
        self.code(i, op, a)
        if slot and self.pc["code"] - at != 1:                        # el resto se leeria desde el destino del salto
            raise AsmError(f"despues de un salto va una instruccion de un byte, no '{op}'")
        self.slot = op in BR or op in ("loop", "jmp") or op == "iwt" and a.lower().startswith("r15")

    def code(self, i, op, a):
        if op in ONE:
            c = ONE[op]
            return self.emit(*([c >> 8 & 255, c & 255] if c > 255 else [c]))
        if op in BR:
            return self.rel([BR[op]], self.ev(a))
        if op in REG:
            return self.emit(REG[op] + self.reg(a))
        if op in ALU:
            b, pr, pi = ALU[op]
            imm = a[0] == "#"
            p, n = (pi, self.ev(a[1:]) or 0) if imm else (pr, self.reg(a))
            if p is None or not 0 <= n <= 15:
                raise AsmError(f"{op} {a}")
            return self.emit(*([p] if p else []), b + n)
        if op in MEM:
            p, b = MEM[op]
            return self.emit(*([p] if p else []), b + self.reg(a))
        x, y = split(a)
        if op == "move":
            return self.emit(0x20 + self.reg(y), 0x10 + self.reg(x))
        if op == "ibt":
            return self.emit(0xA0 + self.reg(x), self.ev(y[1:]) or 0)
        if op in ("iwt", "lm"):
            v = self.ev(y[1:] if op == "iwt" else y.strip("()")) or 0
            return self.emit(*([0x3D] if op == "lm" else []), 0xF0 + self.reg(x), v, v >> 8)
        if op == "sm":
            v = self.ev(x.strip("()")) or 0
            return self.emit(0x3E, 0xF0 + self.reg(y), v, v >> 8)
        raise AsmError(f"no entiendo '{op}'")
