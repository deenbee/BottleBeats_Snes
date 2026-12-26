"""Ensambladores minimos de 65816 y SPC700, sin dependencias.

Comun: etiquetas, @locales, NOMBRE = expr, .org, .align, .res, .byte, .word, .long, .include,
.ram / .code para reservar variables. '<' '>' '^' = byte bajo, alto y banco.
65816: rep/sep ajustan solos el ancho de los inmediatos; .a8 .a16 .i8 .i16 lo fijan a mano.
       f:dir fuerza direccion larga y a:dir absoluta. jeq/jne/... son saltos largos.
SPC700: sintaxis oficial (mov a,!dir+x). '!' marca direcciones absolutas.
"""
import os
import re


class AsmError(Exception):
    pass


def split(s):
    """Separa por comas fuera de comillas y parentesis."""
    out, cur, q, d = [], "", None, 0
    for c in s:
        if q:
            q = None if c == q else q
        elif c in "\"'":
            q = c
        elif c in "([":
            d += 1
        elif c in ")]":
            d -= 1
        elif c == "," and not d:
            out.append(cur.strip())
            cur = ""
            continue
        cur += c
    if cur.strip():
        out.append(cur.strip())
    return out


def strip(line):
    q = None
    for i, c in enumerate(line):
        if q:
            q = None if c == q else q
        elif c in "\"'":
            q = c
        elif c == ";":
            return line[:i]
    return line


class Base:
    def __init__(self, org, size, ram, syms=None):
        self.org, self.size, self.ram = org, size, ram
        self.lines, self.sym, self.choice = [], dict(syms or {}), {}

    def load(self, path):
        self.text(open(path, encoding="utf-8").read(), os.path.basename(path), os.path.dirname(path))

    def text(self, s, name, folder="."):
        for n, l in enumerate(s.split("\n"), 1):
            l = strip(l).strip()
            m = re.match(r'\.include\s+"(.+)"', l)
            if m:
                self.load(os.path.join(folder, m.group(1)))
            elif l:
                self.lines.append((f"{name}:{n}", l))

    def ev(self, e, strict=None):
        strict = self.final if strict is None else strict
        e = e.strip()
        if e[:1] in ("<", ">", "^"):
            v = self.ev(e[1:], strict)
            return v if v is None else v >> {"<": 0, ">": 8, "^": 16}[e[0]] & 255
        e = re.sub(r"'(.)'", lambda m: str(ord(m.group(1))), e)
        e = re.sub(r"\$([0-9A-Fa-f]+)", r"0x\1", e)
        e = re.sub(r"%([01]+)", r"0b\1", e)
        e = re.sub(r"@(\w+)", lambda m: f"{self.scope}__{m.group(1)}", e)
        try:
            return int(eval(e.replace("/", "//"), {"__builtins__": {}}, self.sym))
        except NameError as x:
            if strict:
                raise AsmError(str(x))
            return None

    def emit(self, *bs):
        if self.seg != "code":
            raise AsmError("codigo fuera de .code")
        if self.final:
            for i, b in enumerate(bs):
                a = self.pc["code"] + i - self.org
                if not 0 <= a < self.size or self.used[a]:
                    raise AsmError(f"solape o fuera de rango en ${a + self.org:X}")
                self.out[a], self.used[a] = (b or 0) & 255, 1
        self.pc["code"] += len(bs)

    def rel(self, op, t, extra=1):
        """Salto relativo: op ya emitido salvo el desplazamiento."""
        d = 0 if t is None else t - (self.pc["code"] + len(op) + extra)
        if self.final and not -128 <= d <= 127:
            raise AsmError(f"salto fuera de rango ({d})")
        self.emit(*op, d)

    def define(self, n, v):
        if self.final and self.sym.get(n) != v:
            raise AsmError(f"fase: {n} {self.sym.get(n)} -> {v}")
        if not self.final and n in self.sym:
            raise AsmError(f"duplicado: {n}")
        self.sym[n] = v

    def assemble(self):
        for self.final in (False, True):
            self.pc, self.seg, self.scope = dict(code=self.org, ram=self.ram), "code", ""
            self.out, self.used = bytearray(self.size), bytearray(self.size)
            self.begin()
            skip = []                                         # .if / .else / .endif
            for i, (where, l) in enumerate(self.lines):
                try:
                    k = l.split(None, 1)
                    if k[0] == ".if":
                        skip.append(not self.ev(k[1], True))
                        continue
                    if k[0] == ".else":
                        skip[-1] = not skip[-1]
                        continue
                    if k[0] == ".endif":
                        skip.pop()
                        continue
                    if any(skip):
                        continue
                    self.line(i, l)
                except (AsmError, KeyError, SyntaxError, TypeError, IndexError) as x:
                    raise SystemExit(f"{where}: {type(x).__name__} {x}\n    {l}")
        return self

    def begin(self):
        pass

    def line(self, i, l):
        m = re.match(r"(@?\w+)\s*:(?!\w)(.*)", l)
        if m:
            n = m.group(1)
            if n[0] == "@":
                n = f"{self.scope}__{n[1:]}"
            else:
                self.scope = n
            self.define(n, self.pc[self.seg])
            l = m.group(2).strip()
            if not l:
                return
        m = re.match(r"(\w+)\s*=\s*(.+)", l)
        if m:
            return self.define(m.group(1), self.ev(m.group(2), True))
        p = l.split(None, 1)
        op, arg = p[0].lower(), (p[1].strip() if len(p) > 1 else "")
        if op in (".ram", ".code"):
            self.seg = op[1:]
        elif op == ".res":
            n = self.ev(arg, True)
            if self.seg == "code":
                self.emit(*[0] * n)
            else:
                self.pc["ram"] += n
        elif op == ".org":
            self.pc[self.seg] = self.ev(arg, True)
        elif op == ".align":
            n = self.ev(arg, True)
            self.pc[self.seg] = (self.pc[self.seg] + n - 1) // n * n
        elif op in (".byte", ".word", ".long"):
            n = {".byte": 1, ".word": 2, ".long": 3}[op]
            for a in split(arg):
                if a[0] == '"':
                    self.emit(*a[1:-1].encode("ascii"))
                else:
                    v = self.ev(a) or 0
                    self.emit(*[v >> 8 * k for k in range(n)])
        else:
            self.instr(i, op, arg)


