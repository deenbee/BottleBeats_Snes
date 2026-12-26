"""Prueba los juegos: reglas, partida completa con piloto automatico, tempo de la musica y cuadros perdidos.
Uso: python tests/test_game.py [prueba]"""
import os
import sys

from snes import FX, REGION, SYM, Snes
from test_ui import check, first

S = SYM
SHOOT = ("S+L", "A")
RACE = ("S+L", "D", "A")
ARENA = ("S+L", "U", "A")


def w(m, k):
    return int.from_bytes(m[k], "little")


def tempo(n, frames):
    """Pasos que toco el motor entre las lecturas c0 y c1: los golpes de los juegos no los mueven."""
    fps = 60.0988 if REGION == "Ntsc" else 50.007
    want = frames / fps * 130 * 4 / 60
    got = (n.mem["c1"][0] - n.mem["c0"][0]) % 256
    got += round((want - got) / 256) * 256
    check("la musica no pierde el tempo", abs(got - want) <= 1.5, True)


def put(n, kind, x=120, y=60, hp=1):
    """Una sola botella en pantalla, sin que caigan otras."""
    n.poke("b_k", [kind] + [0] * 7).poke("b_x", [x]).poke("b_y", [y]).poke("b_hp", [hp])


def shoot():
    n = Snes().press(*SHOOT).wait(5).read("play", "play").press("T").wait(10)      # sin musica no cae nada mas
    for i, k in enumerate((1, 2, 3, 4, 6, 7)):
        n.poke("g_tri", [0, 0]).poke("g_ice", [0, 0]).poke("b_k", [0] * 8).poke("g_combo", [0]).wait(30).poke("g_score", [0, 0])
        put(n, k)
        n.press("A").wait(30).read(f"p{k}", "g_score", 2).read(f"k{k}", "b_k").read(f"t{k}", "g_tri", 2).read(f"i{k}", "g_ice", 2).read(f"v{k}", "g_lives")
    n.poke("b_k", [0] * 8).poke("g_combo", [0]).poke("g_score", [0, 0]).wait(30)
    put(n, 5, hp=3)
    n.press("A").wait(25).read("j1", "b_hp").press("A").wait(25).press("A").wait(25).read("j", "g_score", 2)
    n.poke("g_combo", [9]).poke("g_score", [0, 0]).wait(20)
    put(n, 1)
    n.press("A").wait(25).read("mult", "g_score", 2)
    n.poke("g_score", [39, 0]).poke("g_level", [1]).poke("g_combo", [0])
    put(n, 1)
    n.press("A").wait(25).read("lv", "g_level").read("next", "g_next", 2)
    put(n, 1, y=186)
    n.poke("g_combo", [7]).wait(20).read("cae", "g_combo").poke("g_lives", [1])
    put(n, 7)
    n.press("A").wait(25).read("st", "g_st").read("best", "g_best", 2).wait(45).press("A").wait(5).read("st2", "g_st").read("vidas", "g_lives")
    n.poke("g_st", [1]).wait(3).press("B").wait(10).read("menu", "gmode").read("tab", "tab").run()
    m = n.mem
    check("entrar pone la musica", m["play"][0], 1)
    check("puntos por botella", [w(m, f"p{k}") for k in (1, 2, 3, 4, 6, 7)], [1, 2, 3, 2, 10, 0])
    check("pocion y hielo", (w(m, "t3") > 200, w(m, "i4") > 150, w(m, "t1"), w(m, "i1")), (True, True, 0, 0))
    check("la bomba cuesta una vida", (m["v6"][0], m["v7"][0]), (3, 2))
    check("la jarra aguanta 3 golpes", (m["j1"][0], w(m, "j")), (2, 5))
    check("racha de 10: x3", w(m, "mult"), 3)
    check("nivel 2", (m["lv"][0], w(m, "next")), (2, 120))
    check("la que cae corta la racha", m["cae"][0], 0)
    check("fin, record y otra partida", (m["st"][0], w(m, "best") > 0, m["st2"][0], m["vidas"][0]), (1, True, 0, 3))
    check("B vuelve al menu", (m["menu"][0], m["tab"][0]), (0, 6))


AIM = """{from=%d, go=function(n)
  local r = function(a) return emu.read(a, mem) end
  local cx, best, bd = r(%d) + 8, nil, 999
  for i = 0, 7 do
    local k, x, y = r(%d + i), r(%d + i) + 8, r(%d + i)
    if k > 0 and k < 7 and 200 - y + math.abs(x - cx) < bd then best, bd = x, 200 - y + math.abs(x - cx) end
  end
  local h = {}
  if best then h.left, h.right = best < cx - 3, best > cx + 3; h.a = math.abs(best - cx) < 8 and n %% 4 < 2 end
  return h
end}"""


