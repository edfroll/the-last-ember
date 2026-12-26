#!/usr/bin/env python3
"""T-052: a whole fight in a lair of the roads of Р2 by real clients (walking, blows, the shield: only their own keys), timed. The commands of the
server only turn their heads (instead of a mouse), change what they hold (instead of the wheel) and read what a player sees; no damage, no healing,
no tp after the start (the floor under the pit). Gear: iron armour with Protection II, an iron sword, a shield, a bow with 32 arrows, 8 beef; a class without
fighting bonuses, normal difficulty.
Usage: python3 tools/build/wayside_fight.py f|h [1|2] [shield]     f: from behind the pillars as the note says; shield: they stand and block instead.
LE_LOG=1 prints what they do"""
import heapq, math, os, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools/build"), os.path.join(ROOT, "tools")]
import test_wayside as T
R, g, act, pos = T.R, T.g, T.tc.act, T.pos; END = threading.Event(); T0 = [0]; S = {}
def log(*a): os.environ.get("LE_LOG") and print(round(time.time() - T0[0], 1), *a, flush=True)
class Nav:
    def __init__(s, m):
        b = m["floor_box"]; no = {tuple(c) for c in m["pillar_cells"]} | {(q[0], q[2]) for q in m["shells"] + m["barrels"]} | {(q[0], q[2]) for q in m["pool"]} | {(m["chest"][0], m["chest"][2])}
        s.free = {(x, z) for x in range(b[0], b[3] + 1) for z in range(b[2], b[5] + 1) if (x, z) not in no and T.blk((x, m["floor"] + 1, z), "#last_ember:lair_pass") and T.blk((x, m["floor"] + 2, z), "#last_ember:lair_pass")}; s.pil = {tuple(c) for c in m["pillar_cells"]}
    def near(s, x, z): return min(s.free, key=lambda c: math.hypot(c[0] + .5 - x, c[1] + .5 - z))
    def clear(s, a, b, what=None):
        n = max(1, int(math.dist(a, b) / .2)); w = .32; bad = s.pil if what else None
        for i in range(n + 1):
            x, z = a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
            for dx, dz in ((0, 0),) if what else ((w, w), (w, -w), (-w, w), (-w, -w)):
                c = (math.floor(x + dx), math.floor(z + dz))
                if c in bad if what else c not in s.free: return False
        return True
    def path(s, a, b):
        if s.clear(a, b): return [b]
        A, B = s.near(*a), s.near(*b); Q = [(0, A)]; D = {A: 0}; P = {}
        while Q:
            _, c = heapq.heappop(Q)
            if c == B: break
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    n = (c[0] + i, c[1] + j)
                    if n == c or n not in s.free or (i and j and ((c[0] + i, c[1]) not in s.free or (c[0], c[1] + j) not in s.free)): continue
                    d = D[c] + math.hypot(i, j)
                    if d < D.get(n, 1e9): D[n] = d; P[n] = c; heapq.heappush(Q, (d + math.dist(n, B), n))
        o, c = [], B
        while c in P: o.append((c[0] + .5, c[1] + .5)); c = P[c]
        o = o[::-1] or [b]; k = max((i for i, q in enumerate(o) if s.clear(a, q)), default=0); return o[k:]
