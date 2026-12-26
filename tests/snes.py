"""Maneja el ROM dentro de Mesen (modo --testrunner): botones, memoria, capturas y registro del chip de sonido.

Usa una copia portable de Mesen en una carpeta temporal para no tocar tu configuracion.
MESEN = ruta de Mesen.exe (por defecto, junto a este proyecto o en ../nes_beats). REGION = Ntsc o Pal.
"""
import os
import shutil
import subprocess
import tempfile
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FX = "fx" in os.environ.get("ROM", "")                       # ROM=fx prueba la version con Super FX
ROM = os.path.join(ROOT, "build", "bottlebeats_fx.sfc" if FX else "bottlebeats.sfc")
REGION = os.environ.get("REGION", "Ntsc")
KEYS = dict(A="a", B="b", X="x", Y="y", l="l", r="r", S="select", T="start", U="up", D="down", L="left", R="right")


def symbols(f):
    return {k: int(v, 16) for v, k in (l.split() for l in open(os.path.join(ROOT, "build", f)))}


SYM, SPC = symbols("symbols_fx.txt" if FX else "symbols.txt"), symbols("spc_symbols.txt")

LUA = r"""
local mem, smem = emu.memType.snesMemory, emu.memType.spcMemory
local EV, LAST, DSP = {%(events)s}, %(last)d, %(dsp)s
local PILOT = %(pilot)s
local n, held, log, missed, watch = 0, {}, {}, 0, false
local reg = 0
local function hex(s) return (s:gsub('.', function(c) return string.format('%%02x', c:byte()) end)) end
emu.addEventCallback(function() emu.setInput(PILOT and n >= PILOT.from and PILOT.go(n) or held, 0) end, emu.eventType.inputPolled)
emu.addMemoryCallback(function()                       -- cuadro perdido: el NMI llega y no hay nada listo
  if watch and emu.read(%(ready)d, mem) == 0 then missed = missed + 1 end
end, emu.callbackType.exec, %(nmi)d, %(nmi)d, emu.cpuType.snes, mem)
if DSP then
  emu.addMemoryCallback(function(a, v)
    if a == 0xF2 then reg = v
    else log[#log+1] = string.format('%%d %%x %%x', emu.getState()['spc.cycle'], reg, v) end
  end, emu.callbackType.write, 0xF2, 0xF3, emu.cpuType.spc, smem)
end
emu.addEventCallback(function()
  n = n + 1
  local e = EV[n]
  if e then for _, x in ipairs(e) do
    if x[1] == 'k' then held = x[2]
    elseif x[1] == 'm' then watch = x[2]
    elseif x[1] == 'w' then for i, v in ipairs(x[3]) do emu.write(x[2] + i - 1, v, mem) end
    elseif x[1] == 'r' or x[1] == 'q' then
      local t = {}
      for i = 0, x[4] - 1 do t[#t+1] = string.format('%%02x', emu.read(x[3] + i, x[1] == 'r' and mem or smem)) end
      print('READ ' .. x[2] .. ' ' .. table.concat(t))
    elseif x[1] == 's' then print('SHOT ' .. x[2] .. ' ' .. hex(emu.takeScreenshot())) end
  end end
  if n == LAST then                                     -- una sola vez: Mesen puede correr otro cuadro antes de cerrar
    print('MISS ' .. missed)
    for i = 1, #log, 400 do print('DSP ' .. table.concat(log, ';', i, math.min(#log, i + 399))) end
    emu.stop(0)
  end
end, emu.eventType.endFrame)
"""


def emulator():
    d = os.path.join(tempfile.gettempdir(), "bottlebeats_snes_" + REGION.lower())
    exe = os.path.join(d, "Mesen.exe")
    if not os.path.exists(exe):
        os.makedirs(d, exist_ok=True)
        src = [os.environ.get("MESEN", ""), os.path.join(ROOT, "Mesen.exe"), os.path.join(ROOT, "..", "nes_beats", "Mesen.exe")]
        shutil.copy(next(p for p in src if os.path.exists(p)), exe)
    cfg = os.path.join(d, "settings.json")
    if not os.path.exists(cfg):
        with open(cfg, "w") as f:
            f.write('{"Snes": {"Region": "' + REGION + '", "Port1": {"Type": "SnesController"}, "RamPowerOnState": "Random"}}')
    return d


def forget(name):
    d = emulator()
    for f in (os.path.join(d, name + ".sfc"), os.path.join(d, "Saves", name + ".srm")):
        if os.path.exists(f):
            os.remove(f)


class Snes:
    BOOT = 200                                                # cuadros hasta que termina de cargar los samples

    def __init__(self, dsp=False, pilot=None):
        self.pilot = pilot or "nil"                           # tabla de Lua {from=cuadro, go=function(n)} que maneja sola
        self.t, self.ev, self.dsp, self.names = self.BOOT, {}, dsp, []

    def _add(self, s):
        self.ev.setdefault(self.t, []).append(s)
        return self

    def wait(self, n):
        self.t += n
        return self

    def key(self, keys):
        return self._add("{'k',{" + ",".join(f"{KEYS[k]}=true" for k in keys) + "}}")

    def hold(self, keys, frames=3):
        """'S+R' mantiene Select y pulsa derecha."""
        *mods, last = keys.split("+")
        if mods:
            self.key(mods).wait(3)
        self.key(mods + [last]).wait(frames).key(mods).wait(3)
        if mods:
            self.key("").wait(3)
        return self

    def press(self, *seq):
        for k in seq:
            self.hold(k)
        return self

    def read(self, name, addr, size=1, spc=False):
        self._add("{'%s','%s',%d,%d}" % ("q" if spc else "r", name, (SPC if spc else SYM).get(addr, addr), size))
        return self.wait(1)

    def poke(self, addr, vals):
        return self._add("{'w',%d,{%s}}" % (SYM.get(addr, addr), ",".join(map(str, vals))))

    def miss(self, on):
        return self._add("{'m',%s}" % ("true" if on else "false"))

    def shot(self, path):
        self.names.append(path)
        self._add("{'s','%d'}" % (len(self.names) - 1))
        return self.wait(1)

    def run(self, save=None):
        d = emulator()
        name = save or f"run{uuid.uuid4().hex}"
        rom = os.path.join(d, name + ".sfc")
        shutil.copy(ROM, rom)
        ev = ",".join(f"[{t}]={{{','.join(v)}}}" for t, v in self.ev.items())
        fd, p = tempfile.mkstemp(".lua", dir=d)
        with os.fdopen(fd, "w") as f:
            f.write(LUA % dict(pilot=self.pilot, events=ev, last=self.t + 2, dsp="true" if self.dsp else "false", ready=SYM["ready"], nmi=SYM["nmi"]))
        try:
            r = subprocess.run([os.path.join(d, "Mesen.exe"), "--testrunner", rom, p], capture_output=True, text=True, timeout=55, cwd=d)
        finally:
            os.remove(p)
            if not save:
                forget(name)
        self.mem, self.log, self.missed = {}, [], None
        for l in r.stdout.splitlines():
            k, _, v = l.partition(" ")
            if k == "READ":
                n, h = v.split()
                self.mem[n] = bytes.fromhex(h)
            elif k == "SHOT":
                i, h = v.split()
                open(self.names[int(i)], "wb").write(bytes.fromhex(h))
            elif k == "MISS":
                self.missed = int(v)
            elif k == "DSP":
                self.log += [(int(float(a)), int(b, 16), int(c, 16)) for a, b, c in (x.split() for x in v.split(";"))]
        assert self.missed is not None, r.stdout[-2000:] + r.stderr
        return self