def full():
    n = Snes(pilot=AIM % (Snes.BOOT + 40, S["g_cx"] + 8 - 8, S["b_k"], S["b_x"], S["b_y"])).press(*SHOOT).wait(10).miss(True)
    n.poke("g_lives", [200]).poke("g_level", [10]).poke("g_next", [255, 255]).read("c0", "cnt", 1, True).wait(1499).read("c1", "cnt", 1, True).read("score", "g_score", 2).read("lives", "g_lives").miss(False).run()
    print("   puntaje", w(n.mem, "score") * 10, "vidas", n.mem["lives"][0], "cuadros perdidos", n.missed)
    check("se puede jugar solo en el nivel 10", w(n.mem, "score") > 50, True)
    tempo(n, 1500)
    assert n.missed == 0, n.missed


# maneja hacia el punto del recorrido que esta 5 mas adelante
DRIVE = """{from=%d, go=function(n)
  local r = function(a) return emu.read16(a, mem) end
  local p = (r(%d) + %d) %% 512
  local dx = (r(0x7E2000 + p) - r(%d) + 32768) %% 65536 - 32768
  local dy = (r(0x7E2200 + p) - r(%d) + 32768) %% 65536 - 32768
  local e = (math.atan(dx, -dy) * 256 / math.pi - r(%d) + 256) %% 512 - 256
  return {a=true, left=e < -5, right=e > 5}
end}"""


def pilot(t):
    return DRIVE % (t, S["r_pt"], 10, S["r_px"], S["r_py"], S["r_h"])