class Player(threading.Thread):
    def __init__(s, p, k, nav, solo, shield): super().__init__(daemon=True); s.p, s.k, s.nav, s.solo, s.shield = p, k, nav, solo, shield; s.keys = {}; s.low, s.blows, s.beef, s.dead, s.taken, s.last, s.stuck = 20, 0, 8, 0, 0, None, (0, None)
    def key(s, k, on):
        if s.keys.get(k, False) != on: act(s.p, f"!{k}_{'on' if on else 'off'}"); s.keys[k] = on
    def turn(s, x, y, z, q): R("execute as %s at @s run rotate @s %.1f %.1f" % (s.p, math.degrees(math.atan2(-(x - q[0]), z - q[2])), -math.degrees(math.atan2(y - q[1] - 1.62, math.hypot(x - q[0], z - q[2])))))
    def go(s, x, z, tol=.5):
        q = pos(s.p)
        if math.hypot(q[0] - x, q[2] - z) < tol: s.key("fwd", False); return True
        s.key("use", False); w = s.nav.path((q[0], q[2]), (x, z))[0]; s.turn(w[0], q[1] + 1.5, w[1], q); s.key("fwd", True); now = time.time()
        if s.stuck[1] is None or math.dist(q, s.stuck[1]) > .3: s.stuck = (now, q)
        elif now - s.stuck[0] > .9: act(s.p, "!fwd_off"); act(s.p, "!fwd_on"); s.stuck = (now, q)          # the key was lost on the way to the client
        return False
    def hit(s, x, y, z): q = pos(s.p); s.turn(x, y, z, q); act(s.p, "!hit"); s.blows += 1; time.sleep(.55)
    def eat(s): s.key("fwd", False); s.key("use", False); R(f"item replace entity {s.p} weapon.offhand with cooked_beef {s.beef}"); time.sleep(.15); s.key("use", True); time.sleep(1.9); s.key("use", False); s.beef -= 1; R(f"item replace entity {s.p} weapon.offhand with shield"); log(s.p, "ate")
    def run(s):
        while not END.is_set():
            try: s.step()
            except Exception as e: log(s.p, "error", repr(e)); time.sleep(.2)
        [act(s.p, k) for k in ("!fwd_off", "!use_off")]
    def step(s):
        h = T.hp(s.p); s.low = min(s.low, h if h is not None else 20)
        if h is not None and s.last is not None and h < s.last - .4: s.taken += s.last - h; log(s.p, f"{s.last:.1f} -> {h:.1f}")
        s.last = h
        if not h: s.dead += 1; s.dead == 1 and log(s.p, "died"); time.sleep(.5); return
        if s.dead: return time.sleep(.5)
        (s.wick if s.k == "f" else s.hermit)(h, pos(s.p))
    def bullet(s, q):
        if not S.get("shot"): return None
        v = R(f"execute at {s.p} run data get entity @e[type=minecraft:shulker_bullet,sort=nearest,limit=1,distance=..4.2] Pos"); v = [float(x) for x in __import__("re").findall(r"(-?[\d.]+(?:E-?\d+)?)d", v)]; return v if len(v) == 3 and math.hypot(v[0] - q[0], v[2] - q[2]) < 3.4 else None
    def hungry(s, h): return h <= 13 and s.beef and (T.tc.num(R(f"data get entity {s.p} foodLevel")) or 20) < 20
    def wick(s, h, q):
        w, ph = S.get("p"), S.get("ph")
        if not w: return time.sleep(.05)
        d = math.hypot(w[0] - q[0], w[2] - q[2])
        if ph == 2:
            if d > 2.6: s.go(w[0], w[2], 2.4); return
            s.key("fwd", False); s.key("use", False); s.hit(w[0], w[1] + 1.2, w[2]); return
        if s.shield and (ph in (1, 3) or d < 5):          # they stand and block
            s.key("fwd", False); s.turn(w[0], w[1] + 1.2, w[2], q); s.key("use", True); time.sleep(.05); return
        if ph in (1, 3):                                   # behind a pillar, or simply away
            if not s.nav.clear((w[0], w[2]), (q[0], q[2]), "pillars") or d > 7.6: s.key("fwd", False); return time.sleep(.05)
            C = [c for c in s.nav.free if 2 < math.hypot(c[0] + .5 - w[0], c[1] + .5 - w[2]) and math.hypot(c[0] + .5 - q[0], c[1] + .5 - q[2]) < 7 and (math.hypot(c[0] + .5 - w[0], c[1] + .5 - w[2]) > 7.8 or all(not s.nav.clear((w[0], w[2]), (c[0] + .5 + a, c[1] + .5 + b), "pillars") for a in (-.3, .3) for b in (-.3, .3)))]
            if C: c = min(C, key=lambda c: math.hypot(c[0] + .5 - q[0], c[1] + .5 - q[2]) - .6 * min(2.5, math.hypot(c[0] + .5 - w[0], c[1] + .5 - w[2]) - d)); s.go(c[0] + .5, c[1] + .5, .3)
            return
        if s.hungry(h) and d > 6: s.eat(); return
        if s.p == "Cam" or s.solo: s.go(w[0], w[2], 3.2)             # one lures it, the other waits nearer to a pillar
        elif d > 9: s.go(w[0], w[2], 8)
        else: s.key("fwd", False); time.sleep(.05)
    def hermit(s, h, q):
        own, emp = S.get("own"), S.get("emp") or []; up = q[1] > T.H["floor"] + 1.7
        if up: s.key("fwd", False); time.sleep(.1); return
        b = s.bullet(q)
        if b: s.key("fwd", False); s.hit(b[0], b[1] + .15, b[2]); return                 # they strike the bullet that has come near, as anybody would
        if s.hungry(h) and not S.get("shot"): s.eat(); return
        out = own if own and S.get("ph") == 0 else None; tgt = None
        if out and (S.get("naked") or math.hypot(out[0] - q[0], out[2] - q[2]) < 5 or not emp): tgt = out
        elif emp: L = sorted(emp, key=lambda e: math.hypot(e[0] - q[0], e[2] - q[2])); tgt = L[0]
        elif own: tgt = own
        if S.get("mine", {}).get(s.p) in emp and tgt != out: tgt = S["mine"][s.p]
        if not tgt: return time.sleep(.05)
        if not s.solo and tgt in emp:
            other = [v for k, v in S.setdefault("mine", {}).items() if k != s.p]
            if tgt in other and len(emp) > 1: tgt = min((e for e in emp if e not in other), key=lambda e: math.hypot(e[0] - q[0], e[2] - q[2]))
        S.setdefault("mine", {})[s.p] = tgt if tgt in emp else None; x, y, z = tgt
        if math.hypot(x - q[0], z - q[2]) > 2.5: s.go(x, z, 2.3); return
        s.key("fwd", False); s.hit(x, y + .6, z)
