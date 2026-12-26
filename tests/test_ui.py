"""Prueba controles, edicion, guardado y carga de la demo."""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")]
import songs
from snes import SPC, SYM, Snes, forget

S = SYM["SONG"]
P = S + 0x200                                                 # patron A1


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def edit():
    n = Snes()
    n.read("demo", S, 512).read("p0", P, 176).read("listo", "seq", 1, True)
    n.press("R", "A").read("on", P + 1).press("X").read("acc", P + 17).press("A").read("off", P + 1).read("off2", P + 17)
    n.press("U", "U", "U").read("cy", "cury").press("A").read("bajo", P + 33).press("B+U").read("semi", P + 33).press("B+R").read("oct", P + 33)
    n.press("Y+U").read("ins", P + 49).press("A").read("borra", P + 33).press("A").read("pone", P + 33).press("X").read("noteoff", P + 33)
    n.press("S+U").read("bpm", S + 4).press("S+R").read("sw", S + 5).press("S+r").read("kit", S + 7).read("kitspc", "kitofs", 1, True)
    n.press("S+A").read("mute", S + 17).press("r").read("pat", "epat").press("l", "l").read("pat2", "epat")
    n.press("S").read("modo", "smode").run()
    m = {k: v[0] for k, v in n.mem.items()}
    check("demo cargada", n.mem["demo"] + n.mem["p0"], songs.image(songs.TECHNO)[:512 + 176])
    check("poner y quitar pasos con acento", (m["on"], m["acc"] & 1, m["off"], m["off2"]), (1, 1, 0, 0))
    check("nota, semitono y octava", (m["cy"], m["bajo"], m["semi"], m["oct"]), (8, 14, 15, 27))
    check("instrumento", m["ins"], 1)
    check("quitar, repetir y nota OFF", (m["borra"], m["pone"], m["noteoff"]), (0, 27, 1))
    check("BPM y swing", (m["bpm"], m["sw"]), (131, 1))
    check("kit 808, tambien en el motor", (m["kit"], m["kitspc"]), (1, 64))
    check("silencio", m["mute"], 1)
    check("patrones A1 a D8", (m["pat"], m["pat2"]), (1, 31))
    check("modo patron", m["modo"], 0)


def playing():
    # en bucle: el patron nuevo entra al terminar el actual; al editar, el paso siguiente se reenvia
    n = Snes().press("S").wait(5).press("T").wait(20).read("v0", "vpat").press("r").wait(5).read("cola", "vpat").wait(150).read("v1", "vpat")
    n.miss(True)
    for i in range(6):                                        # editar sin parar mientras suena
        n.press("R", "A", "X", "D", "B+U", "A", "l", "r", "S+U", "S+D")
    n.miss(False).read("play", "play").read("c0", "cnt", 1, True).wait(120).read("c1", "cnt", 1, True).press("T").wait(10).read("stop", "playing", 1, True).run()
    m = {k: v[0] for k, v in n.mem.items()}
    check("el patron nuevo espera su turno", (m["v0"], m["cola"], m["v1"]), (0, 0, 1))
    check("sigue sonando tras editar mucho", (m["play"], (m["c1"] - m["c0"]) % 256 in (17, 18, 19, 20, 21)), (1, True))
    check("stop", m["stop"], 0)
    print("   cuadros perdidos editando:", n.missed)
    check("sin perder cuadros", n.missed, 0)


def saving():
    name = f"guardado{os.getpid()}"
    forget(name)
    try:
        Snes().press("R", "A", "S+r").wait(20).run(save=name)
        n = Snes().read("paso", P + 1).read("kit", S + 7).key("ST").wait(3).key("").wait(5).read("corto", P + 1)
        n.key("S").wait(3).key("ST").wait(110).key("").wait(5).read("nueva", P + 1).read("kit2", S + 7).run(save=name)
    finally:
        forget(name)
    m = {k: v[0] for k, v in n.mem.items()}
    check("la cancion queda guardada", (m["paso"], m["kit"]), (1, 1))
    check("un toque corto no borra nada", m["corto"], 1)
    check("mantener Select + Start recarga la demo", (m["nueva"], m["kit2"]), (0, 0))


{"edit": edit, "play": playing, "save": saving}[sys.argv[1]]() if len(sys.argv) > 1 else [f() for f in (edit, playing, saving)]