# ------------------------------------------------------------------ 65816
class A65816(Base):
    M = {}
    BR = dict(bpl=0x10, bmi=0x30, bvc=0x50, bvs=0x70, bcc=0x90, bcs=0xB0, bne=0xD0, beq=0xF0, bra=0x80)
    LONG = {"j" + k[1:]: v ^ 0x20 for k, v in BR.items() if k != "bra"}

    def begin(self):
        self.a16 = self.i16 = False

    def instr(self, i, op, a):
        M = self.M
        if op in (".a8", ".a16"):
            self.a16 = op == ".a16"
        elif op in (".i8", ".i16"):
            self.i16 = op == ".i16"
        elif op in self.BR:
            self.rel([self.BR[op]], self.ev(a))
        elif op in self.LONG:
            t = self.ev(a) or 0
            self.emit(self.LONG[op], 3, 0x4C, t, t >> 8)
        elif op == "brl":
            t = self.ev(a) or 0
            d = t - self.pc["code"] - 3
            self.emit(0x82, d, d >> 8)
        elif op in ("mvn", "mvp"):
            s, d = (self.ev(x) for x in split(a))
            self.emit(0x54 if op == "mvn" else 0x44, d, s)
        elif (op, "imp") not in M and not any(k[0] == op for k in M):
            raise AsmError(f"no entiendo '{op}'")
        elif not a or a.lower() == "a" and (op, "acc") in M:
            self.emit(M[(op, "imp")] if (op, "imp") in M else M[(op, "acc")])
        elif a[0] == "#":
            v = self.ev(a[1:])
            if op in ("rep", "sep"):
                if v & 0x20:
                    self.a16 = op == "rep"
                if v & 0x10:
                    self.i16 = op == "rep"
                wide = False
            else:
                wide = self.i16 if op in ("ldx", "ldy", "cpx", "cpy") else self.a16
            if v is not None and not (-32768 if wide else -128) <= v <= (65535 if wide else 255):
                raise AsmError(f"inmediato fuera de rango {v}")
            v = v or 0
            self.emit(M[(op, "imm")], *([v, v >> 8] if wide else [v]))
        else:
            self.address(i, op, a)

    def address(self, i, op, a):
        M = self.M
        for rx, mode in ((r"\((.+),\s*s\)\s*,\s*y$", "siy"), (r"(.+),\s*s$", "sr"), (r"\((.+),\s*x\)$", "ix"),
                         (r"\((.+)\)\s*,\s*y$", "iy"), (r"\[(.+)\]\s*,\s*y$", "ily"), (r"\[(.+)\]$", "il"),
                         (r"\((.+)\)$", "i"), (r"(.+),\s*x$", "x"), (r"(.+),\s*y$", "y"), (r"(.+)$", "")):
            m = re.match(rx, a, re.I)
            if m:
                break
        e, force = m.group(1), None
        if e[:2] in ("f:", "a:"):
            force, e = e[0], e[2:]
        v = self.ev(e)
        b = [(v or 0) >> 8 * k for k in range(3)]
        if op == "pea":
            return self.emit(0xF4, *b[:2])
        if op in ("jmp", "jsr"):
            return self.emit(M[(op, "abs" + mode)], *b[:2])
        if op == "jml" and mode == "il":
            return self.emit(0xDC, *b[:2])
        if op in ("jml", "jsl"):
            return self.emit(M[(op, "long")], *b)
        if mode in ("siy", "sr", "ix", "iy", "ily", "il", "i"):
            if self.final and v > 255:
                raise AsmError("la direccion debe estar en la pagina directa")
            return self.emit(M[(op, mode)], b[0])
        if not self.final:
            w = {"f": 3, "a": 2}.get(force) or (2 if v is None else 1 if v < 256 else 2 if v < 65536 else 3)
            if w == 1 and (op, "dp" + mode) not in M:
                w = 2
            self.choice[i] = w
        w = self.choice[i]
        self.emit(M[(op, {1: "dp", 2: "abs", 3: "long"}[w] + mode)], *b[:w])