def watch(k):
    while not END.is_set():
        try:
            if k == "f": S.update(p=pos(T.W), ph=g("f.ph"))
            else: i = [j for j in range(1, 6) if T.passed("execute if entity @e[type=minecraft:shulker,tag=le.tr_hemp,scores={le.tri=%d}]" % j)]; q = T.SX; S.update(ph=g("h.ph"), naked=g("h.naked"), own=pos(T.S), emp=[(q(j)[0] + .5, float(q(j)[1]), q(j)[2] + .5) for j in i], shot=T.count("@e[type=minecraft:shulker_bullet]"))
            if g(k + ".st") != 1 or g(k + ".die") >= 0: END.set()
        except Exception as e: log("watch", repr(e))
def main():
    k = sys.argv[1]; n = 1 if "1" in sys.argv[2:] else 2; who = T.BOTH[:n]; m = T.L[k]; c = m["centre"]; T.stage(prot=True); (T.awayh if k == "h" else T.away)(); T.reset(k); T.st("lair_hold", 1); en = lambda i: i + "[enchantments={protection:2}]"; time.sleep(1)
    for p in who:
        R(f"clear {p}"); [R(f"item replace entity {p} {s} with {i}") for s, i in (("armor.head", en("iron_helmet")), ("armor.chest", en("iron_chestplate")), ("armor.legs", en("iron_leggings")), ("armor.feet", en("iron_boots")), ("weapon.mainhand", "iron_sword"), ("weapon.offhand", "shield"), ("container.1", "bow"), ("container.20", "arrow 32"))]
    for i, p in enumerate(who): T.tpp(p, c[0] - .3 + 1.4 * i, m["floor"] + 2, c[1] + .5)
    time.sleep(2); nav = Nav(m); print("     free cells", len(nav.free)); T.full(*who); R("effect clear @a"); T.st("lair_hold", 0); assert T.wait(lambda: g(k + ".st") == 1, 10, .05), "no fight"
    T0[0] = time.time(); keys = ("f.winds", "f.blasts", "f.seen", "f.missed") if k == "f" else ("h.moves", "h.breaks", "h.lifts", "h.back"); a = {q: g(q) for q in keys}; mx = g(k + ".max") - 500; threading.Thread(target=watch, args=(k,), daemon=True).start(); P = [Player(p, k, nav, n == 1, "shield" in sys.argv) for p in who]; [p.start() for p in P]; tick = 0
    while not END.is_set() and time.time() - T0[0] < 420:
        time.sleep(1); tick += 1
        if all(p.dead for p in P): break
        if tick % 10 == 0: log("owner", g(k + ".h") / 10 - 500, *[(p.p, T.hp(p.p), p.blows) for p in P], S.get("ph"), len(S.get("emp") or []))
    t = time.time() - T0[0]; END.set(); [p.join(5) for p in P]; won = g(k + ".st") == 2 or g(k + ".die") >= 0
    print(f"{k}, {n} player(s){', shields' if 'shield' in sys.argv else ''}: {'WON' if won else 'NOT won'} in {t:.0f} s; health {mx}" + ("" if won else f", left {g(k + '.h') / 10 - 500:.0f}") + ";", {q: g(q) - v for q, v in a.items()}, *[f"{p.p}: the lowest {p.low:.1f}, lost {p.taken:.0f} in all, blows {p.blows}, eaten {8 - p.beef}, died {bool(p.dead)}" for p in P], sep="\n  ")
    time.sleep(3); T.safe(); T.end(k)
if __name__ == "__main__": main()
