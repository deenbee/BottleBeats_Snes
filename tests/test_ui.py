"""Prueba controles, edicion, mixer, guardado y carga.   Uso: python tests/test_ui.py [prueba]"""
import os
import sys

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")]
import drums
import songs
from snes import SPC, SYM, Snes, forget

S = SYM["SONG"]
P = S + 0x200                                                 # patron A1
TECH = songs.image(songs.TECHNO)


def check(name, got, want):
    assert got == want, f"{name}: {got} != {want}"
    print("ok", name)


def first(n):
    return {k: v[0] for k, v in n.mem.items()}


def edit():
    n = Snes()
    n.read("demo", S, 512).read("p0", P, 176).read("parm", 0x100, 164, True)
    n.press("R", "A").read("on", P + 1).press("X").read("acc", P + 17).press("A").read("off", P + 1).read("off2", P + 17)
    n.press("U", "U", "U").read("cy", "cury").press("A").read("bajo", P + 33).press("B+U").read("semi", P + 33).press("B+R").read("oct", P + 33)
    n.press("Y+U").read("ins", P + 49).press("A").read("borra", P + 33).press("A").read("pone", P + 33).press("X").read("noteoff", P + 33)
    n.press("S+U").read("bpm", S + 4).press("S+r").read("kit", S + 7).read("kitspc", "kitofs", 1, True)
    n.press("S+A").read("mute", S + 17).press("Y+A", "r").read("pat", "epat").press("Y+X").read("pega", S + 0x300, 176).read("p0b", P, 176)
    n.press("l", "l").read("pat2", "epat").press("S").read("modo", "smode").run()
    m = first(n)
    check("demo cargada", n.mem["demo"] + n.mem["p0"], TECH[:512 + 176])
    want = [v * 24 if i % 8 == 0 else v for i, v in enumerate(TECH[256:384])] + list(TECH[64:100])
    check("el motor recibio instrumentos y mixer", list(n.mem["parm"]), want)
    check("poner y quitar pasos con acento", (m["on"], m["acc"] & 1, m["off"], m["off2"]), (1, 1, 0, 0))
    check("nota, semitono y octava", (m["cy"], m["bajo"], m["semi"], m["oct"]), (8, 14, 15, 27))
    check("instrumento", m["ins"], 1)
    check("quitar, repetir y nota OFF", (m["borra"], m["pone"], m["noteoff"]), (0, 27, 1))
    check("BPM", m["bpm"], 131)
    check("kit 808, tambien en el motor", (m["kit"], m["kitspc"]), (1, 64))
    check("silencio", m["mute"], 1)
    check("copiar y pegar patron", n.mem["pega"], n.mem["p0b"])
    check("patrones A1 a D8", (m["pat"], m["pat2"]), (1, 31))
    check("modo patron", m["modo"], 0)


def tracker():
    n = Snes().press("S+R").read("tab", "tab").read("cy", "cury")
    n.press("A").read("nota", P + 32).press("B+U").read("semi", P + 32).press("R", "B+U").read("ins", P + 48)
    n.press("R", "B+U", "B+U", "B+U").read("fx", P + 48).press("R", "B+R", "B+R", "B+U").read("par", P + 64)
    n.press("A").read("sinfx", P + 48).read("sinpar", P + 64).press("R").read("cy2", "cury").read("fld", "tfld")
    n.press("L", "D", "D").read("paso", "curx").press("U", "U", "U").read("paso2", "curx").press("X").read("off", P + 32 + 15).run()
    m = first(n)
    check("pestana TRK en la pista de bajo", (m["tab"], m["cy"]), (1, 8))
    check("nota en el tracker", (m["nota"], m["semi"], m["ins"]), (14, 15, 1))
    check("efecto y valor", (m["fx"], m["par"]), (0x31, 0x21))
    check("A borra el efecto", (m["sinfx"], m["sinpar"]), (1, 0))
    check("campos y pasos", (m["cy2"], m["fld"], m["paso"], m["paso2"]), (9, 0, 2, 15))
    check("nota OFF en el tracker", m["off"], 1)


