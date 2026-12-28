#!/usr/bin/env python3
"""T-051: the owner `d` of function/treasury/: the dragon of the Tower of Thorns (function/treasury/gen/thorns/*), called by thorns_dp.py. The common scheme of
T-034 (treasury_dp.py) with its own flight and death. Scores le.tr:
  #d.st       0 over the ridge (invulnerable; or away: nobody near), 1 the fight, 2 dead (storage last_ember:treasury thorns.state); #d.die -1 none, ticks of the death: from its first tick on the
              storage says 2 and #d.won is this fight, so whatever breaks the death off (nobody near, a restart, peaceful) is a victory at once (finish); #d.rest 1 = the dying
              body may still lie in an unloaded chunk (removed as soon as it is there, before vanilla pays its 500)
  #d.on       1 = it is in the world; #d.g its generation, #d.miss seconds it is not found; #d.off 1 = switched off (the bot); #d.n110 / #d.n125 players alive near
  #d.c #d.tk #d.len  the clip it flies (thorns_fly.py), its tick, the tick of its end; storage last_ember:flight; #d.rn #d.rl steps left and ticks of the piece of the circle over the ridge, #d.ph the gametime it was summoned (its steps keep to every 3rd tick from it); #d.k the node; #d.cc nodes passed in the fight
  #d.pj       the strip of the trail of the pass ordered (0 none), #d.pf 1 = it is on its way; #d.wc ticks to the warning, #d.wl ticks of the warning that are left;
              #d.pcd seconds to the next pass, #d.pn passes of this climb; le.thop (player) seconds in the open over y 205
  #d.rt       ticks somebody alive stands on the roof (60 -> the fight), #d.empty seconds nobody is there nor on the stairs of the tier 4 (20 -> back, whole)
  #d.hp #d.hl health in hundredths now / at the last look, #d.half the half (+ 50000), #d.max; #d.br ticks of the fire of the six strips: #d.b_x0..2, #d.b_z0..2 (80..0)
  #d.s        the side of the grip (0 east, 1 south, 2 west, 3 north), #d.bt ticks to the bite; #d.nr1 players on the roof itself, #d.nr seconds without them (2 -> it lets the parapet go);
              #d.nv the same, not begun anew by a grip (5 -> #d.inv 1: invulnerable, no line of health, until somebody is on the roof again)
  #d.pc       ticks two players stand on the stones, #d.pin 0 free, 1 the thorns hold it, 2 held already in this grip
  counted for the tests: #d.fires #d.bites #d.pins #d.grips #d.passes #d.resets #d.lifts"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treasury_dp as T, thorns_plan as PL, thorns_fly as F
from harbor_dp import n, sel, ld


def P(p):
    """a position: a whole number of blocks keeps its `.0` (the game moves a whole x or z half a block to the middle)"""
    return " ".join("%.1f" % v if isinstance(v, float) and v == int(v) else n(v) for v in p)
SUB = "thorns"; NAME = "Терновый"; G = "function last_ember:treasury/gen/thorns/"; TH = "function last_ember:thorns/gen/"
UID = (0x51, 0x70656e00, 0, 0xda60); D = "%08x-%04x-%04x-%04x-%04x%08x" % (UID[0], UID[1] >> 16, UID[1] & 0xffff, UID[2] >> 16, UID[2] & 0xffff, UID[3])      # one UUID for ever: no doubles, found at once, and also while it dies (`@e` finds only the living)
CX, CZ = PL.CX + 0.5, PL.CZ + 0.5; ROOF = F.ROOF
LIVE = "@e[type=minecraft:player,gamemode=!spectator,gamemode=!creative"
SAY = "Терн шевельнулся. Ждёт второго."
OFFS = {0: -4, 1: 0, 2: 4}
SN, PIECES = 3, [9, 8, 9, 8]                                                                # the circle over the ridge: ticks of a step, steps of the pieces of a quarter


def box(x1, y1, z1, x2, y2, z2):      # real corners (a hit box that touches it counts)
    return "x=%s,y=%s,z=%s,dx=%s,dy=%s,dz=%s" % (n(x1), n(y1), n(z1), n(x2 - x1 - 1), n(y2 - y1 - 1), n(z2 - z1 - 1))
def feet(x1, y1, z1, x2, y2, z2): return box(x1 + 0.3, y1, z1 + 0.3, x2 - 0.3, y2, z2 - 0.3)      # the middle of the player inside
def strip_box(ax, k):
    o = OFFS[k]; a, b = o - 2, o + 3; c = PL.CX if ax == "z" else PL.CZ; w = (c + a, c + b)
    return feet(w[0], ROOF, PL.CZ - 6, w[1], ROOF + 4, PL.CZ + 7) if ax == "z" else feet(PL.CX - 6, ROOF, w[0], PL.CX + 7, ROOF + 4, w[1])
STRIPS = [(a, k) for a in "xz" for k in range(3)]


def trail_boxes(rows):
    """the cells of the rows and one more to each side, joined where they make one box"""
    out = []
    for r in rows:
        xs = [c[0] for c in r["cells"]]; zs = [c[1] for c in r["cells"]]; b = [min(xs), max(xs), min(zs), max(zs), r["feet"], r["feet"]]
        if out and max(out[-1][5], b[5]) - min(out[-1][4], b[4]) <= 4 and (out[-1][:2] == b[:2] or out[-1][2:4] == b[2:4]): q = out[-1]; q[0:6] = [min(q[0], b[0]), max(q[1], b[1]), min(q[2], b[2]), max(q[3], b[3]), min(q[4], b[4]), max(q[5], b[5])]
        else: out.append(b)
    return [feet(b[0] - 1, b[4] - 1, b[2] - 1, b[1] + 2, b[5] + 4, b[3] + 2) for b in out]


def flights(C, w, evs):
    """the ready flight of every clip: every second tick the point, the speed that carries it to the next one and the yaw (0.6 to and fro: the
    neck stays straight). Every second time the phase goes 7 -> 10 before that (`place`): its target starts anew, else it would turn back to an old one; not
    every time, because one more write to the dragon costs 0.25 ms. Air 299 is a synced value: the server sends the place at once, not every third tick. Files of 8 points (`fly/<clip>_<n>`), the right one
    by a macro (fly/go): the profiler showed that the commands that only look for the point cost more than the point. evs = {clip: [(tick, command)]}.
    The circle over the ridge is not here (ring_*): nobody is near it there"""
    ids = {name: i for i, name in enumerate(C)}
    for name, c in C.items():
        if name == "R": continue
        p = [(x + CX, y, z + CZ) for x, y, z in c["pts"]]; yw = F.yaws(c); N = c["n"]; st = range(0, N, 2); ev = sorted((2 * (t // 2), q) for t, q in evs.get(name, []))
        for b in range((len(st) + 7) // 8):
            ls = []
            for t in st[b * 8:b * 8 + 8]:
                d = [p[t + 1][i] - p[t][i] for i in range(3)]; h = math.hypot(d[0], d[2]) or 1; s = 0.6 if (t // 2) % 2 else -0.6
                ls += ["execute if score #d.tk le.tr matches %d run %s" % (t, q) for a, q in ev if a == t]
                ls.append("execute if score #d.tk le.tr matches %d run return run data merge entity @s {DragonPhase:10,Air:299s,HurtTime:10s,sitting_damage_received:0f,Pos:[%.2fd,%.2fd,%.2fd],Motion:[%.3fd,%.3fd,%.3fd],Rotation:[%.1ff,0f]}"
                          % (t, *p[t], d[0] + .02 * d[0] / h, d[1], d[2] + .02 * d[2] / h, (yw[t] + s + 180) % 360 - 180))
            w("fly/%s_%d" % (name.lower(), b), "the clip %s (%d ticks), part %d" % (name, N, b), ls)
        assert all(a < N for a, _ in ev), name
    w("fly/go", "macro c b: the part of the clip", ["$function last_ember:treasury/gen/thorns/fly/$(c)_$(b)"])
    return ids


def ring(C, w, R):
    """the circle over the ridge: 408 ticks in steps of SN, 16 pieces. The phase 6 has no target of its own while no player is within 20 (and 10 up or down) of
    it, so nothing moves it but us: one plain tp a step along its own heading (steps of 3 stutter on the client, of 2 do not)"""
    p = [(x + CX, y, z + CZ) for x, y, z in C["R"]["pts"]]; turn = 360 * SN / F.RT; step = 2 * F.RR * math.sin(math.radians(turn / 2)); L = []; at = 0; W = {}
    for i in range(16):
        k = (PIECES if i // 4 % 2 == 0 else PIECES[::-1])[i % 4]; a, b, q = p[at], p[at + SN * k], p[at + SN]; yaw = (F.yaw_of((q[0] - a[0], 0, q[2] - a[2])) + 180) % 360 - 180; y = "%.3f" % ((b[1] - a[1]) / k); W[y] = 1
        L.append("execute if score #d.tk le.tr matches %d run return run %sring_p%d" % (at, G, i))
        w("ring_p%d" % i, "the piece %d of the circle over the ridge" % i, (["data modify entity @s DragonPhase set value 10", "data merge entity @s {DragonPhase:6,HurtTime:10s,sitting_damage_received:0f,Motion:[0d,0d,0d]}"] if i % 2 == 0 else []) +
          ["tp @s %.2f %.2f %.2f %.2f 0" % (*a, yaw), 'data modify storage last_ember:flight y set value "%s"' % y, "scoreboard players set #d.rn le.tr %d" % k, "scoreboard players set #d.rl le.tr %d" % (SN * k)])
        at += SN * k
    assert at == F.RT and len(W) <= 8, (at, W)
    w("ring_set", "as the dragon: at the start of a piece of the circle over the ridge; the phase starts anew every 2 pieces (it would end after 100 ticks)", L)
    w("ring_go", "as the dragon: from a flight onto the circle. The server tells the clients where it is every 3rd tick of its life (#d.ph): the steps keep to these ticks, off them the client sees it stutter",
      ["schedule clear last_ember:treasury/gen/thorns/drive", "%sring_set" % G, "execute store result score #d.b le.tr run time query gametime", "scoreboard players operation #d.b le.tr -= #d.ph le.tr", "scoreboard players operation #d.b le.tr %%= #%d le.tr" % SN,
       "execute if score #d.b le.tr matches 0 run return run schedule %sring 3t replace" % G, "execute if score #d.b le.tr matches 1 run return run schedule %sring 2t replace" % G, "schedule %sring 4t replace" % G])
    w("ring", "every step on the circle over the ridge (its own clock: nothing else to look at)", ["schedule %sring %dt replace" % (G, SN), "execute in minecraft:overworld as %s at @s run %sring_step with storage last_ember:flight" % (D, G), "scoreboard players remove #d.rn le.tr 1", "execute if score #d.rn le.tr matches ..0 in minecraft:overworld as %s at @s run %sring_next" % (D, G)])
    w("ring_step", "macro y (8 values: the game keeps them ready): a step of the circle", ["$tp @s ^ ^$(y) ^-%.4f ~%.4f ~" % (step, turn)])
    w("ring_next", "as the dragon: a piece is over", ["scoreboard players operation #d.tk le.tr += #d.rl le.tr", "scoreboard players remove #d.ro le.tr 23", "%sridge" % G, "execute if score #d.st le.tr matches 1 run %sbar" % G, "execute if score #d.tk le.tr >= #d.len le.tr run %snext" % G, "execute if score #d.c le.tr matches %d run return run %sring_set" % (R, G), "schedule clear last_ember:treasury/gen/thorns/ring", "schedule %sdrive 2t replace" % G, "%splace" % G])


def run(m):
    keep = T.HDR; T.HDR = "# generated by tools/build/thorns_dragon.py (T-051) - do not edit: "
    try: owner(m)
    finally: T.HDR = keep


def owner(m):
    T.clean(SUB); T.clean(SUB + "/fly"); os.makedirs(os.path.join(T.GEN, SUB, "fly"), exist_ok=True); C = F.clips(); S = F.strips()
    wr = lambda name, doc, L: T.write(SUB, name, doc, "\n".join(L).replace("%", "%"))
    iron = m["iron"]; top = [m["c"][0] + 0.5, ROOF + 1, m["c"][1] + 0.5]
    ROOFB = box(PL.CX - 6, ROOF, PL.CZ - 6, PL.CX + 7, ROOF + 8, PL.CZ + 7); q4 = [f for f in m["flights"] if f["feet"] >= 283]
    STAIR = sel([min(min(f["x"]) for f in q4), 283, min(min(f["z"]) for f in q4), max(max(f["x"]) for f in q4), 295, max(max(f["z"]) for f in q4)])
    T.common(SUB, "d", SUB, NAME, "Тихо.", [*iron, "minecraft:iron_door"], "minecraft:air", "minecraft:block.iron_door.open", top, ROOFB, ROOFB, 0, "", ("r2", "Ring Mountains"))
    paid = "execute as @e[type=minecraft:player,tag=le.trp_d] if score @s le.trf_d = #d.won le.tr at @s run %spay" % G
    wr("pay", "as/at a living player of the fight that killed it (now, after his respawn, when back): 7 levels and 2 Trophies of the Ring Mountains (no free slot: at the feet)", ["tag @s remove le.trp_d", "scoreboard players set @s le.trf_d -1", "scoreboard players add #d.paid le.tr 1", "xp add @s 7 levels"] + ['function last_ember:give/loot {table:"last_ember:contract/trophy_r2",need:1}'] * 2)
    wr("won", "«%s» is dead (the end of its dying, or it was broken off): the door, the line, the reward (sec pays the dead and the absent)" % NAME, ["scoreboard players operation #d.won le.tr = #d.fight le.tr", "scoreboard players set #d.st le.tr 2", "scoreboard players set #d.die le.tr -1", "%ssave" % G, "%sunlock" % G,
        'execute positioned %s run title @a[distance=..48] actionbar {"text":"Тихо.","color":"gray","italic":true}' % P(top), paid])
    wr("finish", "its death is broken off (nobody alive near, peaceful, switched off, lost): the victory counts at once", ["%sclear" % G, "%swon" % G])
    wr("remove", "the body, dying or not (@e does not see a dying one)", ["kill %s" % D, "scoreboard players set #d.rest le.tr 0"])
    wr("unlock", "the iron door of the chambers opens for ever (the dragon is dead, or the difficulty is peaceful)", ["execute unless loaded %d %d %d run return 0" % tuple(iron), "execute if block %d %d %d minecraft:iron_door[open=true] run return 0" % tuple(iron),
        "setblock %d %d %d minecraft:iron_door[facing=south,half=upper,hinge=left,open=true,powered=false]" % (iron[0], iron[1] + 1, iron[2]), "setblock %d %d %d minecraft:iron_door[facing=south,half=lower,hinge=left,open=true,powered=false]" % tuple(iron),
        "execute positioned %s run playsound minecraft:block.iron_door.open block @a[distance=..32] ~ ~ ~ 1.2 0.7" % P([iron[0] + .5, iron[1] + 1, iron[2] + .5])])
    wr("lock", "TEST (thorns/gen/reset): the iron door is shut again", ["setblock %d %d %d minecraft:iron_door[facing=south,half=upper,hinge=left,open=false,powered=false]" % (iron[0], iron[1] + 1, iron[2]), "setblock %d %d %d minecraft:iron_door[facing=south,half=lower,hinge=left,open=false,powered=false]" % tuple(iron)])
    ids = {q: i for i, q in enumerate(C)}; evs = {}
    for q, c in C.items():
        if q[0] in "ABH": evs[q] = [(t, "execute if score #d.st le.tr matches 1 run %s%s" % (G, e)) for t, e in c["ev"]]
        if q[0] == "D":
            j = int(q[2]); order = (0, 1, 2) if q[1] == "s" else (2, 1, 0); evs[q] = [(t, "execute if score #d.st le.tr matches 0 run %sburn_%d_%d" % (G, j, i)) for (t, _), i in zip(c["ev"], order)] + [(c["ev"][2][0] + 2, "scoreboard players set #d.pj le.tr 0")]
    flights(C, wr, evs); ring(C, wr, ids["R"])
    LEN = {q: c["n"] for q, c in C.items()}
    # ------------------------------------------------------------------ the clock: every second tick while it is in the world
    wr("drive", "every second tick while the dragon is in the world and not on the circle over the ridge (ring)", ["execute unless score #d.on le.tr matches 1 run return 0", "schedule %sdrive 2t replace" % G, "execute in minecraft:overworld as %s at @s run %sstep" % (D, G)])
    clip = lambda q: ["scoreboard players set #d.c le.tr %d" % ids[q], "scoreboard players set #d.tk le.tr 0", "scoreboard players set #d.len le.tr %d" % LEN[q], 'data modify storage last_ember:flight c set value "%s"' % q.lower()]
    for q in C:
        if q not in "RC": wr("go/" + q.lower(), "the clip %s begins" % q, clip(q))
    for k in range(4):
        wr("go/r%d" % k, "on the circle over the ridge from its node %d" % k, ["scoreboard players set #d.c le.tr %d" % ids["R"], "scoreboard players set #d.k le.tr %d" % k, "scoreboard players set #d.tk le.tr %d" % (F.RT // 4 * k), "scoreboard players set #d.len le.tr %d" % (F.RT // 4 * (k + 1)), "scoreboard players set #d.pf le.tr 0"])
        wr("go/c%d" % k, "on the circle of the fight from its node %d" % k, ["scoreboard players set #d.c le.tr %d" % ids["C"], "scoreboard players set #d.k le.tr %d" % k, "scoreboard players set #d.tk le.tr %d" % (40 * k), "scoreboard players set #d.len le.tr %d" % (40 * k + 40), 'data modify storage last_ember:flight c set value "c"'])
    GRIP = 90
    wr("step", "as the dragon at itself, every second tick: the end of the clip, the point, what the clip brings", ["execute if score #d.die le.tr matches 0.. run return run %sdying" % G, "scoreboard players add #d.tk le.tr 2", "execute if score #d.tk le.tr >= #d.len le.tr run %snext" % G, "%splace" % G])
    wr("place", "as the dragon at itself: on the point of its clip (its fires are in fly/*), then the ridge or the fight", ["execute if score #d.c le.tr matches %d..%d run return run %sgrip" % (GRIP, GRIP + 3, G), "execute if score #d.c le.tr matches %d run return run %sring_go" % (ids["R"], G),
        "scoreboard players add #d.fl le.tr 1", "execute if score #d.fl le.tr matches 2.. run scoreboard players set #d.fl le.tr 0", "execute if score #d.fl le.tr matches 0 run data modify entity @s DragonPhase set value 7",
        "execute store result storage last_ember:flight b int 0.0625 run scoreboard players get #d.tk le.tr", "%sfly/go with storage last_ember:flight" % G, "execute if score #d.st le.tr matches 1 run return run %sfight" % G, "execute if score #d.pj le.tr matches 1.. run %spass_clocks" % G, "%sridge" % G])
    wr("pass_clocks", "while a pass is ordered", ["execute if score #d.wc le.tr matches 1.. run %spass_clock" % G, "execute if score #d.wl le.tr matches 1.. run %spass_shade" % G])
    wr("next", "the clip is over: what comes after it", ["execute if score #d.c le.tr matches %d run return run %snode_r" % (ids["R"], G), "execute if score #d.c le.tr matches %d run return run %snode_c" % (ids["C"], G), "execute if score #d.c le.tr matches %d..%d run return run %sgrip_end" % (GRIP, GRIP + 3, G)] +
       ["execute if score #d.c le.tr matches %d if score #d.pj le.tr matches %d run return run %sgo/d%s%d" % (ids["E%d" % k], j, G, "s" if k < 2 else "n", j) for k in range(4) for j in (1, 2, 3)] +
       ["execute if score #d.c le.tr matches %d run return run %sgo/r2" % (ids[q], G) for q in C if q[0] == "D"] + ["execute if score #d.c le.tr matches %d run return run %sfight_node%d" % (ids["F%d" % k], G, (k + 1) % 4) for k in range(4)] +
       ["execute if score #d.c le.tr matches %d run return run %sgo/r%d" % (ids["G%d" % k], G, (k + 1) % 4) for k in range(4)] + ["execute if score #d.c le.tr matches %d run return run %sgrip_%d" % (ids["%s%d" % (q, k)], G, C["%s%d" % (q, k)]["side"]) for q in "ABH" for k in range(4)] +
       ["execute if score #d.c le.tr matches %d run return run %sfight_node%d" % (ids["X%d" % s], G, (s + 2) % 4) for s in range(4)] + ["%sgo/r3" % G])
    wr("node_r", "a node of the circle over the ridge (every 5 s): the fight, a pass ordered, or on", ["scoreboard players add #d.k le.tr 1", "execute if score #d.k le.tr matches 4.. run scoreboard players set #d.k le.tr 0"] +
       ["execute if score #d.st le.tr matches 1 if score #d.k le.tr matches %d run return run %sgo/f%d" % (k, G, k) for k in range(4)] + ["execute if score #d.pj le.tr matches 1.. if score #d.k le.tr matches %d run return run %spass_go%d" % (k, G, k) for k in range(4)] +
       ["execute if score #d.k le.tr matches %d run return run %sgo/r%d" % (k, G, k) for k in range(4)])
    # ------------------------------------------------------------------ over the ridge
    for k in range(4):
        fam = "s" if k < 2 else "n"; L = ["%sgo/e%d" % (G, k), "scoreboard players set #d.pf le.tr 1"]
        for j in (1, 2, 3): L.append("execute if score #d.pj le.tr matches %d run scoreboard players set #d.wc le.tr %d" % (j, max(2, 2 * round((LEN["E%d" % k] + C["D%s%d" % (fam, j)]["ev"][0][0] - F.TRAIL_WARN) / 2))))
        wr("pass_go%d" % k, "from the node %d to the pass ordered; the warning comes 4.5 s before the fire" % k, L)
    wr("pass_clock", "the last ticks before the warning", ["scoreboard players remove #d.wc le.tr 2", "execute if score #d.wc le.tr matches 1.. run return 0", "execute if score #d.st le.tr matches 1 run return 0", "scoreboard players set #d.wl le.tr %d" % F.TRAIL_WARN, "scoreboard players add #d.passes le.tr 1",
        "execute as @a[x=%d,y=170,z=%d,dx=140,dy=150,dz=160] at @s run playsound minecraft:entity.ender_dragon.growl hostile @s ~ ~12 ~ 2 0.8" % (PL.CX - 80, PL.CZ - 50), "%sph_leave" % TH])
    wr("pass_shade", "4.5 s before the fire: every half a second a dark band along the strip", ["execute if score #d.st le.tr matches 1 run return run scoreboard players set #d.wl le.tr 0", "scoreboard players remove #d.wl le.tr 2", "scoreboard players operation #d.a le.tr = #d.wl le.tr", "scoreboard players operation #d.a le.tr %= #10 le.tr", "execute unless score #d.a le.tr matches 0 run return 0"] +
       ["execute if score #d.pj le.tr matches %d run return run %sshade_%d" % (j, G, j) for j in (1, 2, 3)])
    alive = LIVE + ",x=%d,y=200,z=%d,dx=50,dy=56,dz=75]" % (PL.CX - 45, PL.CZ - 5); trail = [sum(([*c, r["feet"]] for c in r["cells"]), []) for r in S[0]["rows"]]
    for j, q in enumerate(S, 1):
        R = q["rows"]; mid = lambda r: (sum(c[0] for c in r["cells"]) / len(r["cells"]) + .5, r["feet"], sum(c[1] for c in r["cells"]) / len(r["cells"]) + .5)
        wr("shade_%d" % j, "the shadow over the strip %d" % j, ["particle minecraft:%s %s 0.9 0.15 0.9 0.01 %d force @a[distance=..64]" % (("large_smoke", P((float(mid(r)[0]), float(mid(r)[1] + .4), float(mid(r)[2]))), 5) if i % 2 else ("dust{color:[0.05,0.03,0.06],scale:3.0}", P((mid(r)[0], mid(r)[1] + .3, mid(r)[2])), 7)) for i, r in enumerate(R)])
        B = trail_boxes(R); wr("in_strip_%d" % j, "1 = @s stands on the trail (one cell to each side) in the strip %d" % j, ["execute if entity @s[%s] run return 1" % b for b in B] + ["return 0"])
        th = [R[:len(R) // 3 + 1], R[len(R) // 3 + 1:2 * len(R) // 3], R[2 * len(R) // 3:]]
        for i, part in enumerate(th): wr("in_strip_%d_%d" % (j, i), "the third %d of it" % i, ["execute if entity @s[%s] run return 1" % b for b in trail_boxes(part)] + ["return 0"])
        for i, part in enumerate(th):
            wr("burn_%d_%d" % (j, i), "the fire over the third %d of the strip %d: 5 and the Burn to those in the open; no push" % (i, j), ["particle minecraft:flame %s 1.1 0.5 1.1 0.04 30 force @a[distance=..64]" % P((mid(r)[0], mid(r)[1] + .8, mid(r)[2])) for r in part] +
               ["particle minecraft:dragon_breath %s 1 3 1 0.02 14 force @a[distance=..64]" % P((mid(r)[0], mid(r)[1] + 4, mid(r)[2])) for r in part[::2]] + ["execute positioned %s run playsound minecraft:entity.ender_dragon.shoot hostile @a[distance=..64] ~ ~ ~ 3 0.7" % P(mid(part[len(part) // 2])),
                "execute as %s if function last_ember:treasury/gen/thorns/in_strip_%d_%d unless function last_ember:treasury/gen/thorns/in_shelter at @s run %sburnt" % (alive, j, i, G)])
    wr("in_shelter", "1 = @s stands in one of the shelters of the trail", ["execute if entity @s[%s] run return 1" % feet(b["box"][0], b["box"][1] - .5, b["box"][2], b["box"][3] + 1, b["box"][4] + 1, b["box"][5] + 1) for b in m["shelters"]] + ["return 0"])
    wr("burnt", "as a player at himself: the fire of the pass over the trail", ["damage @s 5 minecraft:in_fire", "function last_ember:wound/burn", "scoreboard players add #d.hits le.tr 1"])
    wr("ridge", "every second tick over the ridge: its roar every 15..25 s", ["scoreboard players remove #d.ro le.tr 2", "execute if score #d.ro le.tr matches 1.. run return 0", "execute store result score #d.ro le.tr run random value 300..500",
        "playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..160] ~ ~ ~ 9 0.9"])
    # ------------------------------------------------------------------ the fight: the start
    wr("roof", "the players alive on the roof (feet on it, not on the stairs under the opening nor in a jump over them): tag le.thr, #d.nr1 their number", ["tag @a[tag=le.thr] remove le.thr", "execute as %s,%s] at @s positioned ~ %d ~ if entity @s[distance=..2.1] positioned ~ %d ~ unless block ~ ~ ~ minecraft:air run tag @s add le.thr" % (LIVE, ROOFB, ROOF + 2, ROOF - 1),
        "execute store result score #d.nr1 le.tr if entity @a[tag=le.thr]"])
    wr("loop5", "every 5 ticks (treasury/loop): a player alive 3 s on the roof while it circles over the ridge -> the fight", ["execute if score #d.rest le.tr matches 1 if score #d.on le.tr matches 0 if entity %s run %sremove" % (D, G), "execute unless score #d.on le.tr matches 1 run return 0", "execute unless score #d.st le.tr matches 0 run return 0", "execute if score #d.off le.tr matches 1 run return 0",
        "execute in minecraft:overworld unless entity @a[%s,limit=1] run return run scoreboard players set #d.rt le.tr 0" % ROOFB, "execute in minecraft:overworld run %sroof" % G, "execute if score #d.nr1 le.tr matches 0 run return run scoreboard players set #d.rt le.tr 0", "scoreboard players add #d.rt le.tr 5",
        "execute if score #d.rt le.tr matches 60.. in minecraft:overworld run %swake" % G])
    wr("wake", "the fight: true health 120 + 180 per player on the roof, 520 at most (T-055; + 500: its own death; vanilla ends at 1024); it comes from the next node of its circle", ["execute unless entity %s run return 0" % D, "%sroof" % G, "scoreboard players operation #d.n le.tr = #d.nr1 le.tr", "execute if score #d.n le.tr matches ..0 run scoreboard players set #d.n le.tr 1",
        "scoreboard players operation #d.a le.tr = #d.n le.tr", "scoreboard players operation #d.a le.tr *= #180 le.tr", "scoreboard players add #d.a le.tr 620", "execute if score #d.a le.tr matches 1021.. run scoreboard players set #d.a le.tr 1020", "execute store result storage last_ember:treasury hp.max int 1 run scoreboard players get #d.a le.tr", "execute store result storage last_ember:treasury hp.hp int 1 run scoreboard players get #d.a le.tr",
        "execute as %s run function last_ember:treasury/set_hp with storage last_ember:treasury hp" % D, "execute as %s run data merge entity @s {Invulnerable:0b}" % D, "scoreboard players operation #d.max le.tr = #d.a le.tr", "scoreboard players remove #d.max le.tr 500", "scoreboard players operation #d.max le.tr *= #100 le.tr",
        "scoreboard players operation #d.half le.tr = #d.max le.tr", "scoreboard players operation #d.half le.tr /= #2 le.tr", "scoreboard players add #d.half le.tr 50000", "scoreboard players operation #d.hl le.tr = #d.max le.tr", "scoreboard players add #d.hl le.tr 50000", "scoreboard players operation #d.hp le.tr = #d.hl le.tr",
        "scoreboard players set #d.st le.tr 1", "scoreboard players add #d.fight le.tr 1"] + ["scoreboard players set #d.%s le.tr 0" % k for k in ("t", "rt", "empty", "nr", "nv", "inv", "pc", "pin", "br", "wc", "wl") + tuple("b_%s%d" % q for q in STRIPS)] + ["scoreboard players set #d.die le.tr -1", "execute if score #d.pf le.tr matches 0 run scoreboard players set #d.pj le.tr 0", "%sph_leave" % TH,
        "execute positioned %s run playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..80] ~ ~8 ~ 5 0.6" % P(top), "%ssave" % G])
    # ------------------------------------------------------------------ the fight: its circle
    for k in range(4): wr("fight_node%d" % k, "back on the circle of the fight at its node %d" % k, ["scoreboard players set #d.cc le.tr 0", "%sgo/c%d" % (G, k)])
    L = ["scoreboard players add #d.k le.tr 1", "execute if score #d.k le.tr matches 4.. run scoreboard players set #d.k le.tr 0"] + ["execute unless score #d.st le.tr matches 1 if score #d.k le.tr matches %d run return run %sgo/g%d" % (k, G, k) for k in range(4)]
    L += ["scoreboard players add #d.cc le.tr 1", "%sroof" % G, "execute if score #d.cc le.tr matches 4.. if score #d.nr1 le.tr matches 1.. run return run %sattack" % G] + ["execute if score #d.k le.tr matches %d run return run %sgo/c%d" % (k, G, k) for k in range(4)]
    wr("node_c", "a node of the circle of the fight (every 2 s): after a whole round (8 s) the two passes - while somebody stands on the roof itself", L)
    wr("attack", "the two passes: the crossing pair from the half of its health on, else one of two kinds", ["execute store result score #d.a le.tr run random value 0..1", "execute if score #d.hp le.tr <= #d.half le.tr run scoreboard players set #d.a le.tr 2"] +
       ["execute if score #d.a le.tr matches %d if score #d.k le.tr matches %d run return run %sgo/%s%d" % (i, k, G, q, k) for i, q in enumerate("abh") for k in range(4)])
    def spots(a, k, dy, step=2):
        o = OFFS[k]
        return [P((CX + u, ROOF + dy, CZ + v) if a == "z" else (CX + v, ROOF + dy, CZ + u)) for u in (o - 1.7, o, o + 1.7) for v in range(-6, 7, step)]
    for a, k in STRIPS:
        s = "%s%d" % (a, k)
        wr("warn_" + s, "1.5 s before the fire: the roar and the smoke over the strip %s (5 wide)" % s, ["scoreboard players set #d.w_%s le.tr 30" % s, "scoreboard players set #d.warn le.tr 32", "execute positioned %s run playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..64] ~ ~6 ~ 4 1.1" % P(top), "%ssmoke_%s" % (G, s)])
        wr("smoke_" + s, "the smoke of the strip %s: pale, the roof is black" % s, ["particle minecraft:white_smoke %s 0.6 0.05 0.6 0.012 6 force @a[distance=..48]" % q for q in spots(a, k, .3)] + ["particle minecraft:dust{color:[0.72,0.3,0.8],scale:2.5} %s 0.6 0.02 0.6 0 2 force @a[distance=..48]" % q for q in spots(a, k, .1)])
        B = strip_box(a, k); who = "execute as %s,%s] at @s positioned ~ %d ~ if entity @s[distance=..2.1] at @s run " % (LIVE, B, ROOF + 2)
        wr("fire_" + s, "the fire over the strip %s: 8 and the Burn, then 4 s of its breath" % s, ["scoreboard players add #d.fires le.tr 1", "scoreboard players set #d.b_%s le.tr 80" % s, "scoreboard players set #d.br le.tr 82", "execute positioned %s run playsound minecraft:entity.ender_dragon.shoot hostile @a[distance=..64] ~ ~4 ~ 4 0.6" % P(top)] +
           ["particle minecraft:flame %s 0.5 0.6 0.6 0.05 12 force @a[distance=..64]" % q for q in spots(a, k, .8)] + ["particle minecraft:dragon_breath %s 0.5 1.6 0.6 0.02 8 force @a[distance=..64]" % q for q in spots(a, k, 3, 3)] + [who + G + "scorch"])
        wr("breath_" + s, "every half a second for 4 s: the breath on the strip %s, 2 a second" % s, ["scoreboard players remove #d.b_%s le.tr 10" % s] + ["particle minecraft:dragon_breath %s 0.9 0.1 0.7 0.01 14 force @a[distance=..48]" % q for q in spots(a, k, .2)] +
           ["execute if score #d.b_%s le.tr matches 60 run %sbreathe_%s" % (s, G, s), "execute if score #d.b_%s le.tr matches 40 run %sbreathe_%s" % (s, G, s), "execute if score #d.b_%s le.tr matches 20 run %sbreathe_%s" % (s, G, s), "execute if score #d.b_%s le.tr matches 0 run %sbreathe_%s" % (s, G, s)])
        wr("breathe_" + s, "2 to everybody alive in the strip %s" % s, [who + "damage @s 2 minecraft:dragon_breath"])
    wr("scorch", "as a player at himself: the fire of a pass over the roof", ["damage @s 8 minecraft:in_fire", "function last_ember:wound/burn", "scoreboard players add #d.hits le.tr 1"])
    # ------------------------------------------------------------------ the fight: every second tick
    wr("fight", "every second tick of the fight", ["scoreboard players add #d.t le.tr 2", "execute if score #d.t le.tr matches 10.. run scoreboard players set #d.t le.tr 0", "execute if score #d.warn le.tr matches 1.. run %swarning" % G,
        "execute if score #d.br le.tr matches 1.. if score #d.t le.tr matches 0 run %sbreath" % G, "execute if score #d.t le.tr matches 2 run return run %shealth" % G, "execute if score #d.t le.tr matches 6 run return run %shealth" % G, "execute if score #d.t le.tr matches 8 run %sstones" % G])
    wr("warning", "the smoke of the warned strips every 6 ticks", ["scoreboard players remove #d.warn le.tr 2", "scoreboard players operation #d.b le.tr = #d.warn le.tr", "scoreboard players operation #d.b le.tr %= #6 le.tr", "execute unless score #d.b le.tr matches 0 run return 0"] +
       [l for a, k in STRIPS for l in ("execute if score #d.w_%s%d le.tr matches 1.. run %ssmoke_%s%d" % (a, k, G, a, k), "execute if score #d.w_%s%d le.tr matches 1.. run scoreboard players remove #d.w_%s%d le.tr 6" % (a, k, a, k))])
    wr("breath", "every half a second while a strip burns", ["scoreboard players remove #d.br le.tr 10"] + ["execute if score #d.b_%s%d le.tr matches 1.. run %sbreath_%s%d" % (a, k, G, a, k) for a, k in STRIPS])
    wr("health", "as the dragon, every 4..6 ticks: its health; while the thorns hold it every blow counts one and a half", ["execute if score #d.inv le.tr matches 1 run %sshield_look" % G, "execute store result score #d.hp le.tr run data get entity @s Health 100", "execute if score #d.pin le.tr matches 1 if score #d.hp le.tr < #d.hl le.tr run %smore" % G, "scoreboard players operation #d.hl le.tr = #d.hp le.tr",
        "execute if score #d.hp le.tr matches ..50000 run return run %sdie_start" % G, "scoreboard players remove #d.bar le.tr 5", "execute if score #d.bar le.tr matches ..0 run %sbar" % G])
    wr("shield_on", "5 s nobody on the roof itself (the stairs are a breather, no firing post): invulnerable, its line goes out; the fight goes on", ["scoreboard players set #d.inv le.tr 1", "execute as %s run data merge entity @s {Invulnerable:1b}" % D, "execute positioned %s run title @a[distance=..56] actionbar \"\"" % P(top)])
    wr("shield_look", "every 4..6 ticks while it is so: somebody on the roof again?", ["execute in minecraft:overworld run %sroof" % G, "execute if score #d.nr1 le.tr matches 1.. run %sshield_off" % G])
    wr("shield_off", "somebody is on the roof again: vulnerable, its line comes back at once", ["scoreboard players set #d.inv le.tr 0", "scoreboard players set #d.nv le.tr 0", "scoreboard players set #d.bar le.tr 0", "execute as %s run data merge entity @s {Invulnerable:0b}" % D])
    wr("more", "held by the thorns: half of the last blows once more", ["scoreboard players operation #d.b le.tr = #d.hl le.tr", "scoreboard players operation #d.b le.tr -= #d.hp le.tr", "scoreboard players operation #d.b le.tr /= #2 le.tr", "scoreboard players operation #d.hp le.tr -= #d.b le.tr",
        "execute if score #d.hp le.tr matches ..100 run scoreboard players set #d.hp le.tr 100", "execute store result entity @s Health float 0.01 run scoreboard players get #d.hp le.tr"])
    wr("bar", "once a second: its name and health over the hotbar (a line of the stones stays 2 s)", ["scoreboard players set #d.bar le.tr 20", "execute if score #d.inv le.tr matches 1 run return 0", "execute if score #d.say le.tr matches 1.. run return run scoreboard players remove #d.say le.tr 1", "scoreboard players operation #d.b le.tr = #d.hp le.tr", "scoreboard players remove #d.b le.tr 50000", "scoreboard players operation #d.b le.tr *= #20 le.tr", "scoreboard players operation #d.b le.tr /= #d.max le.tr"] +
       ["execute if score #d.b le.tr matches %s run return run execute positioned %s run title @a[distance=..56] actionbar [{\"text\":\"%s  \",\"color\":\"dark_red\"},{\"text\":\"%s\",\"color\":\"red\"},{\"text\":\"%s\",\"color\":\"dark_gray\"}]" % (i if i < 20 else "20..", P(top), NAME, "▌" * max(1, i), "▌" * (20 - max(1, i))) for i in range(21)])
    # ------------------------------------------------------------------ the grip
    for s, (dx, dz) in enumerate(F.SIDES):
        p = (CX + dx * F.GRIP, F.HOLD, CZ + dz * F.GRIP); y = (F.yaw_of((-dx, 0, -dz)) + 180) % 360 - 180; bite = (CX + dx * 4.5, ROOF, CZ + dz * 4.5)
        wr("grip_%d" % s, "it takes hold of the parapet, side %d: 8 s, 6 s from the half on" % s, ["scoreboard players set #d.c le.tr %d" % (GRIP + s), "scoreboard players set #d.s le.tr %d" % s, "scoreboard players set #d.tk le.tr 0", "scoreboard players set #d.len le.tr 160", "execute if score #d.hp le.tr <= #d.half le.tr run scoreboard players set #d.len le.tr 120",
            "scoreboard players set #d.bt le.tr 60", "scoreboard players set #d.pin le.tr 0", "scoreboard players set #d.pc le.tr 0", "scoreboard players set #d.nr le.tr 0", "scoreboard players add #d.grips le.tr 1", "execute unless score #d.st le.tr matches 1 run return run scoreboard players set #d.len le.tr 0",
            "execute positioned %s run playsound minecraft:block.polished_blackstone.break hostile @a[distance=..40] ~ ~ ~ 3 0.5" % P((CX + dx * 7, ROOF + 1, CZ + dz * 7)), "execute positioned %s run particle minecraft:block{block_state:\"minecraft:polished_blackstone_bricks\"} ~ ~ ~ %s 0.3 %s 0.1 40 force @a[distance=..48]" % (P((CX + dx * 7, ROOF + 2, CZ + dz * 7)), 0.4 if dx else 2.5, 0.4 if dz else 2.5)])
        wr("hold_%d" % s, "every 4 ticks: it hangs still (the speed 0.1 back from its muzzle: the neck stays straight)", ["data modify entity @s DragonPhase set value 7", "data merge entity @s {DragonPhase:10,HurtTime:10s,sitting_damage_received:0f,Pos:[%sd,%sd,%sd],Motion:[%sd,0d,%sd],Rotation:[%sf,0f]}" % (n(p[0]), n(p[1]), n(p[2]), n(dx * .1), n(dz * .1), n(y))])
        wr("bite_%d" % s, "the bite: 9 to everybody within 4 of its muzzle; a raised shield stops it", ["execute positioned %s run playsound minecraft:entity.phantom.bite hostile @a[distance=..40] ~ ~2 ~ 3 0.5" % P(bite), "particle minecraft:sweep_attack %s 1.5 0.4 1.5 0 8 force @a[distance=..48]" % P((bite[0], ROOF + 1.2, bite[2])),
            "execute positioned %s as %s,distance=..4] at @s positioned ~ %d ~ if entity @s[distance=..2.1] run damage @s 9 minecraft:mob_attack by %s" % (P(bite), LIVE, ROOF + 2, D), "scoreboard players add #d.bites le.tr 1"])
        wr("snarl_%d" % s, "1 s before the bite: the snarl, red sparks where it will bite", ["execute positioned %s run playsound minecraft:entity.ender_dragon.growl hostile @a[distance=..40] ~ ~3 ~ 2.5 1.5" % P(bite)] + ["particle minecraft:dust{color:[0.9,0.1,0.05],scale:1.4} %s 0.12 0.02 0.12 0 2 force @a[distance=..32]" % P((bite[0] + 4 * math.cos(a * math.pi / 8), ROOF + .15, bite[2] + 4 * math.sin(a * math.pi / 8))) for a in range(16)])
        th = [("x" if dz else "z", u) for u in (-4.5, -3, -1.6, 1.6, 3, 4.5)]; E = []
        for i, (ax, u) in enumerate(th):
            q = (CX + u, ROOF + 1.2, CZ + dz * 7) if ax == "x" else (CX + dx * 7, ROOF + 1.2, CZ + u); hgt = 5.2 - 0.45 * abs(u); lean = -0.22 if u > 0 else 0.22
            E.append('summon minecraft:block_display %s {Tags:["le.tr_spike"],block_state:"minecraft:polished_blackstone",start_interpolation:0,interpolation_duration:8,view_range:2f,transformation:{left_rotation:%s,right_rotation:[0f,0f,0f,1f],translation:[-0.25f,0f,-0.25f],scale:[0.5f,0.1f,0.5f]}}' % (P(q), "[0f,0f,%sf,%sf]" % (n(math.sin(lean)), n(math.cos(lean))) if ax == "x" else "[%sf,0f,0f,%sf]" % (n(math.sin(-lean)), n(math.cos(lean)))))
        wr("spikes_%d" % s, "the thorns of the parapet, side %d" % s, E + ["scoreboard players operation @e[type=minecraft:block_display,tag=le.tr_spike] le.trg = #d.g le.tr", "schedule %sspikes_up 2t replace" % G])
    wr("spikes_up", "2 ticks later: they grow over its neck", ["execute as @e[type=minecraft:block_display,tag=le.tr_spike] run data merge entity @s {start_interpolation:0,interpolation_duration:8,transformation:{scale:[0.5f,4.4f,0.5f]}}"])
    wr("hold", "every 4 ticks of the grip", ["execute if score #d.s le.tr matches %d run return run %shold_%d" % (s, G, s) for s in range(4)])
    wr("grip", "every second tick of the grip: it hangs, bites every 3 s, the stones, the end", ["scoreboard players operation #d.a le.tr = #d.tk le.tr", "scoreboard players operation #d.a le.tr %= #4 le.tr"] + ["execute if score #d.a le.tr matches 0 run %shold" % G] +
       ["execute unless score #d.st le.tr matches 1 run return run scoreboard players set #d.len le.tr 0", "execute if score #d.pin le.tr matches 0 run %sstones_two" % G, "execute unless score #d.pin le.tr matches 1 run %sbite_clock" % G, "%sfight" % G])
    wr("bite_clock", "every 3 s a bite, 1 s after the snarl", ["scoreboard players remove #d.bt le.tr 2"] + ["execute if score #d.bt le.tr matches 20 if score #d.s le.tr matches %d run %ssnarl_%d" % (s, G, s) for s in range(4)] +
       ["execute if score #d.bt le.tr matches ..0 if score #d.s le.tr matches %d run %sbite_%d" % (s, G, s) for s in range(4)] + ["execute if score #d.bt le.tr matches ..0 run scoreboard players set #d.bt le.tr 60"])
    st = {k: box(b[0], b[1], b[2], b[3] + 1, b[4] + 1, b[5] + 1) for k, b in m["roof_stones"].items()}; mid = {k: P(((b[0] + b[3] + 1) / 2, b[1] + .2, (b[2] + b[5] + 1) / 2)) for k, b in m["roof_stones"].items()}
    two = lambda B: ["scoreboard players set #d.b le.tr 0"] + ["execute if entity %s,%s] run scoreboard players add #d.b le.tr 1" % (LIVE, B[k]) for k in ("north", "south")]
    wr("stones_two", "every second tick of a grip that was not held yet: 1.5 s with a player on each stone -> the thorns", two(st) + ["execute unless score #d.b le.tr matches 2 run return run scoreboard players set #d.pc le.tr 0", "scoreboard players add #d.pc le.tr 2", "execute if score #d.pc le.tr matches 30.. run %spin" % G])
    wr("pin", "the thorns hold it 10 s: no bites, every blow counts one and a half; once a grip; the two on the stones take part in the fight", ["scoreboard players set #d.pin le.tr 1", "scoreboard players add #d.pins le.tr 1", "scoreboard players operation #d.len le.tr = #d.tk le.tr", "scoreboard players add #d.len le.tr 200"] +
       ["execute as %s,%s] run %sjoin" % (LIVE, st[k], G) for k in st] + ["execute if score #d.s le.tr matches %d run %sspikes_%d" % (s, G, s) for s in range(4)] +
       ["execute positioned %s run playsound minecraft:block.big_dripleaf.tilt_up block @a[distance=..40] ~ ~ ~ 3 0.4" % P(top), "execute positioned %s run playsound minecraft:block.grindstone.use block @a[distance=..40] ~ ~ ~ 2 0.4" % P(top), "execute positioned %s run playsound minecraft:entity.ender_dragon.hurt hostile @a[distance=..48] ~ ~ ~ 4 0.7" % P(top)])
    wr("join", "as a player: he takes part in this fight", ["tag @s add le.trp_d", "scoreboard players operation @s le.trf_d = #d.fight le.tr"])
    wr("stones", "every half a second of the fight: one player on a stone while it can still be held: the rustle and the line of the door", ["execute if score #d.pin le.tr matches 1 run return 0"] + two(st) + ["execute unless score #d.b le.tr matches 1 run return 0"] +
       ["execute if entity %s,%s] positioned %s run particle minecraft:enchanted_hit ~ ~ ~ 0.7 0.1 0.7 0.02 10 force @a[distance=..32]" % (LIVE, st[k], mid[k]) for k in st] + ["scoreboard players remove #d.sr le.tr 1", "execute if score #d.sr le.tr matches 1.. run return 0", "scoreboard players set #d.sr le.tr 6", "scoreboard players set #d.say le.tr 2",
        "execute positioned %s run playsound minecraft:block.big_dripleaf.tilt_down block @a[distance=..32] ~ ~ ~ 2 0.5" % P(top), "execute positioned %s run title @a[distance=..32] actionbar {\"text\":\"%s\",\"color\":\"gray\",\"italic\":true}" % (P(top), SAY)])
    wr("spikes_off", "the thorns go back", ["kill @e[type=minecraft:block_display,tag=le.tr_spike]"])
    wr("grip_end", "it breaks off and goes back to the circle over the roof: its wings push those beside it, no damage", ["execute if entity @e[type=minecraft:block_display,tag=le.tr_spike] run %sspikes_off" % G, "scoreboard players set #d.pin le.tr 2", "playsound minecraft:entity.ender_dragon.flap hostile @a[distance=..48] ~ ~ ~ 4 0.6"] +
       ["execute if score #d.s le.tr matches %d run return run %sbreak_%d" % (s, G, s) for s in range(4)])
    for s, (dx, dz) in enumerate(F.SIDES):
        e = (CX + dx * 6.5, ROOF, CZ + dz * 6.5)
        wr("break_%d" % s, "off the side %d" % s, ["execute if score #d.st le.tr matches 1 positioned %s as %s,distance=..6.5] at @s positioned ~ %d ~ if entity @s[distance=..2.1] at @s run summon minecraft:breeze_wind_charge ~%s ~0.1 ~%s {Motion:[0d,-0.6d,0d]}" % (P(e), LIVE, ROOF + 2, n(dx * .6), n(dz * .6)), "%sgo/x%d" % (G, s)])
    # ------------------------------------------------------------------ its death
    A = ["scoreboard players set #d.die le.tr 0", "scoreboard players set #d.inv le.tr 0", "scoreboard players set #d.rest le.tr 1", "scoreboard players operation #d.won le.tr = #d.fight le.tr", "data modify storage last_ember:treasury thorns.state set value 2", "%sspikes_off" % G, "data merge entity @s {Invulnerable:1b,HurtTime:10s}"] + ["scoreboard players set #d.b_%s%d le.tr 0" % q for q in STRIPS] + ["scoreboard players set #d.warn le.tr 0"]
    for i, ax in enumerate("xyz"): A.append("execute store result score #d.p%s le.tr run data get entity @s Pos[%d] 100" % (ax, i))
    A += ["execute as @a[tag=le.thr] run tag @s remove le.thr", "playsound minecraft:entity.ender_dragon.hurt hostile @a[distance=..64] ~ ~ ~ 5 0.5",
          "scoreboard players set #d.b le.tr 0"] + ["execute positioned %s if entity @s[distance=..%d] run scoreboard players set #d.b le.tr %d" % (P((CX + dx * 60, 308, CZ + dz * 60)), 62, s) for s, (dx, dz) in enumerate(F.SIDES)]
    for s, (dx, dz) in enumerate(F.SIDES): A += ["execute if score #d.b le.tr matches %d run scoreboard players set #d.%s le.tr %d" % (s, k, round(100 * v)) for k, v in (("tx", CX + dx * 24), ("tz", CZ + dz * 24))]
    A += ["scoreboard players set #d.ty le.tr %d" % (100 * (ROOF + 12))] + [l for ax in "xyz" for l in ("scoreboard players operation #d.t%s le.tr -= #d.p%s le.tr" % (ax, ax), "scoreboard players operation #d.t%s le.tr /= #30 le.tr" % ax)]
    wr("die_start", "as the dragon: its true health is 0: from now on the fight is won (storage); it lets go and glides aside, 12 over the roof, 24 from the middle, in 3 s", A)
    wr("glide_to", "macro x y z a b c: a step of the last glide", ["$data merge entity @s {DragonPhase:10,HurtTime:10s,Pos:[$(x)d,$(y)d,$(z)d],Motion:[$(a)d,$(b)d,$(c)d]}"])
    wr("glide", "every second tick of the last glide", ["scoreboard players operation #d.p%s le.tr += #d.t%s le.tr" % (a, a) for a in "xyz"] + ["execute store result storage last_ember:treasury gl.%s double 0.01 run scoreboard players get #d.p%s le.tr" % (a, a) for a in "xyz"] +
       ["execute store result storage last_ember:treasury gl.%s double 0.005 run scoreboard players get #d.t%s le.tr" % (b, a) for a, b in zip("xyz", "abc")] + ["data modify entity @s DragonPhase set value 7", "%sglide_to with storage last_ember:treasury gl" % G, "particle minecraft:dragon_breath ~ ~1 ~ 2 1 2 0.02 10 force @a[distance=..96]"])
    wr("dying", "as the dragon, every second tick: the glide (60 ticks), the vanilla death with its rays (Health 0), and before its 150th tick (the 500 XP of vanilla) our flash", ["scoreboard players add #d.die le.tr 2", "execute if score #d.die le.tr matches ..60 run return run %sglide" % G,
        "execute if score #d.die le.tr matches 62 run data merge entity @s {DragonPhase:10,Motion:[0d,0d,0d],Health:0f}", "execute if score #d.die le.tr matches 64.. unless score #d.die le.tr matches 198.. run return 0", "execute if score #d.die le.tr matches 198.. run %sflash" % G])
    wr("flash", "as the dragon at itself, 136 ticks of its death: the flash, gone", ["particle minecraft:explosion_emitter ~ ~1 ~ 2 1 2 0 6 force @a[distance=..160]", "particle minecraft:end_rod ~ ~1 ~ 1 1 1 0.5 200 force @a[distance=..160]", "playsound minecraft:entity.generic.explode hostile @a[distance=..160] ~ ~ ~ 6 0.6",
        "%sremove" % G, "scoreboard players set #d.on le.tr 0", "execute in minecraft:overworld run %swon" % G])
    # ------------------------------------------------------------------ there and away
    summon = 'summon minecraft:ender_dragon %s {Tags:["le.tr_dragon","le.boss","le.keep","le.noelite","le.eq_done","le.rolled","le.trnew"],UUID:[I;%d,%d,%d,%d],PersistenceRequired:1b,Invulnerable:1b,DragonPhase:10,HurtTime:10s,Health:1000f,CustomName:{"text":"%s","color":"dark_red"},CustomNameVisible:0b,DeathLootTable:"minecraft:empty",attributes:[{id:"minecraft:max_health",base:1000d},{id:"minecraft:armor",base:6d}],Rotation:[%sf,0f]}'
    at = [CX, C["R"]["pts"][F.RT * 3 // 4][1], CZ - F.RR]
    wr("appear", "somebody alive within 110: it comes on its circle behind the tower (the north of it), a new generation", ["execute unless loaded %s run return 0" % P([math.floor(v) for v in at]), "scoreboard players add #d.g le.tr 1", "execute as @e[type=minecraft:ender_dragon,tag=le.tr_dragon] run kill @s", summon % (P(at), *UID, NAME, n(F.yaws(C["R"])[F.RT * 3 // 4] % 360 - 180)),
        "scoreboard players operation @e[type=minecraft:ender_dragon,tag=le.trnew] le.trg = #d.g le.tr", "tag @e[type=minecraft:ender_dragon,tag=le.trnew] remove le.trnew", "%sgo/r3" % G, "scoreboard players set #d.rl le.tr 0", "scoreboard players set #d.rn le.tr 1", 'data modify storage last_ember:flight y set value "0.000"', "scoreboard players set #d.on le.tr 1", "scoreboard players set #d.miss le.tr 0", "scoreboard players set #d.ro le.tr 100", "scoreboard players set #d.pj le.tr 0",
        "scoreboard players set #d.wc le.tr 0", "scoreboard players set #d.wl le.tr 0", "execute store result score #d.ph le.tr run time query gametime", "schedule %sring 3t replace" % G])
    wr("clear", "it is gone from the world without a trace, the thorns of the parapet too", ["schedule clear last_ember:treasury/gen/thorns/ring", "execute as @e[type=minecraft:ender_dragon,tag=le.tr_dragon] run kill @s", "execute if entity %s run %sremove" % (D, G), "%sspikes_off" % G, "scoreboard players set #d.on le.tr 0", "scoreboard players set #d.pj le.tr 0", "scoreboard players set #d.warn le.tr 0", "scoreboard players set #d.br le.tr 0"])
    wr("sleep", "20 s nobody alive on the roof nor on the stairs under it (or it went missing): the fight is over, it flies back to its circle, whole", ["scoreboard players set #d.st le.tr 0", "scoreboard players set #d.empty le.tr 0", "scoreboard players set #d.rt le.tr 0", "scoreboard players set #d.warn le.tr 0", "scoreboard players set #d.br le.tr 0", "scoreboard players set #d.die le.tr -1", "scoreboard players set #d.inv le.tr 0", "scoreboard players set #d.nv le.tr 0", "scoreboard players add #d.resets le.tr 1"] +
       ["scoreboard players set #d.b_%s%d le.tr 0" % q for q in STRIPS] + ["execute as %s run data merge entity @s {Invulnerable:1b,Health:1000f}" % D, "%sspikes_off" % G, "%ssave" % G])
    near = "execute as %s] at @s if dimension minecraft:overworld if entity @s[y=170,dy=200] positioned %s ~ %s if entity @s[distance=..%%d] run scoreboard players add #d.n%%d le.tr 1" % (LIVE, n(CX), n(CZ))
    wr("second", "every second while a living player is in Р2 (or it is in the world)", ["scoreboard players set #d.n110 le.tr 0", "scoreboard players set #d.n125 le.tr 0", near % (110, 110), near % (125, 125), "execute if score #d.on le.tr matches 0 as @e[type=minecraft:ender_dragon,tag=le.tr_dragon] run kill @s", *("execute if score #d.die le.tr matches 0.. %s run return run %sfinish" % (c, G) for c in ("if score #df le.tr matches 0", "if score #d.n125 le.tr matches 0", "unless entity %s" % D)),
        "execute if score #df le.tr matches 0 if score #d.st le.tr matches ..1 if score #d.n110 le.tr matches 1.. run return run %speace" % G,
        "execute if score #d.st le.tr matches 2 run return run %sunlock" % G, "execute as @e[type=minecraft:ender_dragon,tag=le.tr_dragon] unless score @s le.trg = #d.g le.tr run kill @s",
        "execute if score #d.on le.tr matches 0 if score #d.off le.tr matches 0 if score #d.n110 le.tr matches 1.. run return run %sappear" % G, "execute if score #d.on le.tr matches 0 run return 0",
        "execute if score #d.off le.tr matches 1 run return run %sgone" % G, "execute if score #d.n125 le.tr matches 0 run return run %sgone" % G,
        "execute if entity %s run scoreboard players set #d.miss le.tr 0" % D, "execute unless entity %s run scoreboard players add #d.miss le.tr 1" % D, "execute if score #d.miss le.tr matches 3.. run return run %sgone" % G,
        "execute if score #d.pcd le.tr matches 1.. run scoreboard players remove #d.pcd le.tr 1", "execute if score #d.die le.tr matches 0.. run return 0", "execute if score #d.st le.tr matches 0 run return run %swatch" % G,
        "%sroof" % G, "execute if score #d.nr1 le.tr matches 1.. run scoreboard players set #d.nr le.tr 0", "execute if score #d.nr1 le.tr matches 0 run scoreboard players add #d.nr le.tr 1", "execute if score #d.nr1 le.tr matches 0 run scoreboard players add #d.nv le.tr 1", "execute if score #d.nr1 le.tr matches 1.. run scoreboard players set #d.nv le.tr 0", "execute if score #d.nr1 le.tr matches 1.. if score #d.inv le.tr matches 1 run %sshield_off" % G, "execute if score #d.nv le.tr matches 5.. if score #d.inv le.tr matches 0 run %sshield_on" % G,
        "execute if score #d.nr le.tr matches 2.. if score #d.c le.tr matches %d..%d run scoreboard players set #d.len le.tr 0" % (GRIP, GRIP + 3), "execute if entity %s,%s] run return run scoreboard players set #d.empty le.tr 0" % (LIVE, ROOFB), "execute if entity %s,%s] run return run scoreboard players set #d.empty le.tr 0" % (LIVE, STAIR), "scoreboard players add #d.empty le.tr 1", "execute if score #d.empty le.tr matches 20.. run %ssleep" % G])
    wr("gone", "nobody within 125 (or switched off, or lost): away; a fight is over; in its death: the victory", ["execute if score #d.die le.tr matches 0.. run return run %sfinish" % G, "execute if score #d.st le.tr matches 1 run %ssleep" % G, "%sclear" % G, "scoreboard players set #d.pcd le.tr 0", "scoreboard players set #d.pn le.tr 0", "scoreboard players add #d.gones le.tr 1"])
    wr("watch", "every second over the ridge: who stands in the open on the trail over y 205; 6 s of it -> a pass over his strip", ["execute if score #d.pj le.tr matches 1.. run return run scoreboard players reset * le.thop", "execute if score #d.pf le.tr matches 1 run return 0", "execute if score #d.pcd le.tr matches 1.. run return run scoreboard players reset * le.thop", "tag @a[tag=le.thw] remove le.thw",
        "execute as %s run %sopen" % (alive, G), "execute as @a[tag=!le.thw] if score @s le.thop matches 1.. run scoreboard players reset @s le.thop", "execute as @a[scores={le.thop=7..},limit=1] run %sorder" % G])
    wr("open", "as a player near the trail: a second more in the open", ["execute if function last_ember:treasury/gen/thorns/in_shelter run return 0", "scoreboard players set #d.b le.tr 0"] + ["execute if score #d.b le.tr matches 0 if function last_ember:treasury/gen/thorns/in_strip_%d run scoreboard players set #d.b le.tr %d" % (j, j) for j in (1, 2, 3)] +
       ["execute if score #d.b le.tr matches 0 run return 0", "tag @s add le.thw", "scoreboard players add @s le.thop 1", "scoreboard players operation @s le.thst = #d.b le.tr"])
    wr("order", "as the player who stood in the open longer than 6 s: the pass over his strip from the next node; the next one not before 35 s; after three of them 5 minutes", ["scoreboard players operation #d.pj le.tr = @s le.thst", "scoreboard players set #d.pcd le.tr 35", "scoreboard players add #d.pn le.tr 1",
        "execute if score #d.pn le.tr matches 3.. run scoreboard players set #d.pcd le.tr 300", "execute if score #d.pn le.tr matches 3.. run scoreboard players set #d.pn le.tr 0"])
    wr("sec", "every second (treasury/second): the dragon while somebody is in Р2; the trophies of the fight that killed it", ["execute as @a[tag=le.thsnow] at @s unless block ~ ~ ~ minecraft:powder_snow run %ssnow_off" % TH, paid.replace("execute as", "execute if score #d.st le.tr matches 2 as", 1), "execute unless score #r2 le.reg matches 1 unless score #d.on le.tr matches 1 run return 0", "execute in minecraft:overworld run %ssecond" % G])
    # ------------------------------------------------------------------ the Wrath of the seers
    wr("wrath", "macro dm hm (seer/wrath_release): at the end of the ray: did it pass within 4 of the dragon (its point or its head)? then half of the bolt off its health", ["execute unless score #d.st le.tr matches 1 run return 0", "execute unless score #d.die le.tr matches -1 run return 0", "execute if score #d.inv le.tr matches 1 run return 0", "$scoreboard players set #d.hm le.tr $(hm)",
        "execute at %s run summon minecraft:marker ~ ~1.5 ~ {Tags:[\"le.trwr\"]}" % D, "execute at %s run summon minecraft:marker ^ ^-0.5 ^-6 {Tags:[\"le.trwr\"]}" % D, "scoreboard players set #d.b le.tr 96", "scoreboard players operation #d.b le.tr -= #n le.e", "scoreboard players operation #d.b le.tr /= #4 le.tr", "scoreboard players add #d.b le.tr 1", "%swrath_ray" % G, "kill @e[type=minecraft:marker,tag=le.trwr]"])
    wr("wrath_ray", "back along the ray in steps of 2", ["execute if entity @e[type=minecraft:marker,tag=le.trwr,distance=..4] run return run execute as %s run %swrath_hit" % (D, G), "scoreboard players remove #d.b le.tr 1", "execute if score #d.b le.tr matches 1.. positioned ^ ^ ^-2 run %swrath_ray" % G])
    wr("wrath_hit", "as the dragon: half of the bolt off its health past the armour; the seer takes part in the fight", ["execute store result score #d.hp le.tr run data get entity @s Health 100", "scoreboard players operation #d.hm le.tr *= #100 le.tr", "scoreboard players operation #d.hp le.tr -= #d.hm le.tr", "execute if score #d.hp le.tr matches ..100 run scoreboard players set #d.hp le.tr 100",
        "execute store result entity @s Health float 0.01 run scoreboard players get #d.hp le.tr", "execute as @a[tag=le.caster,limit=1] run %sjoin" % G, "scoreboard players add #d.wraths le.tr 1", "execute at @s run playsound minecraft:entity.ender_dragon.hurt hostile @a[distance=..64] ~ ~ ~ 4 1"])
    wr("setup", "treasury/setup: the state is read back; a restart in a fight: over the ridge and whole (a new generation; the dragon of the old one goes when its chunk loads)", ["scoreboard objectives add le.trf_d dummy", "scoreboard objectives add le.thop dummy", "scoreboard objectives add le.thst dummy",
        "execute unless data storage last_ember:treasury thorns.state run data modify storage last_ember:treasury thorns.state set value 0", "execute store result score #d.st le.tr run data get storage last_ember:treasury thorns.state", "execute if score #d.st le.tr matches 1 run scoreboard players set #d.st le.tr 0", "scoreboard players add #d.g le.tr 1"] +
       ["scoreboard players set #%d le.tr %d" % (k, k) for k in (2, 3, 4, 6, 10, 20, 30, 60, 100, 180)] + ["scoreboard players set #d.%s le.tr 0" % k for k in ("on", "pj", "pf", "wc", "wl", "pcd", "pn", "rt", "empty", "warn", "br", "miss", "bar", "say", "sr", "nr", "nv", "inv")] + ["scoreboard players set #d.w_%s%d le.tr 0" % q for q in STRIPS] + ["scoreboard players add #d.%s le.tr 0" % k for k in ("won", "off", "fight", "rest")] +
       ["scoreboard players set #d.die le.tr -1", "schedule clear last_ember:treasury/gen/thorns/ring", "kill @e[type=minecraft:block_display,tag=le.tr_spike]", "%ssave" % G])
    T.adv("hurt_thorns", "minecraft:player_hurt_entity", {"entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:nbt": "{Tags:[\"le.tr_dragon\"]}", "minecraft:entity_type": "minecraft:ender_dragon"}}}, "last_ember:treasury/gen/thorns/hurt")
    wr("hurt", "advancement reward: a player hit the dragon: he takes part in this fight", ["advancement revoke @s only last_ember:treasury/hurt_thorns", "execute if score #d.st le.tr matches 1 run %sjoin" % G])
    print("thorns dragon: %d clips, %d functions" % (len(C), sum(len(f) for _, _, f in os.walk(os.path.join(T.GEN, SUB)))))