def _t816():
    M = A65816.M

    def ops(n, **k):
        for m, o in k.items():
            M[(n, m)] = o

    for n, b in {"ora": 0, "and": 0x20, "eor": 0x40, "adc": 0x60, "sta": 0x80, "lda": 0xA0, "cmp": 0xC0, "sbc": 0xE0}.items():
        ops(n, ix=b + 1, sr=b + 3, dp=b + 5, il=b + 7, imm=b + 9, abs=b + 0xD, long=b + 0xF, iy=b + 0x11, i=b + 0x12, siy=b + 0x13,
            dpx=b + 0x15, ily=b + 0x17, absy=b + 0x19, absx=b + 0x1D, longx=b + 0x1F)
    del M[("sta", "imm")]
    ops("stx", dp=0x86, dpy=0x96, abs=0x8E)
    ops("sty", dp=0x84, dpx=0x94, abs=0x8C)
    ops("stz", dp=0x64, dpx=0x74, abs=0x9C, absx=0x9E)
    ops("ldx", imm=0xA2, dp=0xA6, dpy=0xB6, abs=0xAE, absy=0xBE)
    ops("ldy", imm=0xA0, dp=0xA4, dpx=0xB4, abs=0xAC, absx=0xBC)
    ops("cpx", imm=0xE0, dp=0xE4, abs=0xEC)
    ops("cpy", imm=0xC0, dp=0xC4, abs=0xCC)
    ops("bit", imm=0x89, dp=0x24, abs=0x2C, dpx=0x34, absx=0x3C)
    ops("tsb", dp=0x04, abs=0x0C)
    ops("trb", dp=0x14, abs=0x1C)
    ops("inc", acc=0x1A, dp=0xE6, dpx=0xF6, abs=0xEE, absx=0xFE)
    ops("dec", acc=0x3A, dp=0xC6, dpx=0xD6, abs=0xCE, absx=0xDE)
    for n, b in dict(asl=0, rol=0x20, lsr=0x40, ror=0x60).items():
        ops(n, acc=b + 0xA, dp=b + 6, dpx=b + 0x16, abs=b + 0xE, absx=b + 0x1E)
    ops("jmp", abs=0x4C, absi=0x6C, absix=0x7C)
    ops("jsr", abs=0x20, absix=0xFC)
    ops("jml", long=0x5C)
    ops("jsl", long=0x22)
    ops("rep", imm=0xC2)
    ops("sep", imm=0xE2)
    ops("pea", abs=0xF4)
    for n, o in dict(php=8, clc=0x18, plp=0x28, sec=0x38, rti=0x40, pha=0x48, cli=0x58, rts=0x60, pla=0x68, sei=0x78, dey=0x88,
                     txa=0x8A, tya=0x98, txs=0x9A, tay=0xA8, tax=0xAA, clv=0xB8, tsx=0xBA, iny=0xC8, dex=0xCA, cld=0xD8, inx=0xE8,
                     nop=0xEA, sed=0xF8, phb=0x8B, plb=0xAB, phd=0x0B, pld=0x2B, phk=0x4B, phx=0xDA, phy=0x5A, plx=0xFA, ply=0x7A,
                     tcd=0x5B, tdc=0x7B, tcs=0x1B, tsc=0x3B, txy=0x9B, tyx=0xBB, xba=0xEB, xce=0xFB, rtl=0x6B, wai=0xCB,
                     stp=0xDB).items():
        ops(n, imp=o)