def instruments():
    I = S + 256
    n = Snes().press("S+R", "S+R").press("r").read("cins", "cins")
    n.press("B+R").read("onda", I + 8).read("spc", 0x108, 1, True)                    # cuadrada -> pulso = 48
    n.press("R", "B+L", "R", "B+U", "R", "B+R").read("tono", I + 9).read("vel", I + 10).press("R", "B+U").read("vib", I + 15)
    n.press("R").read("borde", "cpar").press("D").read("baja", "cpar").press("B+U").read("vol", I + 13)
    n.press("L", "B+R").press("L", "B+U").read("adsr2", I + 12).press("L", "B+R", "L", "B+R").read("adsr", I + 11).press("L").read("borde2", "cpar")
    n.read("spcs", 0x108, 8, True).read("todo", I + 8, 8).press("U").read("sube", "cpar")
    n.press("A").wait(8).read("suena", "act", 3, True).press("S+r", "S+r").press("D", "R", "R", "R", "R", "B+D").read("chip", I + 64 + 13).run()
    m = first(n)
    d = list(TECH[256 + 8:256 + 16])
    check("onda, tambien en el motor", (m["cins"], m["onda"], m["spc"]), (1, 2, 48))
    check("tono y deslizamiento", (m["tono"], m["vel"]), (d[1] - 1 + 16, d[2] + 1))
    check("ataque y caida al reves que el chip", m["adsr"], d[3] - 1 - 16)
    check("sostenido y apagado", m["adsr2"], d[4] + 32 - 1)
    check("volumen y vibrato", (m["vol"], m["vib"]), (d[5] + 4, d[7] + 16))
    t = list(n.mem["todo"])
    check("el motor tiene el instrumento editado", list(n.mem["spcs"]), [t[0] * 24] + t[1:])
    check("la cruceta recorre las filas sin salirse", (m["borde"], m["baja"], m["borde2"], m["sube"]), (4, 9, 5, 0))
    check("A lo hace sonar", list(n.mem["suena"]), [0, 1, 0])
    check("el kit CHIP edita su propio banco", m["chip"], TECH[256 + 64 + 13] - 4)


def synth():
    """Sinte de percusion: kit SYN, preset, edicion, motor y canciones sin sus datos."""
    D = S + 384
    n = Snes().press("S+R", "S+R", "l").read("sin", "cins").press("S+l").read("kit", S + 7).press("r").read("cins", "cins")
    n.press("R").wait(4).read("bank", D, 74).press("D", "R").wait(3).read("snd", D, 74)               # banco siguiente; solo el kick al otro
    n.press("D", "B+R", "R", "B+R", "R", "B+D", "R", "B+R", "R", "B+R").read("tono", D, 8)
    n.press("D", "L", "L", "L", "L", "B+R", "R", "R", "R", "R", "B+U").read("ruido", D, 8).read("spc", "DPAR", 64, True).read("song", D, 64)
    n.press("D").read("vuelta", "cpar").press("l").read("inst", "cins").read("fila", "cpar").press("r", "S+r").read("fuera", "cins")
    n.press("S+R", "S+R", "S+R").poke(D, [0] * 128).press("R", "D", "A", "A").wait(10)          # guarda sin datos del sinte
    n.press("D", "A", "A").wait(20).read("vieja", D, 74).run()
    m, B = first(n), list(drums.BANKS)
    b = B.index(songs.TECHNO["drums"]) + 1
    check("el sinte aparece solo con su kit", (m["sin"], m["kit"], m["cins"]), (7, 3, 8))
    check("banco completo", list(n.mem["bank"]), drums.block(B[b])[:74])
    k, a = list(n.mem["snd"]), drums.bank(B[b + 1])[:8]
    check("preset de una sola fila", (k[:8], k[8:64], k[66], k[67]), (a, drums.bank(B[b])[8:], b + 1, b))
    check("edicion del tono", list(n.mem["tono"])[:4], [(a[0] + 1) & 7, a[1] + 1, a[2] - 1, min(15, (a[3] & 15) + 1) | min(15, (a[3] >> 4) + 1) << 4])
    check("el motor tiene lo mismo que la cancion", n.mem["spc"], n.mem["song"])
    check("ruido", (n.mem["ruido"][5] >> 6, n.mem["ruido"][6] >> 4), ((a[5] >> 6) + 1, (a[6] >> 4) + 1))
    check("renglones y salida del kit", (m["vuelta"], m["inst"], m["fila"], m["fuera"]), (0, 7, 0, 0))
    check("una cancion vieja recibe el primer banco", list(n.mem["vieja"]), drums.block(B[0])[:74])


