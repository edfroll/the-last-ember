#!/usr/bin/env python3
"""T-057: the datapack of the living White Silence (Р3): function/silence/gen/*, dialog/silence/*, predicate/silence/*, its lines of zones/zones.txt and
death/voids.txt. run(meta) is called by tools/build/silence_build.py; alone: from server/build/r3/silence.json. The hand-written part: function/silence/*.
The cycles: silence/gen/quick (every 5 ticks) and silence/gen/second in the tags r3/quick, r3/second: only while a living player is in Р3.
Scores le.sil:
  #p<n>   the polynya n (1..7): 0 whole, 1 cracking, 2 open; #pt<n> quick runs until it breaks; #pc<n> quick runs it is left alone after a crack that came to
          nothing; #pw<n> seconds without a player within 16 (60 = the ice is whole again); #pn<n> 1 = a player within 24
  #nf     1 = a player within 64 of the Field (the walkers), #ns 1 = within 144 (the stands); #half, #alt, #sg halves of the cycles
  #m<k>   the group of entities k: checks in a row with a wrong number of them (3 = put anew); #fs<k> 1 = its figures look south; #faded 1 = the fade
  #wg<k>, #wm<k>, #wt<k>, #wk<k>   the walker k (1..4): its generation (le.silg), checks it is missing, seconds without players within 64, 1 = it has creaked
  #l<k>, #li<k>, #lt<k>, #lg<k>    the light k (1..3, faded 1..5): 1 = burns, the next point of its way, seconds until it burns again, its generation
Players: le.silh seconds to the next hiss of the powder snow; le.siwin the last note shown (for the tests). Entities: le.sil on all of them; le.sil_g<k> the group,
le.sig<G> its generation; walkers: the stand le.sil_w<k> sits on an empty item_display le.sil_v<k> (teleport_duration 0: a client draws no slide of a step)."""
import json, math, os, random, re, sys, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DP = os.path.join(ROOT, "datapack/data/last_ember"); FN = "function last_ember:silence/gen/"
LIVE = "type=minecraft:player,gamemode=!spectator"; ENTS = "#last_ember:silence_ents"; ICE = 62; FIELD = (-600, -1150, -341, -1013)
n = lambda v: ("%.3f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
P = lambda q: " ".join(n(float(v)) if isinstance(v, float) else str(v) for v in q)
TITLES = {1: "Записка из первого лагеря", 2: "Записка из второго лагеря", 3: "Записка у реки", 4: "Записка у саней", 5: "Записка из последнего лагеря"}
NOTES = {     # the task T-057, 7: word for word; " / " = a new line
    1: "Третий день от Стены. Ставим шесты с лентой, через сорок шагов. / На поле к северу стоят люди. Торв говорит — часовые. Чьи, не говорит. / Они все смотрят туда же, куда идём мы.",
    2: "Сменю Арне в полночь. / Сменю Арне, когда перестанет снег. / Арне не отвечает. Стоит ровно, как положено. / С запада, с озера, тянет дымом из-подо льда. Показалось.",
    3: "Лёд держит, пока белый. Синие полосы — трещины, тёмное пятно — вода под коркой. / Тихим шагом держит и там. Бегом — нет. / Последние шесты ставил Вигго, один, в метель. Я бы по ним не пошёл.",
    4: "Дошли до ущелья. Там стоят каменные, рядами, лицом к нам. / Халла сказала: они повернули головы. Никто не засмеялся. / Идём назад, к Стене. Мы не струсили. Мы дошли и посмотрели.",
    5: "Последний лагерь. Дальше лёд поднимается сам, без горы под ним. / На самом верху что-то блестит, как венец. Осмунд хочет подойти. / Говорит, ему холодно только здесь, внизу."}
POLY_NEAR, POLY_FREE, REFREEZE = 24, 16, 60
STEP, EYES, CLOSE = 0.7, 1.147, 3.7      # a step of a walker; 2 sin 35 degrees (a look within 70 degrees); from this near no more steps (never nearer than 3)
LIGHT_H = 1.35                           # the middle of a lantern over the ground (1.2 over the snow)
SUNK = 0.9


def rnd(*a): return random.Random(zlib.crc32(repr(a).encode()))
def tx(t, c="white"): return {"text": t, "color": c, "italic": False}
def qy(d): a = math.radians(d) / 2; return (0, math.sin(a), 0, math.cos(a))
def qx(d): a = math.radians(d) / 2; return (math.sin(a), 0, 0, math.cos(a))
def qz(d): a = math.radians(d) / 2; return (0, 0, math.sin(a), math.cos(a))
def mul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)
def rot(q, v): x, y, z, _ = mul(mul(q, (*v, 0)), (-q[0], -q[1], -q[2], q[3])); return (x, y, z)
def fl(v): return "[%s]" % ",".join("%.4ff" % x for x in v)