_t816()


# ------------------------------------------------------------------ SPC700
class SPC700(Base):
    BR = dict(bra=0x2F, beq=0xF0, bne=0xD0, bcs=0xB0, bcc=0x90, bvs=0x70, bvc=0x50, bmi=0x30, bpl=0x10)
    IMP = {"clrc": 0x60, "setc": 0x80, "notc": 0xED, "clrv": 0xE0, "clrp": 0x20, "setp": 0x40, "ei": 0xA0, "di": 0xC0, "nop": 0,
           "sleep": 0xEF, "stop": 0xFF, "ret": 0x6F}
    OPS = {}

    def kind(self, a):
        """Clasifica un operando: (tipo, expresion)."""
        s = a.replace(" ", "")
        lo = s.lower()
        if lo in ("a", "x", "y", "sp", "psw", "ya", "(x)", "(y)", "(x)+"):
            return lo, None
        if s[0] == "#":
            return "#", s[1:]
        for rx, k in ((r"\[!(.+)\+x\]$", "[!+x]"), (r"\[(.+)\+x\]$", "[d+x]"), (r"\[(.+)\]\+y$", "[d]+y"), (r"!(.+)\+x$", "!+x"),
                      (r"!(.+)\+y$", "!+y"), (r"!(.+)$", "!"), (r"(.+)\+x$", "d+x"), (r"(.+)\+y$", "d+y"), (r"(.+)$", "d")):
            m = re.match(rx, s, re.I)
            if m:
                return k, m.group(1)

    def val(self, k, e):
        v = self.ev(e) or 0
        if k.startswith("!") or k == "[!+x]":
            return [v, v >> 8]
        if not (-128 if k == "#" else 0) <= v <= 255:
            raise AsmError(f"no entra en un byte: {v}")
        return [v]

    def instr(self, i, op, a):
        if op in self.BR:
            return self.rel([self.BR[op]], self.ev(a))
        if op in self.IMP:
            return self.emit(self.IMP[op])
        args = split(a)
        if op in ("bbs", "bbc", "set1", "clr1"):
            d, b = args[0].rsplit(".", 1)
            c = int(b) << 5 | {"bbs": 3, "bbc": 0x13, "set1": 2, "clr1": 0x12}[op]
            v = self.val("d", d)
            return self.rel([c] + v, self.ev(args[1])) if op[0] == "b" else self.emit(c, *v)
        if op in ("cbne", "dbnz"):
            k, e = self.kind(args[0])
            if k == "y":
                return self.rel([0xFE], self.ev(args[1]))
            c = {("cbne", "d"): 0x2E, ("cbne", "d+x"): 0xDE, ("dbnz", "d"): 0x6E}[(op, k)]
            return self.rel([c] + self.val(k, e), self.ev(args[1]))
        ks = [self.kind(x) for x in args]
        c = self.OPS[(op,) + tuple(k for k, _ in ks)]
        vals = [self.val(k, e) for k, e in ks if e is not None]
        if len(vals) == 2:                                    # d,d y d,#i: primero el origen
            vals.reverse()
        self.emit(c, *sum(vals, []))


