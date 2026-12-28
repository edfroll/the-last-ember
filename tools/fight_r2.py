#!/usr/bin/env python3
"""T-053: the fights of Р2 by real clients in the gear of the region, timed: one bot for all of them. The players walk, swim, strike, block, shoot and
eat by their own keys; the commands of the server only turn their heads (instead of a mouse), change what they hold (instead of the wheel) and read
what a player sees. No damage, no healing, no tp after the start. Who dies stays out.
Gear: iron armour with Protection II, an iron sword (under water a trident) with no enchantments, a shield (for the Maiden a torch), a bow with 32
arrows, 8 beef; a class without fighting bonuses, tier 1, difficulty normal; under water the potion of the region (water breathing).
T-055: two foes of Р1 in the gear of Р1 (chain mail and a stone sword with no enchantments, a shield, a bow with 32 arrows, 8 bread; tier 0).
Usage: python3 tools/fight_r2.py <foe>[,<foe>...] [1|2]     foes: keeper ice widow captain band ghoul centipede maiden dragon | r1band onehand; 1 or 2 players (2)
       LE_LOG=1 prints what they do; one line of the table to LE_OUT (append) if given.
Fitil and the Hermit have their own bot, tools/build/wayside_fight.py (T-052)."""
import heapq, math, os, random, re, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, "tools/build"), os.path.join(ROOT, "tools")]
import test_isle as I
import test_ebb as E
import test_passes as P
import test_hunt as H
import test_bands as TB
from passes_nav import Nav
from worldblocks import World
R, tc, wait, count, tpp, pos, passed = I.R, I.tc, I.wait, I.count, I.tpp, I.pos, I.passed; BOTH = ("Cam", "Cam2")
END = threading.Event(); T0 = [0.0]; S = {}; TAP = "!fwd_on\n!fwd_off\n!fwd_on"
def act(p, a): tc.act(p, a if "\n" in a else "!quick\n" + a)          # as fast as a hand (the double tap needs its pauses)
def log(*a): os.environ.get("LE_LOG") and print(round(time.time() - T0[0], 1), *a, flush=True)
def num(k, o): v = tc.score(k, o); return 0 if v is None else v
def many(sel): return [tuple(float(v) for v in m) for m in re.findall(r"\[(-?[\d.E-]+)d, (-?[\d.E-]+)d, (-?[\d.E-]+)d\]", R(f"execute as {sel} run data get entity @s Pos"))]
def flat(a, b): return math.hypot(a[0] - b[0], a[2] - b[2])
def aim(p, x, y, z): R(f"execute as {p} at @s anchored eyes run rotate @s facing {x:.2f} {y:.2f} {z:.2f}")


class Land:
    """the ways of a walker over the blocks of the saved world: steps, jumps of a block, falls of three; deep water only when nothing else"""
    def __init__(s, box, y1, y2): R("save-all flush"); s.w = World(box[0], box[1], box[2], box[3], y1 - 2, y2 + 4); s.n = Nav(s.w.get, box, y1, y2); s.m = {}
    def wet(s, x, y, z): return "water" in (s.w.get(math.floor(x), math.floor(y), math.floor(z)) or "")
    def moves(s, c):
        if c not in s.m: s.m[c] = [n for n, _ in s.n.moves(c, 1.0, 3.0)]
        return s.m[c]
    def cell(s, q, r=2):
        b = None; x, z = math.floor(q[0]), math.floor(q[2])
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                for t in s.n.at(x + i, z + j):
                    e = math.hypot(x + i + .5 - q[0], z + j + .5 - q[2]) + 1.5 * abs(t - q[1])
                    if b is None or e < b[0]: b = (e, (x + i, z + j, t))
        return b and b[1]
    def sees(s, a, b):
        """no block between two points (an arrow gets through)"""
        n = max(1, int(math.dist(a, b) * 4)); soft = ("air", "light", "water", "grass", "fern", "carpet", "torch", "lantern", "snow", "vine", "button", "sign", "kelp", "rail", "string")
        return all((lambda k: any(w in k for w in soft) and "block" not in k)((s.w.get(*(math.floor(a[i] + (b[i] - a[i]) * j / n) for i in range(3))) or "minecraft:air").split("[")[0]) for j in range(1, n))
    def cost(s, c): return 4 if s.wet(c[0], c[2] + .1, c[1]) else 0
    def path(s, a, b, cap=6000):
        A, B = s.cell(a), s.cell(b)
        if not A or not B: return None
        D = {A: 0.0}; pr = {}; q = [(0.0, A)]; n = 0
        while q:
            _, c = heapq.heappop(q); n += 1
            if c == B: break
            if n > cap: return None
            for m in s.moves(c):
                d = D[c] + 1 + abs(m[2] - c[2]) * .5 + s.cost(m)
                if d < D.get(m, 1e9): D[m] = d; pr[m] = c; heapq.heappush(q, (d + abs(m[0] - B[0]) + abs(m[1] - B[1]), m))
        if B not in D: return None
        o = [B]
        while o[-1] in pr: o.append(pr[o[-1]])
        return o[::-1]
    def ahead(s, a, way):
        """the furthest cell of the way he can walk to in a straight line on the level he stands on"""
        k = 1 if len(way) > 1 else 0; y = way[0][2]
        for i in range(k, min(len(way), 14)):
            c = way[i]
            if abs(c[2] - y) > .01: break
            n = max(1, int(math.dist(a, (c[0] + .5, c[1] + .5)) / .25)); ok = True
            for j in range(n + 1):
                x, z = a[0] + (c[0] + .5 - a[0]) * j / n, a[1] + (c[1] + .5 - a[1]) * j / n
                if any(not any(abs(t - y) < .01 for t in s.n.at(math.floor(x + u), math.floor(z + v))) for u in (-.32, .32) for v in (-.32, .32)): ok = False; break
            if ok: k = i
        return way[k]