def mixer():
    n = Snes().press("S+R", "S+R", "S+R")
    n.press("L").read("vol", S + 64).read("svol", 0x180, 1, True).press("r").read("pan", S + 75).read("span", 0x18B, 1, True)
    n.press("X").read("eco", S + 86).read("seco", 0x196, 1, True).press("A").read("mute", S + 16).press("A")
    n.press("Y").read("solo", S + 16, 2).press("Y").read("todas", S + 16, 2)
    n.press("U").read("caja", "cmix").press("B+R").wait(3).read("fx1", S + 97, 4).read("sfx", 0x1A1, 4, True).press("B+R").wait(3).read("fx2", S + 97, 4)
    n.press("R", "B+U").read("nivel", S + 97).press("R", "R", "R", "R").read("fin", "cmix").press("B+R", "B+R", "B+R").read("filtro", S + 100).read("sfilt", 0x1A4, 1, True)
    n.press("L").hold("B+R", 200).read("tiempo0", S + 99).hold("B+L", 200).read("tiempo", S + 99).read("st", 0x1A3, 1, True).press("L", "B+R").read("rep", S + 98).press("D").read("sale", "cmix")
    n.press("T").wait(60)
    for i in range(12):
        n.read(f"vu{i}", "vu", 11).wait(7)
    # el paneo a la izquierda y el volumen cero llegan a la salida
    n.press("T").wait(5).run()
    m = first(n)
    check("volumen", (m["vol"], m["svol"]), (14, 14))
    check("paneo", (m["pan"], m["span"]), (9, 9))
    check("eco por pista", (m["eco"], m["seco"]), (1, 1))
    check("silencio", m["mute"], 1)
    check("solo y volver", (list(n.mem["solo"]), list(n.mem["todas"])), ([0xFE, 7], [0, 0]))
    fx = {k: list(v) for k, v in n.mem.items()}
    check("caja de FX: DUB y DRY, tambien en el motor", (m["caja"], fx["fx1"], fx["sfx"], fx["fx2"]), (11, [10, 14, 6, 2], [10, 14, 6, 2], [0, 0, 1, 0]))
    check("potes del eco", (m["nivel"], m["fin"], m["filtro"], m["sfilt"], m["rep"], m["sale"]), (1, 15, 3, 3, 1, 0))
    check("tiempo del eco entre 1 y 6", (m["tiempo0"], m["tiempo"], m["st"]), (6, 1, 1))
    top = [max(n.mem[f"vu{i}"][t] for i in range(12)) for t in range(11)]
    check("vumetros solo de lo que suena", [t for t in range(11) if top[t]], [0, 2, 6, 9])


def order():
    O = S + 128
    n = Snes().press("S+R", "S+R", "S+R", "S+R").read("tab", "tab")
    n.press("R").read("bpm", S + 4).press("D", "R", "R").read("sw", S + 5).press("D", "L").read("plen", S + 32).press("D", "R").read("len", S + 6)
    n.press("D", "R", "R", "B+U").read("ord", O, 34).press("A").read("ins", O, 34).read("len2", S + 6).press("X", "X").read("del", O, 34).read("len3", S + 6)
    n.press("B+R").read("oct", O + 2).press("D", "D", "D", "D", "D", "D").read("sy", "sy").press("U", "U", "U").press("T").wait(20).read("vpos", "vpos").run()
    m = first(n)
    o = list(TECH[128:162])
    check("tempo, swing y largos", (m["tab"], m["bpm"], m["sw"], m["plen"], m["len"]), (4, 131, 2, 15, 33))
    o[2] += 1
    check("cambiar el orden", list(n.mem["ord"]), o)
    check("insertar", (list(n.mem["ins"]), m["len2"]), ((o[:3] + o[2:])[:34], 34))
    check("borrar", (list(n.mem["del"])[:32], m["len3"]), ((o[:2] + o[3:])[:32], 32))
    check("sumar 8 patrones", m["oct"], o[3] + 8)
    check("el cursor no pasa del final y Start toca desde ahi", (m["sy"], m["vpos"]), (7, 2))