class Site:
    """the entities of one group: they are put when the place is loaded and the number of them is wrong three checks in a row"""
    def __init__(self, k, at, box, r): self.k, self.at, self.box, self.r, self.L, self.turn = k, at, box, r, [], False
    def tags(self, *more): return '"le.sil","le.sil_g%d","le.sig@G@"%s' % (self.k, "".join(',"%s"' % m for m in more))
    def add(self, kind, pos, nbt, *more): self.L.append("summon minecraft:%s %s {Tags:[%s],%s}" % (kind, P([float(v) for v in pos]), self.tags(*more), nbt))
    def block(self, pos, state, q, t, s, view=0.8): self.add("block_display", pos, "block_state:%s,transformation:{left_rotation:%s,right_rotation:[0f,0f,0f,1f],translation:%s,scale:%s},view_range:%sf" % (state, fl(q), fl(t), fl(s), n(view)))
    def item(self, pos, item, disp, q, t, s, view=0.8): self.add("item_display", pos, 'item:%s,item_display:"%s",transformation:{left_rotation:%s,right_rotation:[0f,0f,0f,1f],translation:%s,scale:%s},view_range:%sf' % (item, disp, fl(q), fl(t), fl(s), n(view)))
    def beam(self, a, b, state, w, view=0.8):
        """a thin beam from a to b"""
        d = [b[i] - a[i] for i in range(3)]; L = math.dist(a, b); q = mul(qy(math.degrees(math.atan2(d[0], d[2]))), qx(-math.degrees(math.asin(d[1] / L)))); self.block(a, state, q, [-v for v in rot(q, (w / 2, w / 2, 0))], (w, w, L), view)


LEATHER = (0x8FA3AE, 0x6E7C86, 0xB9C6CE, 0x58626B)
def figure(s, x, g, z, yaw, *more, sunk=SUNK, dress=None, pose=None):
    r = rnd("fig", x, z); col = lambda: LEATHER[r.randrange(4)]
    piece = lambda k: ('{id:"minecraft:iron_%s",count:1}' % k) if r.random() < 0.5 else '{id:"minecraft:leather_%s",count:1,components:{"minecraft:dyed_color":%d}}' % (k, col())
    eq = dress or "head:%s,chest:%s,legs:%s,feet:%s%s" % (piece("helmet"), piece("chestplate"), piece("leggings"), piece("boots"), ',mainhand:{id:"minecraft:iron_sword",count:1}' if r.random() < 0.2 else "")
    ps = pose or "Head:[%df,%df,%df],LeftArm:[%df,0f,%df],RightArm:[%df,0f,%df]" % (r.randint(22, 38), r.randint(-6, 6), r.randint(-6, 6), r.randint(-14, 4), -r.randint(4, 9), r.randint(-14, 4), r.randint(4, 9))
    nbt = "Rotation:[%sf,0f],NoGravity:1b,Invulnerable:1b,Silent:1b,ShowArms:1b,NoBasePlate:1b,DisabledSlots:4144959,Pose:{%s},equipment:{%s}" % (n(round(yaw, 1)), ps, eq)
    if s is None: return nbt
    s.add("armor_stand", (x + .5, g + 1 - sunk, z + .5), nbt, *more)