class Sea:
    """the ways of a swimmer: 26 neighbours over the cells of water and air"""
    def __init__(s, box, y1, y2):
        R("save-all flush"); w = World(box[0], box[1], box[2], box[3], y1, y2); s.c = set(); soft = ("water", "kelp", "kelp_plant", "seagrass", "tall_seagrass", "air", "cave_air", "light")
        for x in range(box[0], box[2] + 1):
            for z in range(box[1], box[3] + 1):
                for y in range(y1, y2 + 1):
                    if (w.get(x, y, z) or "minecraft:air").split("[")[0][10:] in soft: s.c.add((x, y, z))
    def free(s, a, b, r=.38):
        n = int(math.dist(a, b) * 4) + 1
        return all((math.floor(a[0] + (b[0] - a[0]) * i / n + e), math.floor(a[1] + (b[1] - a[1]) * i / n + f), math.floor(a[2] + (b[2] - a[2]) * i / n + g)) in s.c for i in range(n + 1) for e in (-r, r) for f in (-.3, .3) for g in (-r, r))
    def near(s, q): c = tuple(math.floor(v) for v in q); return c if c in s.c else min((d for d in ((c[0] + i, c[1] + j, c[2] + k) for i in range(-2, 3) for j in range(-2, 3) for k in range(-2, 3)) if d in s.c), key=lambda d: math.dist((d[0] + .5, d[1] + .5, d[2] + .5), q), default=None)
    def next(s, a, b):
        """the point to swim to on the way to b"""
        if s.free(a, b): return b
        A, B = s.near(a), s.near(b)
        if not A or not B: return b
        D = {A: 0.0}; pr = {}; q = [(0.0, A)]; n = 0
        while q:
            _, c = heapq.heappop(q); n += 1
            if c == B or n > 9000: break
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for k in (-1, 0, 1):
                        m = (c[0] + i, c[1] + j, c[2] + k)
                        if m == c or any((c[0] + u, c[1] + v, c[2] + w) not in s.c for u in {0, i} for v in {0, j} for w in {0, k}): continue
                        d = D[c] + math.sqrt(abs(i) + abs(j) + abs(k)) + .35 * sum((m[0] + u, m[1], m[2] + w) not in s.c for u, w in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                        if d < D.get(m, 1e9): D[m] = d; pr[m] = c; heapq.heappush(q, (d + math.dist(m, B), m))
        if B not in D: return b
        o = [B]
        while o[-1] in pr: o.append(pr[o[-1]])
        o = [(c[0] + .5, c[1] + .5, c[2] + .5) for c in o[::-1]]; k = 1 if len(o) > 1 else 0
        for i in range(k + 1, len(o)):
            if s.free(a, o[i]): k = i
        return o[k]


class Player(threading.Thread):
    def __init__(s, p, foe, solo): super().__init__(daemon=True); s.p, s.foe, s.solo = p, foe, solo; s.keys = {}; s.low, s.beef, s.blows, s.shots, s.dead = 20.0, 8, 0, 0, 0; s.last = None; s.stuck = (0, None); s.t_hit = 0; s.m = {}
    def key(s, k, on, force=False):
        if force or s.keys.get(k, False) != on: act(s.p, f"!{k}_{'on' if on else 'off'}"); s.keys[k] = on
    def stop(s): s.key("fwd", False); s.key("jump", False)
    def hold(s, slot, it): R(f"item replace entity {s.p} weapon.{slot} with {it}")
    def run(s):
        while not END.is_set():
            try: s.step()
            except Exception as e: log(s.p, "error", repr(e)); time.sleep(.2)
        [act(s.p, k) for k in ("!fwd_off", "!back_off", "!use_off", "!jump_off", "!sneak_off")]
    def swim(s, x, y, z):
        """swims to the point (the sprint of the double tap)"""
        q = pos(s.p); e = (q[0], q[1] + .4, q[2]); w = s.foe.nav.next(e, (x, y, z)); aim(s.p, *w); now = time.time(); s.key("use", False)
        if s.keys.get("fwd") and s.stuck[1] and math.dist(q, s.stuck[1]) > .35: s.stuck = (now, q)
        elif not s.keys.get("fwd") or now - s.stuck[0] > 1.0: act(s.p, "!fwd_off\n" + TAP); s.keys["fwd"] = True; s.stuck = (now, q)
    def go(s, to, tol=.5, run=True):
        """a step of the way to the point; False: there is none"""
        q = pos(s.p)
        if s.foe.swim: s.swim(to[0], to[1] + .6, to[2]); return True
        L = s.foe.nav; way = L.path(q, to)
        if not way: return False
        if len(way) == 1 or flat(q, to) < tol: s.stop(); return True
        c = L.ahead((q[0], q[2]), way); s.key("use", False); deep = L.wet(q[0], q[1] + .9, q[2]) or s.foe.wet(q); up = c[2] - q[1]
        aim(s.p, c[0] + .5, q[1] + 1.4, c[1] + .5); now = time.time()
        s.key("jump", deep or up > .6 and math.hypot(c[0] + .5 - q[0], c[1] + .5 - q[2]) < 1.5)
        if s.keys.get("fwd") and s.stuck[1] and math.dist(q, s.stuck[1]) > .3: s.stuck = (now, q)
        elif not s.keys.get("fwd"): act(s.p, TAP if run and len(way) > 5 else "!fwd_on"); s.keys["fwd"] = True; s.stuck = (now, q)
        elif now - s.stuck[0] > .9: act(s.p, "!fwd_off\n!fwd_on"); act(s.p, "!hop"); s.stuck = (now, q)
        return True
    def hit(s, x, y, z):
        w = s.foe.pace - (time.time() - s.t_hit)
        if w > .3 and s.foe.off == "shield" and not s.foe.swim and not s.foe.kite and h_near(s.foe, pos(s.p), 3.6): aim(s.p, x, y, z); s.key("use", True); time.sleep(max(0, w - .1)); s.key("use", False)          # the shield up between two blows
        elif w > 0: time.sleep(w)
        s.key("use", False); aim(s.p, x, y, z); act(s.p, "!hit"); s.t_hit = time.time(); s.blows += 1; os.environ.get("LE_LOG") == "2" and log(s.p, "strikes at", round(math.dist(pos(s.p), (x, y, z)), 1))
        if s.foe.kite and s.step_ok(x, z): s.key("back", True); time.sleep(max(0, s.foe.pace - .4)); s.key("back", False)          # out of reach of an axe while the arm rests
    def step_ok(s, x, z):
        """behind him there is floor of his level for two steps"""
        q = pos(s.p); d = max(.1, math.hypot(q[0] - x, q[2] - z)); return all(any(abs(t - q[1]) < .6 for t in s.foe.nav.n.at(math.floor(q[0] + (q[0] - x) / d * k), math.floor(q[2] + (q[2] - z) / d * k))) for k in (1, 2))
    def shoot(s, t):
        """draws for a second, aims over the target, lets go"""
        s.stop(); s.hold("offhand", "bow"); time.sleep(.1); s.hold("mainhand", "air"); s.key("use", True); time.sleep(1.15); e = s.foe.again(t); q = pos(s.p); n = math.dist(e[:3], q) / 2.75; aim(s.p, e[0], e[1] + e[3] + .05 * n * n / 2, e[2]); time.sleep(.08); s.key("use", False); s.shots += 1; time.sleep(.15)
        s.hold("mainhand", s.foe.weapon); s.hold("offhand", s.foe.off); log(s.p, "shot", [round(v) for v in e])
    def eat(s):
        s.stop(); s.key("use", False); sl, back = ("mainhand", s.foe.weapon) if s.foe.swim else ("offhand", s.foe.off); s.hold(sl, f"{s.foe.food} {s.beef}"); time.sleep(.15); s.key("use", True); time.sleep(1.9); s.key("use", False)
        s.beef -= 1; s.hold(sl, back); log(s.p, "ate")
    def away(s, q, E, r=9):
        """from the foes, along what can be walked"""
        L = s.foe.nav; A = L.cell(q); D = {A: 0}; Q = [A]
        for c in Q:
            if D[c] >= r: continue
            for m in L.moves(c):
                if m not in D and not L.cost(m) and abs(m[2] - c[2]) <= 1: D[m] = D[c] + 1; Q.append(m)
        f = lambda c: min(math.hypot(c[0] + .5 - e[0], c[1] + .5 - e[2]) for e in E) - .15 * D[c]; b = max(D, key=f); return s.go((b[0] + .5, b[2], b[1] + .5))
    def step(s):
        h = tc.hp(s.p); s.low = min(s.low, h if h is not None else 20)
        if h is not None and s.last is not None and h < s.last - .4: log(s.p, f"{s.last:.1f} -> {h:.1f}", *(who_near(s.p) if os.environ.get("LE_LOG") == "2" else ()))
        s.last = h
        if h is None: return time.sleep(.2)
        if h <= 0: time.sleep(.3); return
        if s.dead: return time.sleep(.5)
        q = pos(s.p)
        if s.foe.special(s, h, q): return
        T = s.foe.targets(s, q); near = min((math.dist(q, t[:3]) for t in S.get("E", ())), default=99)
        if s.beef and h <= 13 and (tc.num(R(f"data get entity {s.p} foodLevel")) or 20) < 20:
            if near > 5 or h <= 6 and near > 3: return s.eat()
            if h <= 8 and not s.foe.swim and s.foe.flee and S.get("E") and time.time() - s.m.get("flee", 0) > 8:          # out of reach first, for four seconds at most
                t = time.time()
                while time.time() - t < 4 and not END.is_set() and min((math.dist(pos(s.p), e[:3]) for e in S["E"]), default=99) < 7: s.away(pos(s.p), S["E"])
                s.m["flee"] = time.time(); return s.eat()
        if not T: s.foe.idle(s, q); return
        t = T[0]; d, dy = flat(q, t), t[1] - q[1]
        if s.foe.swim:
            if math.dist((q[0], q[1] + .4, q[2]), (t[0], t[1] + t[3], t[2])) <= 2.6 + t[4]: aim(s.p, t[0], t[1] + t[3], t[2]); return s.hit(t[0], t[1] + t[3], t[2])
            return s.swim(t[0], t[1] + t[3], t[2])
        if d <= 2.6 + t[4] and -2.6 < dy < 2.4: s.stop(); return s.hit(t[0], t[1] + t[3], t[2])
        if t[5] and d > 7 and s.shots < 32 and s.foe.nav.sees((q[0], q[1] + 1.6, q[2]), (t[0], t[1] + t[3], t[2])): return s.shoot(t)
        if not s.go(t[:3], 2.2):
            if d < 30 and s.shots < 32 and s.foe.nav.sees((q[0], q[1] + 1.6, q[2]), (t[0], t[1] + t[3], t[2])): return s.shoot(t)
            s.stop(); time.sleep(.1)
def who_near(p):
    """for the log: what is on him and who stands within 5 of him"""
    return [re.findall(r'id: "minecraft:(\w+)"', R(f"data get entity {p} active_effects")), re.findall(r"^(.+?) has the following", R(f"execute at {p} as @e[type=#last_ember:monsters,distance=..5] run data get entity @s Pos"), re.M), {k: v for k, v in S.items() if k == "hus"}]
def h_near(foe, q, r): return any(math.dist(q, e[:3]) < r for e in S.get("E", ()))


class Foe:
    """what differs: the start, what a player sees, whom to strike first. A target: (x, y, z of the feet, height to aim at, half its width over .3, shoot at it from afar)"""
    weapon, off, pace, swim, flee, name = "iron_sword", "shield", .64, False, True, ""; box, kite = None, False; armour, food, tier = ("iron", "[enchantments={protection:2}]"), "cooked_beef", 1
    def wet(s, q): return False
    def special(s, p, h, q): return False
    def idle(s, p, q): p.stop(); time.sleep(.1)
    def targets(s, p, q): return sorted(S.get("E", ()), key=lambda e: math.dist(q, e[:3]))
    def again(s, t): return min(S.get("E") or [t], key=lambda e: math.dist(e[:3], t[:3]))
    def left(s): return (tc.hp(s.one) or 500) - 500
    def end(s): pass

class Keeper(Foe):
    name, weapon, pace, swim, one = "the keeper of the temple", "trident", .95, True, I.B1
    def start(s, who): I.stage(); I.safe(*BOTH); I.gills(*BOTH); I.fresh(); assert I.ready(); m = I.MID; s.nav = Sea((int(m[0]) - 12, int(m[2]) - 12, int(m[0]) + 12, int(m[2]) + 12), 38, 57)
    def go(s, who): return I.wake(*who)
    def look(s): S["E"] = [(*q, 1.0, 1.0, False) for q in many(I.B1)] + [(*q, .4, .4, False) for q in many("@e[type=minecraft:guardian,distance=0..,x=-1411,y=45,z=59]")[:2]]
    def on(s): return I.sc("#st") == 1
    def won(s): return I.sc("#st") == 2
    def end(s): I.fresh()
class Ice(Foe):
    name, one = "the mistress of the Ice Grotto", P.W1
    def start(s, who): P.stage(); P.safe(*BOTH); P.lair(); b = P.I["mid"]; s.nav = Land((-824, -191, -794, -174), 188, 200)
    def go(s, who): [P.hall(p, 5, 2 * i - 1) for i, p in enumerate(who)]; return wait(lambda: P.sc("#i.st") == 1, 6, .05)
    def look(s): S["str"] = many(P.STR); S["boss"] = many(P.W1); S["pots"] = [k for k, v in enumerate(P.pots()) if v == "W"]; S["steam"] = P.sc("#i.ht") > 0; S["iced"] = P.sc("#i.cg") > 0 and [p for p in BOTH if passed(f"execute if entity @a[name={p},tag=le.iced]")]; S["E"] = [(*q, 1.0, .1, False) for q in S["str"]] + [(*q, 1.3, .1, False) for q in S["boss"]]
    def special(s, p, h, q):
        """they free each other from the ice; a cauldron is tipped over when it steams, or when it is near"""
        o = [m for m in S.get("iced") or () if m != p.p]
        if o: m = pos(o[0]); return flat(q, m) > 2.2 and p.go(m, 2.0)
        L = [(flat(q, (c[0] + .5, 0, c[2] + .5)), k, c) for k, c in enumerate(P.I["cauldrons"]) if k in S.get("pots", ())]
        if not L or p.p in (S.get("iced") or ()): return False
        d, k, c = min(L)
        if not S.get("steam") and d > 4: return False
        if d > 2.5: return p.go((c[0] + .5, c[1], c[2] + .5), 2.2) and flat(pos(p.p), (c[0] + .5, 0, c[2] + .5)) > 2.6
        p.stop(); p.key("use", False); aim(p.p, c[0] + .5, c[1] + .6, c[2] + .5); time.sleep(.1); act(p.p, "!use"); act(p.p, "!sneak_off"); log(p.p, "a cauldron"); time.sleep(.3); return True
    def on(s): return P.sc("#i.st") == 1
    def won(s): return P.sc("#i.st") == 2
    def left(s): return P.share()[0] / 100
    def end(s): P.ice("reset")
class Widow(Foe):
    kite = True          # her two men bear axes: 6 of 20 a blow through this armour, and an axe puts the shield down
    name, one = "the host of the Cave of the Ebb", E.W1
    def start(s, who): E.tstage(); s.nav = Land((-1236, -162, -1207, -139), 59, 70); s.low = E.L; s.pick = {}
    def go(s, who): r = E.wwake(*who); return r
    def wet(s, q): return S.get("wt", 0) >= 5 and s.low[0] <= q[0] < s.low[3] + 1 and s.low[2] <= q[2] < s.low[5] + 1 and q[1] < 62.4
    def look(s): S["wt"] = E.W("wt"); S["hid"] = "invisibility" in R(f"data get entity {E.W1} active_effects"); S["men"] = many(E.MEN); S["boss"] = many(E.W1); S["E"] = [(*q, 1.1, 0, False) for q in S["men"]] + [(*q, 1.1, 0, True) for q in S["boss"]]
    def targets(s, p, q):
        L = super().targets(p, q)
        if S.get("hid") and S["boss"]:          # four doubles round her: he strikes at one of the five, another after every blow
            t, k = s.pick.get(p.p, (0, 0))          # (the same one until he has struck at it)
            if t != p.blows + 1: k = random.randrange(5); s.pick[p.p] = (p.blows + 1, k)
            if k and flat(q, S["boss"][0]) < 3.5: b = S["boss"][0]; a = k * math.pi / 2 + .6; L = [e if e[:3] != b else (b[0] + 2.2 * math.cos(a), b[1], b[2] + 2.2 * math.sin(a), 1.1, 0, False) for e in L]
        return L
    def on(s): return E.W("st") == 1
    def won(s): return E.W("st") == 2
    def end(s): E.tw("reset")
class Captain(Foe):
    name, weapon, pace, swim, one = "the host of the Black Carrack", "trident", .95, True, E.CP
    def start(s, who): E.cstage(); s.nav = Sea((-1356, -274, -1304, -244), 36, 64)
    def go(s, who): return E.cwake(*who)
    def look(s): S["E"] = [(*q, .9, 0, False) for q in many(E.CREW)] + [(*q, 1.2, .1, False) for q in many(E.CP)]
    def on(s): return E.C("st") == 1
    def won(s): return E.C("st") == 2
    def end(s): E.cw("reset")
class Band(Foe):
    kite = True
    name, one = "the whole band of the Ebb", E.BAND
    def start(s, who): E.bstage(); assert E.band(1); r = E.S["camp_1"]["rect"]; L = E.S["camp_1"]["L"]; s.nav = Land((r[0] - 18, r[1] - 18, r[2] + 18, r[3] + 18), L - 8, L + 14)
    def go(s, who):
        x, y, z = s.cen(); c = [s.nav.cell((x + 17 * math.cos(a / 8 * math.pi), y, z + 17 * math.sin(a / 8 * math.pi))) for a in range(16)]; ok = [v for v in c if v and s.nav.path((v[0] + .5, v[2], v[1] + .5), (x, y, z))]; v = min(ok, key=lambda v: abs(v[2] - y))
        [tpp(p, v[0] + .5 + .8 * i, v[2] + .1, v[1] + .5) for i, p in enumerate(who)]; time.sleep(.5); return True
    def cen(s): return E.cen(1)
    def look(s): m = many("@e[tag=le.eb_m,type=minecraft:vindicator]"); a = many("@e[tag=le.eb_m,type=minecraft:pillager]"); S["E"] = [(*q, 1.1, 0, True) for q in m] + [(*q, 1.1, 0, True) for q in a]; S["n"] = len(S["E"])
    def on(s): return E.sc("#routed") != 1
    def won(s): return E.sc("#routed") == 1
    def left(s): return sum(float(v) for v in re.findall(r"data: ([\d.]+)f", R(f"execute as {E.BAND} run data get entity @s Health")))
    def end(s): R("function last_ember:ebb/reset"); E.fl(1, False)
class Ghoul(Foe):
    name, one = "the monster of the contract of the Harbor", H.GM
    def start(s, who): s.nav = Land((-1286, 140, -1238, 176), 61, 72); H.ghoul((-1262.5, 64, 148.5)); H.unstage()
    def go(s, who): [tpp(p, -1262.5 + 2 * i, 64, 148.5) for i, p in enumerate(who)]; return H.ms(H.G) is not None
    def look(s): S["hus"] = H.ms(H.G); S["boss"] = many(H.GM); S["E"] = [(*q, 1.2, .1, False) for q in S["boss"]] + [(*q, 1.0, 0, False) for q in many("@e[type=#last_ember:monsters,tag=!le.cmain,x=-1262,y=64,z=148,distance=..24]")]          # its brood and whoever else of the drowned of the Harbor climbs up at night
    def targets(s, p, q): return [e for e in super().targets(p, q) if e[1] > 62.6 or math.dist(e[:3], q) < 3.6]          # who swims is struck from the boards when he is in reach
    def special(s, p, h, q):
        if S.get("hus") in (2, 3) and S.get("boss"): b = S["boss"][0]; p.stop(); aim(p.p, b[0], b[1] + 1, b[2]); p.key("use", True); time.sleep(.05); return True          # it boils: the shield up, towards the place
        return False
    def idle(s, p, q):
        x = -1264.5 if p.p == "Cam" else -1261.5
        if flat(q, (x, 0, 148)) > 1.5: p.go((x, 64, 148), .8)
        else: p.stop(); time.sleep(.05)
    def on(s): return H.S(H.G, "s") == 4 and H.S(H.G, "m") == 1
    def won(s): return H.S(H.G, "s") >= 5
    def end(s): H.reset(H.G)
class Centipede(Foe):
    name, one = "the monster of the contract of the caves", H.CM; off = "shield"
    def start(s, who): s.nav = Land((-866, -248, -841, -222), 60, 68); H.cent(False); H.unstage()
    def go(s, who): [tpp(p, H.CX - 4 + 8 * i, 62, H.CZ + 4, 180) for i, p in enumerate(who)]; act(who[0], "!fwd_on"); r = wait(lambda: H.ms(H.C, "le.ls") == 2, 5, .05); act(who[0], "!fwd_off"); return r
    def look(s): S["hus"] = H.ms(H.C); S["mark"] = many("@e[type=minecraft:marker,tag=le.hcp]"); b = many(H.HB); S["boxes"] = [q for q in b if q[1] > 61.4]; S["E"] = [(*q, .35, .4, False) for q in S["boxes"]] if S["hus"] in (5, 6, 7) else []; S["boss"] = many(H.CM)
    def special(s, p, h, q):
        """under the ground: one stamps and runs off, the other waits still; alone: a few steps of noise, then he sneaks aside"""
        if S.get("E"): p.key("sneak", False); return False
        b = (S.get("boss") or [q])[0]; d = flat(q, b); loud = p.solo or (p.p == "Cam") != BAIT["dead"]          # who is left makes the noise himself
        if p.beef and h <= 13 and d > 4 and (tc.num(R(f"data get entity {p.p} foodLevel")) or 20) < 20: p.eat(); return True
        if S.get("hus") in (3, 4) or d < (3.4 if p.solo else 4.5):          # it hums under him, or is about to
            if S.get("hus") in (3, 4) and d < 5: p.key("sneak", False); p.away(q, [b], 7) if loud or d < 3.4 else p.stop()
            else: p.key("sneak", True); p.away(q, [b], 7)
            return True
        if loud and S.get("hus") in (1, 8, None): p.key("sneak", False); a = time.time() * 1.1; p.go((H.CX + 4.5 * math.cos(a), 62, H.CZ + 4.5 * math.sin(a)), .4, False); return True
        p.key("sneak", True); p.stop(); time.sleep(.05); return True
    def on(s): return H.S(H.C, "s") in (3, 4) and H.S(H.C, "m") == 1
    def won(s): return H.S(H.C, "s") >= 5
    def end(s): H.uncave()
class Maiden(Foe):
    name, one, off = "the monster of the contract of the Black Lake", H.MM, "torch"
    def start(s, who): s.nav = Land((-958, -200, -900, -186), 51, 60); H.lake(); H.unstage()
    def go(s, who): [tpp(p, -934.5 + 2 * i, 53, -193.5) for i, p in enumerate(who)]; return H.ms(H.D) is not None
    def look(s): S["hus"] = H.ms(H.D); S["lit"] = H.hu("m_lit"); S["boss"] = many(H.MM); S["E"] = [(*q, 1.1, 0, False) for q in S["boss"] if S["hus"] == 1 and q[1] > 51.2]
    def targets(s, p, q): return [e for e in S.get("E", ()) if math.dist(e[:3], q) < 7]
    def idle(s, p, q):
        x = -934.5 if p.p == "Cam" else -932.5
        if flat(q, (x, 0, -193.5)) > 1.5: p.go((x, 53, -193.5), .8, False)
        else: p.stop(); time.sleep(.05)
    def on(s): return H.S(H.D, "s") == 4 and H.S(H.D, "m") == 1
    def won(s): return H.S(H.D, "s") >= 5
    def end(s): H.reset(H.D)
class R1(Foe):
    """what the chapter I gives without the treasuries"""
    weapon, armour, food, tier, kite = "stone_sword", ("chainmail", ""), "bread", 0, True
class BandR1(R1, Band):
    name, one = "the band of One-Hand in its first camp", TB.BAND
    def start(s, who): TB.stage("normal", False); assert TB.band_reset(1); r = TB.S["camp_1"]["rect"]; L = int(TB.S["camp_1"]["L"]); s.nav = Land((r[0] - 18, r[1] - 18, r[2] + 18, r[3] + 18), L - 8, L + 14)
    def cen(s): return TB.cen(1)
    def look(s): m = many("@e[tag=le.bnd_r1,type=minecraft:vindicator]"); a = many("@e[tag=le.bnd_r1,type=minecraft:pillager]"); S["E"] = [(*q, 1.1, 0, True) for q in m] + [(*q, 1.1, 0, True) for q in a]; S["n"] = len(S["E"])
    def on(s): return TB.sc("#routed") != 1
    def won(s): return TB.sc("#routed") == 1
    def end(s): R("function last_ember:bands/reset"); TB.fl(1, False)
class OneHand(R1):
    name, one = "the host of the cellar of the Mill", TB.ONE
    def start(s, who): TB.stage("normal", False); TB.mill_reset(); s.nav = Land((-256, -308, -231, -294), 102, 114)
    def go(s, who): x, y, z, _ = TB.MP["seat"]; [tpp(p, x - 4 - i, y, z + i) for i, p in enumerate(who)]; return wait(lambda: num("#m.st", "le.tr") == 1, 4, .05)
    def look(s): S["E"] = [(*q, 1.3, .1, False) for q in many(TB.ONE)] + [(*q, 1.1, 0, False) for q in many("@e[tag=le.tr_mguard]")] + [(*q, 1.1, 0, True) for q in many("@e[type=minecraft:pillager,tag=le.tr_march]")]; S["n"] = len(S["E"])
    def on(s): return num("#m.st", "le.tr") == 1
    def won(s): return num("#m.st", "le.tr") == 2
    def end(s): R("function last_ember:treasury/gen/mill/reset"); TB.flm(False)
BAIT = {"dead": False}
FOES = dict(keeper=Keeper, ice=Ice, widow=Widow, captain=Captain, band=Band, ghoul=Ghoul, centipede=Centipede, maiden=Maiden, r1band=BandR1, onehand=OneHand)


def gear(p, foe):
    """what a player of Р2 has; health and food full, no effects but the potion of the region under water"""
    R(f"gamemode survival {p}"); R(f"clear {p}"); en = lambda i: i.replace("iron", foe.armour[0]) + foe.armour[1]
    for a, v in (("max_health", 20), ("knockback_resistance", 0), ("armor", 0)): R(f"attribute {p} minecraft:{a} base set {v}")
    for s, i in (("armor.head", en("iron_helmet")), ("armor.chest", en("iron_chestplate")), ("armor.legs", en("iron_leggings")), ("armor.feet", en("iron_boots")), ("weapon.mainhand", foe.weapon), ("weapon.offhand", foe.off), ("container.20", "arrow 32")): R(f"item replace entity {p} {s} with {i}")
    R(f"effect clear {p}"); R(f"effect give {p} minecraft:instant_health 1 10 true"); R(f"effect give {p} minecraft:saturation 1 20 true"); time.sleep(.3); [act(p, k) for k in ("!fwd_off", "!use_off", "!jump_off", "!sneak_off")]
def ready(p, foe): R(f"effect clear {p}"); foe.swim and R(f"effect give {p} minecraft:water_breathing 480 0 true")
def taken(p): return num(p, "t.dmg") / 10
def fight(k, n):
    who = BOTH[:n]; foe = FOES[k](); S.clear(); END.clear(); BAIT["dead"] = False; foe.start(who); R("scoreboard players set #tiersync le.alt 0"); [R(f"execute as {p} run function last_ember:char/set {{race:1,class:4,tier:{foe.tier}}}") for p in BOTH]; time.sleep(.6); R("difficulty normal"); R("scoreboard objectives add t.dmg minecraft.custom:minecraft.damage_taken")
    for p in BOTH:
        if p not in who: tpp(p, *(I.FAR if k == "keeper" else E.FAR)); I.safe(p)
    [gear(p, foe) for p in who]; ok = foe.go(who); [ready(p, foe) for p in who]; [act(p, "!fwd_off") for p in who]; ok = ok and (wait(foe.on, 6) or print(k, "the state", {i: H.S(H.C, i) for i in "sm"}))
    if not ok: print(f"{k}, {n}: no fight began"); foe.end(); return None
    R("scoreboard objectives add t.dth deathCount"); z0 = {p: num(p, "t.dth") for p in who}; d0 = {p: taken(p) for p in who}; T0[0] = time.time(); foe.look(); full = foe.left(); L = [Player(p, foe, n == 1) for p in who]
    def watch():
        off = 0
        while not END.is_set():
            try:
                foe.look(); off = 0 if foe.on() else off + 1
                for x in L:          # (the client of a dead one is back in half a second: his health alone may miss it)
                    if not x.dead and num(x.p, "t.dth") > z0[x.p]: x.dead = 1; log(x.p, "died")
                if off >= 2: END.set()
            except Exception as e: log("watch", repr(e))
    threading.Thread(target=watch, daemon=True).start(); [p.start() for p in L]; tick = 0; rest = full
    while not END.is_set() and time.time() - T0[0] < 480:
        time.sleep(1); tick += 1; BAIT["dead"] = bool(L[0].dead)
        if all(p.dead for p in L): break
        if tick % 5 == 0:
            try: rest = foe.left()
            except Exception: pass
        if tick % 10 == 0: log("the foe", round(rest), "of", round(full), {a: b for a, b in S.items() if a in ("hus", "hid", "wt", "n", "pots", "steam", "iced")}, *[(p.p, p.last, p.blows, p.shots) for p in L])
    t = time.time() - T0[0]; END.set(); [p.join(6) for p in L]; won = foe.won(); r = [(p.p, round(taken(p.p) - d0[p.p]), round(p.low, 1), p.blows, p.shots, 8 - p.beef, bool(p.dead)) for p in L]
    print(f"{k} ({foe.name}), {n} player(s): {'WON' if won else 'NOT won'} in {t:.0f} s; its health {full:.0f}" + ("" if won else f", left {rest:.0f}"), *[f"{a}: lost {b} in all, the lowest {c}, blows {d}, shots {e}, eaten {f}, died {g}" for a, b, c, d, e, f, g in r], sep="\n  ", flush=True)
    if os.environ.get("LE_OUT"): open(os.environ["LE_OUT"], "a").write(f"{k}\t{n}\t{'won' if won else 'lost'}\t{t:.0f}\t{full:.0f}\t{rest if not won else 0:.0f}\t{r}\n")
    time.sleep(2); I.safe(*BOTH); foe.end(); R("kill @e[type=minecraft:item]"); return won
def main():
    a = sys.argv[1:]; n = 1 if "1" in a else 2
    for k in (a[0].split(",") if a else [k for k in FOES if k not in ("r1band", "onehand")]):
        if k == "dragon": import thorns_fight; sys.argv = ["", str(n)]; thorns_fight.main(); continue
        fight(k, n)
    [act(p, "!sneak_off") for p in BOTH]; R("difficulty easy")
if __name__ == "__main__": main()