def playing():
    # en bucle: el patron nuevo entra al terminar el actual; al editar, el paso siguiente se reenvia
    n = Snes().press("S").wait(5).press("T").wait(20).read("v0", "vpat").press("r").wait(5).read("cola", "vpat").wait(150).read("v1", "vpat")
    n.miss(True)
    for i in range(4):                                        # editar sin parar mientras suena
        n.press("R", "A", "X", "D", "B+U", "A", "l", "r", "S+U", "S+D")
    n.miss(False).read("play", "play").read("c0", "cnt", 1, True).wait(120).read("c1", "cnt", 1, True).press("T").wait(10).read("stop", "playing", 1, True).run()
    m = first(n)
    check("el patron nuevo espera su turno", (m["v0"], m["cola"], m["v1"]), (0, 0, 1))
    check("sigue sonando tras editar mucho", (m["play"], (m["c1"] - m["c0"]) % 256 in (17, 18, 19, 20, 21)), (1, True))
    check("stop", m["stop"], 0)
    print("   cuadros perdidos editando:", n.missed)
    assert n.missed <= 4, n.missed


def tabs():
    # recorrer y tocar todas las pestanas con la cancion sonando: el tempo no se mueve
    n = Snes(dsp=True).press("T").wait(30).miss(True)
    for t in range(14):
        n.press("S+R").wait(12).press("D", "D", "U")
    n.miss(False).wait(20).run()
    k = [c for c, r, v in n.log if r == 0x4C and v & 8]
    d = [(b - a) / 2048000 / (60 / 130) for a, b in zip(k, k[1:])]
    check("kick en cada negra al cambiar de pestana", (len(k) > 20, all(abs(x - round(x)) < .02 for x in d)), (True, True))
    print("   cuadros perdidos cambiando de pestana:", n.missed)
    assert n.missed <= 16, n.missed


def saving():
    name = f"guardado{os.getpid()}"
    forget(name)
    slot = S + 0x2200
    try:
        n = Snes().press("R", "A", "S+r", "S+L", "S+L").press(*"D" * 19).read("fila", "cdemo").press("A").read("antes", slot).press("A").wait(10)
        n.read("ram", slot, 0x300).read("song", S, 0x300).press("D", "D", "D", "A", "A").read("vacio", "msgn").press("D", "A", "U", "D", "A").read("aviso", S + 8, 6)
        n.press("A").wait(20).read("tec", S + 8, 6).read("p1", P + 1).press(*"D").press("A", "A").wait(20).read("dnb", S + 8, 8).wait(10).run(save=name)
        a = n
        n = Snes().read("dnb", S + 8, 8).press("S+L", "S+L", "U", "U", "U", "A", "A").wait(20).read("vuelve", S, 0x300).read("kit", "kitofs", 1, True).wait(5)
        n.poke(S + 3, [ord("1")]).poke(S + 64, [0] * 36).poke(S + 256, [0] * 128).wait(20).run(save=name)
        b = n
        c = Snes().read("magia", S, 4).read("mix", S + 64, 36).read("ins", S + 256, 128).read("p1", P + 1).run(save=name)
    finally:
        forget(name)
    check("guardar pide confirmar", (a.mem["fila"][0], a.mem["ram"] == a.mem["song"]), (19, True))
    check("un lugar vacio no se carga", a.mem["vacio"][0], 4)
    check("cargar pide confirmar y mover el cursor cancela", a.mem["aviso"], b"TECHNO")
    check("cargar una demo", (a.mem["tec"], a.mem["p1"][0], a.mem["dnb"]), (b"TECHNO", 0, b"DRUMBASS"))
    check("la cancion queda en el cartucho", b.mem["dnb"], b"DRUMBASS")
    check("recuperar la guardada", (b.mem["vuelve"], b.mem["kit"][0]), (a.mem["song"], 64))
    check("una cancion de la etapa 1 se conserva y se actualiza", (c.mem["magia"], c.mem["mix"], c.mem["ins"], c.mem["p1"][0]),
          (b"BBS2", TECH[64:100], TECH[256:384], 1))


TESTS = dict(edit=edit, trk=tracker, ins=instruments, syn=synth, mix=mixer, song=order, play=playing, tabs=tabs, save=saving)
if __name__ == "__main__":
    for t in sys.argv[1:] or TESTS:
        TESTS[t]()