def sites(M):
    S = []
    def site(at, box, r): s = Site(len(S) + 1, at, box, r); S.append(s); return s
    F = M["field"]; by = {}
    for q in F["stands"]: by.setdefault((q[0] // 16, q[2] // 16), []).append(q)
    for (cx, cz), L in sorted(by.items()):
        s = site((L[0][0], L[0][1], L[0][2]), (cx * 16, cz * 16, 15, 15), 0); s.turn = True
        for x, g, z, yaw in L: figure(s, x, g, z, yaw, "le.sil_f")
    x, z = -450, -1080; s = site((x, F["circle"][0][1], z), (x - 8, z - 8, 16, 16), 0)            # the ring round the sword 10 looks at it, also in the fade
    for x, g, z, yaw in F["circle"]: figure(s, x, g, z, yaw, "le.sil_f")
    for k, c in sorted(M["camps"].items(), key=lambda q: int(q[0])):
        k = int(k); o = c["o"]; s = site(tuple(o), (o[0] - 32, o[2] - 32, 64, 64), 96); p = c["note"]; pos = (p["x"], p["y"], p["z"]); yaw = p["yaw"]
        s.item((pos[0], pos[1] + 0.04, pos[2]), '{id:"minecraft:paper",count:1}', "fixed", mul(qy(-yaw), mul(qx(-83), qz(9))), (0, 0, 0), (.55, .55, .55), 0.6)
        a = math.radians(yaw); s.block((pos[0] + .17 * math.cos(a), pos[1] + .02, pos[2] + .17 * math.sin(a)), '"minecraft:cobblestone"', mul(qy(-yaw + 23), qx(11)), (-.1, 0, -.1), (.2, .13, .2), 0.6)
        s.add("interaction", pos, "width:0.6f,height:0.4f", "le.siln", "le.siln%d" % k)
        if k == 1:                      # a bundle of spare marker posts: four poles and the red cloth round them
            x, z = c["poles"]; y = o[1] + 1.05
            for i, (dx, dy, t) in enumerate(((-.3, 0, 3), (0, .02, -4), (.31, 0, 2), (.02, .25, 7))): q = qy(t); s.block((x + .5 + dx, y + dy, z - .9), '"minecraft:spruce_planks"', q, (-.12, 0, 0), (.24, .24, 3.0 - .2 * (i & 1)))
            s.block((x + .5, y - .02, z + .2), '"minecraft:red_wool"', qy(2), (-.48, 0, 0), (.96, .56, .5))
        if k == 2:                      # the scout who froze at his post: the black coat of the Watch, a hand at the brow
            x, g, z = c["sentry"]; lea = lambda p: '{id:"minecraft:leather_%s",count:1,components:{"minecraft:dyed_color":1579034}}' % p
            figure(s, x, g, z, 180, "le.sil_sentry", sunk=0.3, dress="head:%s,chest:%s,legs:%s,feet:%s" % tuple(lea(p) for p in ("helmet", "chestplate", "leggings", "boots")), pose="Head:[4f,0f,0f],RightArm:[238f,-38f,0f],LeftArm:[-4f,0f,-6f],RightLeg:[0f,0f,2f],LeftLeg:[0f,0f,-2f]")
        if k == 3: s.beam(c["rope"][0], c["rope"][1], '"minecraft:stripped_oak_wood"', 0.05)
        if k == 5:                      # the cord with hooks goes up the slope and ends in the air
            C = [tuple(q) for q in c["cord"]]
            for i, (a, b) in enumerate(zip(C, C[1:])):
                s.beam(a, b, '"minecraft:stripped_oak_wood"', 0.045)
                for t in (.35, .8): q = [a[j] + (b[j] - a[j]) * t for j in range(3)]; s.item((q[0], q[1] - .22, q[2]), '{id:"minecraft:tripwire_hook",count:1}', "fixed", qy(40 * i + 70 * t), (0, 0, 0), (.5, .5, .5), 0.6)
    x, g, z, r = M["chain"][2]; s = site((x, g, z), (x - 4, z - 4, 8, 8), 128); b = min(M["holes"]["P4"]["box"][2:3] + [0]); h = M["holes"]["P4"]["box"]; hx, hz = (h[0] + h[2] + 1) / 2, (h[1] + h[3] + 1) / 2
    d = math.degrees(math.atan2(hx - x - .5, hz - z - .5)); q = mul(qy(d), qx(20)); base = (x + .5, g + 1.0, z + .5)         # the last marker leans 20 degrees to the polynya
    for i in range(3): s.block(base, '{id:"minecraft:spruce_fence",properties:{}}', mul(q, qy(-d)), rot(mul(q, qy(-d)), (-.5, i, -.5)), (1, 1, 1), 1.5)
    s.item(base, '{id:"minecraft:red_banner",count:1}', "none", mul(q, qy(-d - r * 22.5 + 180)), rot(q, (0, 3.5, 0)), (1, 1, 1), 1.5)
    return S


def run(M):
    out = {}
    def w(name, lines, head): out[name] = ["# generated by tools/build/silence_dp.py (T-057) - do not edit: " + head] + [l for l in lines if l]
    # ------------------------------------------------------------------ the polynyas
    H = {int(k[1:]): v for k, v in M["holes"].items()}; quick, second = [], []
    for k, h in sorted(H.items()):
        x1, z1, x2, z2 = h["box"]; cx, cz = (x1 + x2 + 1) / 2, (z1 + z2 + 1) / 2; at = "positioned %s 63 %s" % (n(cx), n(cz)); ice = "%d %d %d %d %d %d" % (x1, ICE, z1, x2, ICE, z2); sx, sz = (x2 - x1) / 4 + .1, (z2 - z1) / 4 + .1
        on = "as @e[%s,x=%d,y=63,z=%d,dx=%d,dy=%%d,dz=%d] at @s positioned ~ %d ~ if block ~ ~ ~ #last_ember:silence_thin" % (LIVE + ",gamemode=!creative", x1, z1, x2 - x1, z2 - z1, ICE)
        quick.append("execute if score #pn%d le.sil matches 1 run %spoly_%d" % (k, FN, k))
        w("poly_%d" % k, ["execute if score #p%d le.sil matches 2 run return 0" % k, "execute if score #p%d le.sil matches 1 run return run %spoly_c%d" % (k, FN, k), "execute if score #pc%d le.sil matches 1.. run return run scoreboard players remove #pc%d le.sil 1" % (k, k),
            "execute " + on % 0 + " if predicate last_ember:silence/steps run return run %spoly_s%d" % (FN, k)], "every 5 ticks, a player within %d of the polynya %d: is somebody on the thin ice or less than a block over it, in a jump (not sneaking, not riding)" % (POLY_NEAR, k))
        w("poly_s%d" % k, ["scoreboard players set #p%d le.sil 1" % k, "scoreboard players set #pt%d le.sil 2" % k, "fill %s minecraft:frosted_ice[age=1] replace minecraft:ice strict" % ice,
            "execute %s run particle minecraft:dust{color:[0.95,0.97,1.0],scale:1.3} ~ ~0.08 ~ %s 0.02 %s 0 40 normal" % (at, n(sx), n(sz)), "execute %s run particle minecraft:block{block_state:\"minecraft:ice\"} ~ ~0.1 ~ %s 0.02 %s 0.1 24 normal" % (at, n(sx), n(sz)),
            "execute %s run playsound minecraft:block.glass.break block @a[distance=..24] ~ ~ ~ 0.9 0.55" % at], "the ice cracks: 10 ticks to get off it")
        w("poly_c%d" % k, ["scoreboard players remove #pt%d le.sil 1" % k, "execute if score #pt%d le.sil matches 1 run fill %s minecraft:frosted_ice[age=3] replace minecraft:frosted_ice strict" % (k, ice), "execute if score #pt%d le.sil matches 1 %s run playsound minecraft:block.glass.break block @a[distance=..24] ~ ~ ~ 0.6 0.7" % (k, at),
            "execute if score #pt%d le.sil matches 1.. run return 0" % k, "execute " + on % 1 + " unless predicate last_ember:silence/rides run return run %spoly_o%d" % (FN, k), "fill %s minecraft:ice replace minecraft:frosted_ice strict" % ice, "scoreboard players set #p%d le.sil 0" % k, "scoreboard players set #pc%d le.sil 12" % k], "every 5 ticks while it cracks: at the end it breaks if somebody is still on it, else it is whole and left alone for 3 seconds")
        w("poly_o%d" % k, ["scoreboard players set #p%d le.sil 2" % k, "scoreboard players set #pw%d le.sil 0" % k, "fill %s minecraft:water replace #last_ember:silence_thin" % ice, "execute %s run particle minecraft:block{block_state:\"minecraft:ice\"} ~ ~0.2 ~ %s 0.2 %s 0.3 90 normal" % (at, n(sx), n(sz)), "execute %s run particle minecraft:splash ~ ~0.2 ~ %s 0.1 %s 0.2 60 normal" % (at, n(sx), n(sz)),
            "execute %s run playsound minecraft:block.glass.break block @a[distance=..32] ~ ~ ~ 1.4 0.5" % at, "execute %s run playsound minecraft:entity.player.splash.high_speed block @a[distance=..32] ~ ~ ~ 1 0.8" % at], "it breaks: all of the thin ice is water")
        ch = sorted({(x // 16, z // 16): (x, z) for x in (x1, x2) for z in (z1, z2)}.values()); ld = " ".join("if loaded %d %d %d" % (x, ICE, z) for x, z in ch)
        second += ["scoreboard players set #pn%d le.sil 0" % k, "execute if score #p%d le.sil matches 1 run scoreboard players set #pn%d le.sil 1" % (k, k), "execute %s if entity @a[distance=..%d,gamemode=!spectator] run scoreboard players set #pn%d le.sil 1" % (at, POLY_NEAR, k),
            "execute if score #pn%d le.sil matches 1 %s if entity @a[distance=..%d,gamemode=!spectator] run scoreboard players set #pw%d le.sil 0" % (k, at, POLY_FREE, k), "execute if score #pw%d le.sil matches ..%d %s run %spoly_w%d" % (k, REFREEZE - 1, ld, FN, k)]
        w("poly_w%d" % k, ["execute %s if entity @a[distance=..%d,gamemode=!spectator] run return 0" % (at, POLY_FREE), "scoreboard players add #pw%d le.sil 1" % k, "execute if score #pw%d le.sil matches ..%d run return 0" % (k, REFREEZE - 1), "fill %s minecraft:ice replace minecraft:water" % ice, "fill %s minecraft:ice replace minecraft:frosted_ice strict" % ice, "scoreboard players set #p%d le.sil 0" % k, "scoreboard players set #pc%d le.sil 0" % k], "once a second while it is loaded: %d seconds without a player within %d and it is frozen over (also what a pickaxe broke)" % (REFREEZE, POLY_FREE))
    # ------------------------------------------------------------------ the powder snow
    B = {k: v for k, v in M["boxes"].items() if k.startswith("snow") or k == "field"}; G = {}
    for p in M["powder"]: G.setdefault(next(k for k, b in B.items() if b[0] <= p["x"] <= b[2] and b[1] <= p["z"] <= b[3]), []).append(p)
    for k, L in G.items():
        b = B[k]; second.append("execute if score #half le.sil matches 0 if entity @a[x=%d,y=40,z=%d,dx=%d,dy=90,dz=%d] run %ssnow_%s" % (b[0] - 16, b[1] - 16, b[2] - b[0] + 32, b[3] - b[1] + 32, FN, k)); f = []
        for p in L:
            C = p["cells"]; x, z = sum(c[0] for c in C) / len(C) + .5, sum(c[1] for c in C) / len(C) + .5; at = "positioned %s %d %s" % (n(x), p["g"] + 1, n(z))
            f += ["execute %s if entity @a[distance=..16] run particle minecraft:snowflake ~ ~0.5 ~ 0.7 0.25 0.7 0.004 3 normal" % at, "execute %s as @a[distance=..5,gamemode=!spectator] run function last_ember:silence/hiss" % at]
        w("snow_" + k, f, "every 2 seconds with a player by these patches of powder snow: three snowflakes over each, near one a quiet hiss")
    # ------------------------------------------------------------------ the entities put by the datapack
    S = sites(M); fs = []; second_sites = []
    for s in S:
        gen = zlib.crc32("\n".join(s.L).encode()) % 100000; L = [l.replace("@G@", str(gen)) for l in s.L]; x, z, dx, dz = s.box; sel = "@e[type=%s,tag=le.sil_g%d,x=%d,y=40,z=%d,dx=%d,dy=90,dz=%d" % (ENTS, s.k, x, z, dx, dz)
        L = (["scoreboard players set #fs%d le.sil 0" % s.k] if s.turn else []) + L
        w("site_%d" % s.k, ["execute store result score #c le.sil if entity %s,tag=le.sig%d]" % (sel, gen), "execute if score #c le.sil matches %d unless score #fs%d le.sil = #faded le.sil run %sturn_%d" % (len(s.L), s.k, FN, s.k) if s.turn else "", "execute if score #c le.sil matches %d run return run scoreboard players set #m%d le.sil 0" % (len(s.L), s.k),
            "scoreboard players add #m%d le.sil 1" % s.k, "execute if score #m%d le.sil matches ..2 run return 0" % s.k, "scoreboard players set #m%d le.sil 0" % s.k, "kill %s]" % sel] + L, "the group %d: %d entities" % (s.k, len(s.L)))
        if s.turn: w("turn_%d" % s.k, ["scoreboard players operation #fs%d le.sil = #faded le.sil" % s.k, "execute as %s] at @s run rotate @s ~180 0" % sel], "the figures of the group %d the other way round (the fade)" % s.k)
        g = "execute if score #half le.sil matches %d " % (s.k & 1) + ("if score #ns le.sil matches 1 " if s.r == 0 else "") + "if loaded %d %d %d " % s.at + ("" if s.r == 0 else "positioned %d %d %d if entity @a[distance=..%d] " % (*s.at, s.r)) + "run %ssite_%d" % (FN, s.k); second_sites.append(g)
    # ------------------------------------------------------------------ the walkers
    X1, Z1, X2, Z2 = FIELD; walk = []; wsec = []; near = lambda r: "@a[x=%d,y=40,z=%d,dx=%d,dy=120,dz=%d]" % (X1 - r, Z1 - r, X2 - X1 + 2 * r, Z2 - Z1 + 2 * r)
    for k, (x, g, z) in enumerate(M["field"]["walkers"], 1):
        V = "@e[type=minecraft:item_display,tag=le.sil_v%d" % k; A = "@e[type=minecraft:armor_stand,tag=le.sil_w%d,limit=1]" % k; home = (x + .5, g + 1 - SUNK, z + .5)
        walk.append("execute as %s,limit=1] at @s if entity @e[%s,distance=..48] run %swalk_%d" % (V, LIVE, FN, k))
        w("walk_%d" % k, ["execute as @a[distance=..64,gamemode=!spectator] at @s anchored eyes facing entity %s feet anchored feet positioned ^ ^ ^1 rotated as @s positioned ^ ^ ^-1 if entity @s[distance=..%s] run return 0" % (A, EYES), "tag @e[%s,distance=..48,sort=nearest,limit=1] add le.silt" % LIVE,
            "execute if entity @e[type=minecraft:player,tag=le.silt,distance=..%s] run %swalk_n%d" % (CLOSE, FN, k), "execute unless entity @e[type=minecraft:player,tag=le.silt,distance=..%s] run %swalk_g%d" % (CLOSE, FN, k), "tag @a[tag=le.silt] remove le.silt"], "every 10 ticks as the seat of the walker %d at its place, a living player within 48: nobody within 64 looks at it (within 70 degrees, whatever is between) = a step to the nearest one" % k)
        w("walk_g%d" % k, ["execute if entity @e[type=minecraft:player,tag=le.silt,distance=6..] run scoreboard players set #wk%d le.sil 0" % k,
            "execute facing entity @a[tag=le.silt,limit=1] feet rotated ~ 0 positioned ^ ^ ^%s positioned over motion_blocking_no_leaves unless block ~ ~ ~ minecraft:powder_snow unless block ~ ~-1 ~ minecraft:water positioned ~ ~-%s ~ if entity @s[distance=..1.225] unless entity @e[type=minecraft:armor_stand,tag=le.sil_f,distance=..0.8] unless entity @e[type=minecraft:item_display,tag=le.sil_walk,tag=!le.sil_v%d,distance=..1.2] run tp @s ~ ~ ~" % (STEP, SUNK, k),
            "execute unless entity @s[x=%d,y=30,z=%d,dx=%d,dy=120,dz=%d] run tp @s ~ ~ ~" % (X1 - 6, Z1 - 6, X2 - X1 + 12, Z2 - Z1 + 12), "execute if entity @s[distance=..0.01] run return 0", "scoreboard players add #steps le.sil 1", "execute at @s facing entity @a[tag=le.silt,limit=1] feet as %s run rotate @s ~ 0" % A], "one step: not over a height of more than 1, not onto powder snow, water, another figure, not farther than 6 from the Field (the function still stands at the old place: ~ ~ ~ is the way back)")
        w("walk_n%d" % k, ["execute if score #wk%d le.sil matches 1 run return 0" % k, "scoreboard players set #wk%d le.sil 1" % k, "playsound minecraft:block.snow.step hostile @a[distance=..10] ~ ~0.9 ~ 0.35 0.75"], "it stands behind a back: one quiet creak of the snow")
        nbt = figure(None, x, g, z, 180); w("wput_%d" % k, ["scoreboard players set #wm%d le.sil 0" % k, "scoreboard players set #wt%d le.sil 0" % k, "scoreboard players add #wg%d le.sil 1" % k, 'summon minecraft:item_display %s {Tags:["le.sil","le.sil_walk","le.sil_v%d","le.silnew"],teleport_duration:0,Passengers:[{id:"minecraft:armor_stand",Tags:["le.sil","le.sil_w%d"],%s}]}' % (P(home), k, k, nbt),
            "scoreboard players operation @e[type=minecraft:item_display,tag=le.silnew] le.silg = #wg%d le.sil" % k, "tag @e[type=minecraft:item_display,tag=le.silnew] remove le.silnew"], "the walker %d at its place, a new generation" % k)
        w("whome_%d" % k, ["scoreboard players set #wt%d le.sil 0" % k, "scoreboard players set #wk%d le.sil 0" % k, "execute as %s,limit=1] run tp @s %s" % (V, P(home)), "execute as %s run rotate @s 180 0" % A], "five minutes without players within 64: back to its place")
        wsec += ["execute as %s] unless score @s le.silg = #wg%d le.sil run function last_ember:silence/vanish" % (V, k), "execute if entity %s] run scoreboard players set #wm%d le.sil 0" % (V, k), "execute if loaded %d %d %d unless entity %s] run scoreboard players add #wm%d le.sil 1" % (x, g, z, V, k), "execute if score #wm%d le.sil matches 3.. run %swput_%d" % (k, FN, k),
            "scoreboard players add #wt%d le.sil 1" % k, "execute at %s,limit=1] if entity @a[distance=..64,gamemode=!spectator] run scoreboard players set #wt%d le.sil 0" % (V, k), "execute if score #wt%d le.sil matches 300.. run %swhome_%d" % (k, FN, k)]
    w("walkers", walk, "every 10 ticks, a player within 64 of the Field"); w("walkers_s", wsec, "once a second, a player within 144 of the Field: the walkers are there, once each")
    # ------------------------------------------------------------------ the lights of the dead
    lsec = []
    for k, W in enumerate(M["lights"], 1):
        x1, z1, x2, z2 = min(q[0] for q in W), min(q[1] for q in W), max(q[0] for q in W), max(q[1] for q in W); D = "@e[type=minecraft:item_display,tag=le.sil_l%d]" % k
        lsec.append("execute %sif entity @e[%s,x=%d,y=20,z=%d,dx=%d,dy=160,dz=%d] run %slight_%d" % ("if score #faded le.sil matches 1 " if k > 3 else "", LIVE, x1 - 96, z1 - 96, x2 - x1 + 192, z2 - z1 + 192, FN, k))
        w("light_%d" % k, ["scoreboard players set #seen le.sil 0", "execute if score #l%d le.sil matches 1 as %s at @s run %slight_s%d" % (k, D, FN, k), "execute if score #l%d le.sil matches 1 if score #seen le.sil matches 0 run scoreboard players set #lt%d le.sil 5" % (k, k), "execute if score #seen le.sil matches 0 run scoreboard players set #l%d le.sil 0" % k,
            "execute if score #l%d le.sil matches 1 run return 0" % k, "scoreboard players remove #lt%d le.sil 1" % k, "execute if score #lt%d le.sil matches 1.. run return 0" % k, "execute store result score #li%d le.sil run random value 0..%d" % (k, len(W) - 1), "%slight_p%d" % (FN, k)], "once a second at night, a living player within 96 of its way: the light %d" % k)
        w("light_s%d" % k, ["execute unless score @s le.silg = #lg%d le.sil run return run kill @s" % k, "scoreboard players set #seen le.sil 1", "execute if score #faded le.sil matches 0 if entity @e[%s,distance=..12] run return run %slight_x%d" % (LIVE, FN, k), "execute if entity @e[%s,distance=..12] run return 0" % LIVE]
          + ["execute if score #li%d le.sil matches %d positioned %s ~ %s if entity @s[distance=..1.2] run scoreboard players set #li%d le.sil %d" % (k, i, n(x + .5), n(z + .5), k, (i + 1) % len(W)) for i, (x, z) in reversed(list(enumerate(W)))]
          + ["execute if score #li%d le.sil matches %d facing %s ~ %s rotated ~ 0 positioned ^ ^ ^1 run return run function last_ember:silence/light_move" % (k, i, n(x + .5), n(z + .5)) for i, (x, z) in enumerate(W)], "as the light %d at its place: one block along its way; a living player within 12 puts it out (in the fade it stands still)" % k)
        w("light_x%d" % k, ["scoreboard players set #l%d le.sil 0" % k, "scoreboard players set #seen le.sil 0", "scoreboard players set #lt%d le.sil 60" % k, "particle minecraft:smoke ~ ~ ~ 0.1 0.15 0.1 0.01 8 normal", "kill @s"], "it goes out for a minute")
        w("light_p%d" % k, ["execute if score #li%d le.sil matches %d positioned %s 64 %s if loaded ~ ~ ~ positioned over motion_blocking_no_leaves unless entity @e[%s,distance=..40] run %slight_b%d" % (k, i, n(x + .5), n(z + .5), LIVE, FN, k) for i, (x, z) in enumerate(W)], "a point of its way farther than 40 from the living, else another try in a second")
        w("light_b%d" % k, ["scoreboard players set #l%d le.sil 1" % k, "scoreboard players add #lg%d le.sil 1" % k, 'summon minecraft:item_display ~ ~%s ~ {Tags:["le.sil","le.sil_l","le.sil_l%d","le.silnew"],teleport_duration:20,view_range:3f,item:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"last_ember:silence/dead_light"}},item_display:"none"}' % (n(LIGHT_H), k),
            "scoreboard players operation @e[type=minecraft:item_display,tag=le.silnew] le.silg = #lg%d le.sil" % k, "tag @e[type=minecraft:item_display,tag=le.silnew] remove le.silnew"], "it burns")
    w("lights", lsec, "once a second at night, a player within 144 of the Field")
    w("lights_off", ["kill @e[type=minecraft:item_display,tag=le.sil_l]"] + ["scoreboard players set #l%d le.sil 0" % k for k in range(1, len(M["lights"]) + 1)], "by day there are none")
    # ------------------------------------------------------------------ the cycles
    w("quick", ["execute as @a[tag=le.thsnow] at @s unless block ~ ~ ~ minecraft:powder_snow run function last_ember:snow/out", "execute as @a[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729,gamemode=!spectator,gamemode=!creative] at @s if block ~ ~ ~ minecraft:powder_snow run function last_ember:snow/sink"] + quick
      + ["execute if score #nf le.sil matches 0 run return 0", "scoreboard players add #alt le.sil 1", "execute if score #alt le.sil matches 2.. run scoreboard players set #alt le.sil 0", "execute if score #alt le.sil matches 0 run %swalkers" % FN], "every 5 ticks while a living player is in Р3 (tag r3/quick)")
    lb = lambda i, f: f(q[i] for W in M["lights"] for q in W)
    w("second", ["scoreboard players add #half le.sil 1", "execute if score #half le.sil matches 2.. run scoreboard players set #half le.sil 0", "scoreboard players set #nf le.sil 0", "scoreboard players set #ns le.sil 0", "execute if entity %s run scoreboard players set #ns le.sil 1" % near(144),
        "execute if score #ns le.sil matches 1 if entity %s run scoreboard players set #nf le.sil 1" % near(64)] + second + second_sites + ["execute if score #ns le.sil matches 0 run return 0", "%swalkers_s" % FN, "execute if predicate last_ember:night run return run %slights" % FN, "%slights_off" % FN], "once a second while a living player is in Р3 (tag r3/second), in the overworld")
    nums = [("p", H), ("pt", H), ("pc", H), ("pw", H), ("m", [s.k for s in S]), ("fs", [s.k for s in S if s.turn]), ("wg", range(1, 5)), ("wm", range(1, 5)), ("wt", range(1, 5)), ("wk", range(1, 5)), ("l", range(1, 6)), ("li", range(1, 6)), ("lt", range(1, 6)), ("lg", range(1, 6))]
    w("setup", ["scoreboard objectives add le.sil dummy", "scoreboard objectives add le.silg dummy", "scoreboard objectives add le.silh dummy", "scoreboard objectives add le.siwin dummy", "scoreboard objectives add le.thsn dummy"] + ["scoreboard players add #%s%d le.sil 0" % (a, k) for a, b in nums for k in sorted(b)] + ["scoreboard players add #%s le.sil 0" % k for k in ("faded", "steps", "half", "alt", "nf", "ns")] + ["scoreboard players set #pn%d le.sil 0" % k for k in H], "from last_ember:load")
    w("reset", ["execute as @e[type=%s,tag=le.sil] run kill @s" % ENTS] + ["scoreboard players set #%s%d le.sil 0" % (a, k) for a, b in nums if a not in ("wg", "lg") for k in sorted(b)] + ["fill %d %d %d %d %d %d minecraft:ice replace #last_ember:silence_wet" % (h["box"][0], ICE, h["box"][1], h["box"][2], ICE, h["box"][3]) for _, h in sorted(H.items())], "ADMIN/TEST: the ice whole, every figure of the loaded chunks put anew")
    w("note", ["execute if entity @e[type=minecraft:interaction,tag=le.siln%d,distance=..8] run return run %sopen_%d" % (k, FN, k) for k in NOTES], "advancement silence/note: which note @s clicked")
    for k in NOTES: w("open_%d" % k, ["scoreboard players set @s le.siwin %d" % k, "dialog show @s last_ember:silence/note_%d" % k], "the note of the camp %d" % k)
    tp = {"field": (-452.5, 0, -1064.5), **{"p%d" % k: (h["box"][0] - 2.5, ICE + 1, h["box"][1] - 2.5) for k, h in H.items()}, **{"camp%d" % int(k): (c["yard"][0] + .5, c["o"][1] + 1, c["yard"][1] + .5) for k, c in M["camps"].items()}, "chain": (M["chain"][0][0] - 6 + .5, M["chain"][0][1] + 2, M["chain"][0][2] + .5)}
    for k, q in tp.items(): w("tp_" + k, ["execute in minecraft:overworld positioned %s %s %s positioned over motion_blocking_no_leaves run tp @s ~ ~ ~" % tuple(n(float(v)) for v in q)], "ADMIN: to the " + k)
    G_ = os.path.join(DP, "function/silence/gen"); os.makedirs(G_, exist_ok=True)
    for q in os.listdir(G_): os.remove(os.path.join(G_, q))
    for k, v in out.items(): open(os.path.join(G_, k + ".mcfunction"), "w", encoding="utf-8").write("\n".join(v) + "\n")
    # ------------------------------------------------------------------ predicates, tags, the advancement, the windows
    def js(p, o): p = os.path.join(DP, p); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ent = lambda p: {"type": "minecraft:entity_properties", "entity": "this", "predicate": p}; rides = ent({"minecraft:vehicle": {}})
    js("predicate/silence/rides.json", rides); js("predicate/silence/steps.json", {"type": "minecraft:all_of", "terms": [ent({"minecraft:flags": {"is_sneaking": False}}), {"type": "minecraft:inverted", "term": rides}]})
    js("tags/entity_type/silence_ents.json", {"values": ["minecraft:armor_stand", "minecraft:item_display", "minecraft:block_display", "minecraft:interaction"]})
    js("tags/block/silence_thin.json", {"values": ["minecraft:ice", "minecraft:frosted_ice"]}); js("tags/block/silence_wet.json", {"values": ["minecraft:water", "minecraft:frosted_ice"]})
    js("advancement/silence/note.json", {"criteria": {"c": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {"entity": ent({"minecraft:entity_type": "minecraft:interaction", "minecraft:nbt": '{Tags:["le.siln"]}'})}}}, "rewards": {"function": "last_ember:silence/note"}})
    for k, t in NOTES.items(): js("dialog/silence/note_%d.json" % k, {"type": "minecraft:notice", "title": tx(TITLES[k], "gray"), "body": [{"type": "minecraft:plain_message", "contents": tx(t.replace(" / ", "\n")), "width": 300}], "can_close_with_escape": True, "pause": False, "action": {"label": tx("Закрыть", "gray"), "width": 150}})
    # ------------------------------------------------------------------ our lines of the shared files
    from chalice_dp import in_place
    sw = M["swords"]; z9, z10, z11 = sw["9"], sw["10"], sw["11"]; g = z11["glass"]
    Z = [("silence_sword9", (z9["x"] - 6, z9["y"][0] - 3, z9["z"] - 5, z9["x"] + 6, z9["y"][1] + 3, -914), "the Sword 9"), ("silence_sword10", (z10["x"] - 5, z10["y"][0] - 3, z10["z"] - 3, z10["x"] + 5, z10["y"][1] + 3, z10["z"] + 3), "the Sword 10"),
         ("silence_sword11", (z11["x"] - 2, 59, g[1] - 1, g[2] + 1, 67, g[3] + 1), "the Sword 11 and the clear ice over it")]
    in_place(os.path.join(ROOT, "zones/zones.txt"), lambda l: l.startswith("silence_"), ["%-15s overworld box  %d %d %d  %d %d %d   # T-057: %s" % (k, *b, t) for k, b, t in Z], end=True)
    in_place(os.path.join(ROOT, "death/voids.txt"), lambda l: l.startswith(("r3_poly", "# T-057:")), ["# T-057: семь полыней: под тонким льдом и под его кольцом следа не достать"] + ["r3_poly_%d  overworld  %d %d %d  %d %d %d" % (k, h["box"][0] - 2, h["bed"] + 1, h["box"][1] - 2, h["box"][2] + 2, ICE - 1, h["box"][3] + 2) for k, h in sorted(H.items())], end=True)
    print("silence datapack: %d functions, %d groups, %d entities + 4 walkers" % (len(out), len(S), sum(len(s.L) for s in S)))


if __name__ == "__main__": sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); run(json.load(open(os.path.join(ROOT, "server/build/r3/silence.json"), encoding="utf-8")))