def _tspc():
    O = SPC700.OPS
    for s in """a # E8;a (x) E6;a (x)+ BF;a d E4;a d+x F4;a ! E5;a !+x F5;a !+y F6;a [d+x] E7;a [d]+y F7;x # CD;x d F8;x d+y F9;x ! E9
y # 8D;y d EB;y d+x FB;y ! EC;(x) a C6;(x)+ a AF;d a C4;d+x a D4;! a C5;!+x a D5;!+y a D6;[d+x] a C7;[d]+y a D7;d x D8;d+y x D9;! x C9
d y CB;d+x y DB;! y CC;a x 7D;a y DD;x a 5D;y a FD;x sp 9D;sp x BD;d d FA;d # 8F""".replace("\n", ";").split(";"):
        a, b, c = s.split()
        O[("mov", a, b)] = int(c, 16)
    for n, b in {"or": 0, "and": 0x20, "eor": 0x40, "cmp": 0x60, "adc": 0x80, "sbc": 0xA0}.items():
        for k, o in {("a", "#"): 8, ("a", "(x)"): 6, ("a", "d"): 4, ("a", "d+x"): 0x14, ("a", "!"): 5, ("a", "!+x"): 0x15, ("a", "!+y"): 0x16,
                     ("a", "[d+x]"): 7, ("a", "[d]+y"): 0x17, ("(x)", "(y)"): 0x19, ("d", "d"): 9, ("d", "#"): 0x18}.items():
            O[(n,) + k] = b + o
    for k, o in {("x", "#"): 0xC8, ("x", "d"): 0x3E, ("x", "!"): 0x1E, ("y", "#"): 0xAD, ("y", "d"): 0x7E, ("y", "!"): 0x5E}.items():
        O[("cmp",) + k] = o
    for n, t in {"inc": "a BC d AB d+x BB ! AC x 3D y FC", "dec": "a 9C d 8B d+x 9B ! 8C x 1D y DC", "asl": "a 1C d 0B d+x 1B ! 0C",
                 "lsr": "a 5C d 4B d+x 5B ! 4C", "rol": "a 3C d 2B d+x 3B ! 2C", "ror": "a 7C d 6B d+x 7B ! 6C", "xcn": "a 9F",
                 "push": "a 2D x 4D y 6D psw 0D", "pop": "a AE x CE y EE psw 8E", "mul": "ya CF", "incw": "d 3A", "decw": "d 1A",
                 "tset1": "! 0E", "tclr1": "! 4E", "jmp": "! 5F [!+x] 1F", "call": "! 3F"}.items():
        t = t.split()
        for k, c in zip(t[::2], t[1::2]):
            O[(n, k)] = int(c, 16)
    O[("div", "ya", "x")] = 0x9E
    O[("movw", "ya", "d")], O[("movw", "d", "ya")] = 0xBA, 0xDA
    O[("addw", "ya", "d")], O[("subw", "ya", "d")], O[("cmpw", "ya", "d")] = 0x7A, 0x9A, 0x5A


_tspc()