def lap(frames=2500):
    """Vueltas completas: circuitos, puntos y tiempo."""
    n = Snes(pilot=pilot(Snes.BOOT + 60)).press(*RACE).wait(200).miss(True).read("c0", "cnt", 1, True)
    for i in range(frames // 100):
        n.wait(96).read(f"s{i}", "r_stage").read(f"p{i}", "r_pt", 2).read(f"t{i}", "r_time").read(f"v{i}", "r_sp", 2)
    n.read("c1", "cnt", 1, True).miss(False).read("score", "g_score", 2).run()
    N = range(frames // 100)
    st, tm = [n.mem[f"s{i}"][0] for i in N], [n.mem[f"t{i}"][0] for i in N]
    print("   etapas", st, "\n   tiempo", tm, "\n   punto", [w(n.mem, f"p{i}") // 2 for i in N], "\n   velocidad", [n.mem[f"v{i}"][1] * 3 for i in N])
    print("   puntaje", w(n.mem, "score") * 10, "cuadros perdidos", n.missed)
    check("pasa de circuito", st[-1] >= 2, True)
    check("suma tiempo y puntos", (any(b > a for a, b in zip(tm, tm[1:])), w(n.mem, "score") > 80), (True, True))
    tempo(n, frames // 100 * 100 + 1)
    # solo mientras carga el circuito nuevo; con Super FX la CPU va a 2.68 MHz y se escapa alguno corriendo
    assert n.missed <= 4 * (st[-1] - 1) + (frames // 200 if FX else 0), n.missed


def rules():
    X, Y = S["r_px"], S["r_py"]
    n = Snes().press(*RACE).wait(20).press("T").wait(190).read("st", "g_st")
    n.poke("r_gap", [255]).poke("r_rgap", [255]).key("A").wait(258).read("max", "r_sp", 2)

    def ahead(k, slot, lane=0):                               # un objeto justo delante del auto (sale mirando hacia arriba)
        n.poke("r_px", [0, 32]).poke("r_py", [0, 160]).poke("r_hd", [0, 0]).poke("r_pt", [0, 0]).poke("r_sp", [0, 63]).poke("r_inv", [0])
        n.poke("r_gap", [255]).poke("r_rgap", [255]).poke("r_time", [40]).poke("r_turbo", [0]).poke(S["o_k"] + 16, [0] * 12).poke("g_score", [0, 0])
        x, y = 8192 + lane * 64, 40960 - 60 * 64
        n.poke(S["o_x"] + slot, [x & 255, x >> 8]).poke(S["o_y"] + slot, [y & 255, y >> 8]).poke(S["o_done"] + slot, [0]).poke(S["o_k"] + slot, [k])

    ahead(1, 16)
    n.wait(28).read("bot", "r_sp", 2).read("inv", "r_inv").wait(5)
    ahead(1, 16, 24)
    n.wait(45).read("esq", "g_score", 2).read("esqv", "r_sp", 2)
    ahead(2, 16)
    n.wait(28).read("oro", "g_score", 2).read("turbo", "r_turbo").wait(60).read("vt", "r_sp", 2)
    ahead(4, 24)
    n.poke(S["o_s"] + 24, [0, 4]).poke(S["o_l"] + 24, [0, 0]).poke(S["o_v"] + 24, [0, 0]).wait(40).read("riv", "r_sp", 2).read("rivk", S["o_k"] + 24)
    ahead(4, 24)
    n.poke(S["o_s"] + 24, [0, 4]).poke(S["o_l"] + 24, [28, 0]).poke(S["o_v"] + 24, [30, 0]).wait(70).read("pasa", "g_score", 2)
    ahead(0, 16)
    n.poke("r_px", [0, 48]).wait(90).read("pasto", "r_sp", 2).poke("r_px", [0, 80]).wait(110).read("vuelve", X, 2)
    n.poke("r_time", [1]).poke("g_score", [77, 0]).key("").wait(140).read("fin", "g_st").read("best", "g_best", 2)
    n.press("A").wait(10).read("otra", "g_st").read("time", "r_time").press("S+R").wait(20).read("sale", "gmode").read("tab", "tab").run()
    m = n.mem
    v = lambda k: m[k][1]
    check("larga y llega a 189 km/h", (m["st"][0], v("max") * 3), (1, 189))
    check("chocar una botella frena", (v("bot") < 25, m["inv"][0] > 0), (True, True))
    check("esquivarla da 10", (w(m, "esq") >= 1, v("esqv")), (True, 63))
    check("la dorada da 100 y turbo", (w(m, "oro") >= 10, m["turbo"][0] > 100, v("vt") > 70), (True, True, True))
    check("chocar un rival frena y el sigue", (v("riv") < 35, m["rivk"][0]), (True, 4))
    check("pasar un rival da 50", w(m, "pasa") >= 5, True)
    check("el pasto frena", v("pasto") <= 21, True)
    check("lejos de la ruta vuelve solo", abs(w(m, "vuelve") - 8192) < 1500, True)
    check("se acaba el tiempo y queda el record", (m["fin"][0], w(m, "best") >= 77), (2, True))
    check("otra carrera y salir", (m["otra"][0], m["time"][0], m["sale"][0], m["tab"][0]), (0, 40, 0, 0))


# apunta al enemigo mas cercano, tira y se acerca
HUNT = """{from=%d, go=function(n)
  local r = function(a) return emu.read16(a, mem) end
  local X, Y, K, S, V = %d, %d, %d, %d, %d
  local best, bd = nil, 1e9
  for i = 2, 16, 2 do
    local k = emu.read(K + i, mem)
    if k > 0 and k < 5 then
      local dx, dy = r(X + i) - r(X), r(Y + i) - r(Y)
      if dx * dx + dy * dy < bd then best, bd = i, dx * dx + dy * dy end
    end
  end
  if not best then return {} end
  local e = (math.atan(r(X + best) - r(X), r(Y) - r(Y + best)) * 256 / math.pi - r(%d) + 256) %% 512 - 256
  return {a=math.abs(e) < 12, left=e < -5, right=e > 5, up=bd > 700 * 700 and n %% 90 < 45, l=n %% 200 < 30}
end}"""


def hunt():
    n = Snes(pilot=HUNT % (Snes.BOOT + 60, S["e_x"], S["e_y"], S["e_k"], S["e_s"], S["e_v"], S["a_h"])).press(*ARENA).wait(40).read("c0", "cnt", 1, True)
    for i in range(18):
        n.wait(98).read(f"hp{i}", "a_hp").read(f"dt{i}", "a_dt")
    n.read("c1", "cnt", 1, True).read("score", "g_score", 2).read("wave", "a_wave").run()
    dt = [n.mem[f"dt{i}"][0] for i in range(18)]
    print("   puntaje", w(n.mem, "score") * 10, "ronda", n.mem["wave"][0], "energia", [n.mem[f"hp{i}"][0] for i in range(18)], "\n   cuadros de video por imagen", dt)
    check("se puede jugar", (w(n.mem, "score") > 10, n.mem["wave"][0] > 1), (True, True))
    tempo(n, 1801)
    check("no baja de 15 imagenes por segundo", max(dt) <= 4, True)


def arena():
    n = Snes().press(*ARENA).wait(20).press("T").wait(20)
    word = lambda a, v: n.poke(a, [v & 255, v >> 8 & 255])

    def foe(k, x, y, slot=2):
        for i in range(2, 18, 2):
            n.poke(S["e_k"] + i, [0])
        word(S["e_x"] + slot, x), word(S["e_y"] + slot, y)
        n.poke(S["e_k"] + slot, [k])

    def me(x=0x400, y=0x900, h=0):
        word(S["e_x"], x), word(S["e_y"], y), word(S["a_h"], h), n.poke("a_hurt", [0]).poke("a_cool", [0]).poke("g_score", [0, 0])

    for k in (1, 2, 3, 4):
        me(), foe(k, 0x400, 0x600), n.poke("a_hp", [50]).wait(8).press("A").wait(8).read(f"k{k}", S["e_k"] + 2).read(f"p{k}", "g_score", 2).read(f"h{k}", "a_hp").wait(20)
    me(), foe(1, 0x640, 0x600)
    n.wait(8).press("A").wait(8).read("lado", S["e_k"] + 2)
    me(0x780, 0xD80), foe(1, 0x780, 0x480)                   # detras de la pared del medio
    n.wait(8).press("A").wait(8).read("pared", S["e_k"] + 2)
    me(), foe(1, 0x400, 0x880), n.poke("a_hp", [50]).wait(12).read("golpe", "a_hp").wait(8).read("golpe2", "a_hp")
    foe(0, 0, 0), me(0x400, 0x180), n.key("U").wait(60).key("").read("muro", S["e_y"], 2)
    me(0x400, 0x900), n.key("r").wait(60).key("").read("costado", S["e_x"], 2).read("costy", S["e_y"], 2)
    me(), n.key("R").wait(60).key("").wait(6).read("giro", "a_h", 2)
    me(), foe(1, 0x400, 0x880), n.poke("a_hp", [5]).poke("g_score", [88, 0]).wait(20).read("fin", "g_st").read("best", "g_best", 2).wait(70).press("A").wait(10)
    n.read("otra", "g_st").read("hp", "a_hp").press("S+R").wait(20).read("sale", "gmode").press("S+L", "A").wait(30).read("vuelve", "gmode").read("rec", 0x706606, 2).run()
    m = n.mem
    check("cada enemigo cae de un tiro", [m[f"k{k}"][0] in (0, 5) for k in (1, 2, 3, 4)], [True] * 4)
    check("puntos", [w(m, f"p{k}") for k in (1, 2, 3, 4)], [1, 2, 10, 3])
    check("la celeste cura", [m[f"h{k}"][0] for k in (1, 4)], [50, 70])
    check("no le da de costado ni a traves de la pared", (m["lado"][0], m["pared"][0]), (1, 1))
    check("golpe, con respiro entre uno y otro", (m["golpe"][0], m["golpe2"][0]), (41, 41))
    check("las paredes frenan", 0x130 <= w(m, "muro") <= 0x15A, True)
    check("paso al costado", (w(m, "costado") > 0x500, abs(w(m, "costy") - 0x900) < 8), (True, True))
    check("giro", 120 < w(m, "giro") < 200, True)
    check("fin, record y otra partida", (m["fin"][0], w(m, "best"), m["otra"][0], m["hp"][0]), (1, 88, 0, 100))
    check("salir y volver a entrar", (m["sale"][0], m["vuelve"][0], w(m, "rec")), (0, 3, 88))


def rays():
    """Las distancias a las paredes, contra un calculo aparte."""
    import math
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
    import arena as art3d
    P = [(0x400, 0x900, 0), (0x4A0, 0x930, 128), (0x780, 0xD80, 77), (0x660, 0x930, 300), (0x4C0, 0xAA0, 430)]
    n = Snes().press(*ARENA).wait(30).press("T").wait(10)
    for i, (x, y, h) in enumerate(P):
        for a, v in ((S["e_x"], x), (S["e_y"], y), (S["a_h"], h)):
            n.poke(a, [v & 255, v >> 8])
        for k in range(2, 18, 2):
            n.poke(S["e_k"] + k, [0])
        n.poke("a_hp", [100]).wait(12).read(f"z{i}", "zbuf", 128)
    n.run()
    bad = tot = 0
    for i, (x, y, h) in enumerate(P):
        z = n.mem[f"z{i}"]
        for c in range(5, 59):
            off = math.atan((c * 4 + 2 - 128) / art3d.FOC)
            near = []
            for o in (-.02, 0, .02):                          # en los bordes vale cualquiera de los dos lados
                a, d = h * math.pi / 256 + off + o, 0.0
                while art3d.MAP[int(y - d * math.cos(a)) >> 8][int(x + d * math.sin(a)) >> 8] == ".":
                    d += 2
                near.append(d * math.cos(off))
            got = z[c * 2] + 256 * z[c * 2 + 1]
            bad += not min(near) * .97 - 12 <= got <= max(near) * 1.03 + 12
            tot += 1
    print(f"   {bad} de {tot} distancias fuera de lugar")
    check("las paredes estan donde dice el mapa", bad <= tot // 50, True)


TESTS = dict(rays=rays, shoot=shoot, full=full, rules=rules, lap=lap, arena=arena, hunt=hunt)
if __name__ == "__main__":
    for t in sys.argv[1:] or TESTS:
        TESTS[t]()
