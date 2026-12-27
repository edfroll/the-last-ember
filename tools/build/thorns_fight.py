#!/usr/bin/env python3
"""T-051: the whole fight on the roof by real clients (walking, blows, bows: only their own keys), timed. The commands of the server only
turn their heads (instead of a mouse), change what they hold (instead of the wheel) and read what a player sees; no damage, no healing, no tp after the start.
Gear (T-053: that of tools/fight_r2.py): iron armour with Protection II, an iron sword, a bow with 64 arrows, 8 beef; a class without fighting bonuses, tier 1, normal difficulty.
Usage: python3 tools/build/thorns_fight.py [1|2] [sword]       how many players; sword = no bows; LE_LOG=1 prints what they do"""
import math, os, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [os.path.join(ROOT, "tools/build"), os.path.join(ROOT, "tools")]
import test_thorns as T
R, d, pos = T.R, T.d, T.pos; CX, CZ, ROOF, D = T.CX, T.CZ, T.ROOF, T.D
def act(p, a): T.tc.act(p, a if "\n" in a else "!quick\n" + a)          # as fast as a hand (T-053)
S = {}; END = threading.Event(); LOG = []; OFF = {0: -4, 1: 0, 2: 4}; T0 = [0]
STONE = {k: ((b[0] + b[3] + 1) / 2, (b[2] + b[5] + 1) / 2) for k, b in T.M["roof_stones"].items()}


def log(*a): LOG.append((round(time.time() - T0[0], 1), *a)); os.environ.get("LE_LOG") and print(*LOG[-1], flush=True)
def watch():
    """what a player sees: the dragon, the smoke over a strip, the fire, the thorns"""
    last = None
    while not END.is_set():
        v = T.dpos(); now = time.time(); q = {"c": d("c"), "pin": d("pin"), "st": d("st"), "bt": d("bt"), "w": [a + str(k) for a in "xz" for k in range(3) if d("w_" + a + str(k)) > 0 or d("b_" + a + str(k)) > 0]}
        if v and last and now > last[0]: q["v"] = [(a - b) / (now - last[0]) for a, b in zip(v, last[1])]
        if v: last = (now, v); q["p"] = v; q["t"] = now
        S.update(q)
        if q["st"] != 1: END.set()


def by_hatch(q, x, z):
    """round the hatch to the stairs, not through it"""
    hit = any(q[0] + (x - q[0]) * k / 12 < CX - 3.6 and CZ + 1 < q[2] + (z - q[2]) * k / 12 < CZ + 6.4 for k in range(13))
    return (CX - 2.8, max(CZ + 0.5, min(CZ + 5, q[2]))) if hit and math.hypot(q[0] - CX + 2.8, q[2] - z) > 0.6 and q[0] < CX - 3 else (x, z)
def safe_spot(p, x, z):
    """the nearest place out of the warned and the burning strips, not in the hatch"""
    best = None
    for i in range(-10, 11):
        for j in range(-10, 11):
            u, w = CX + i / 2, CZ + j / 2
            if u < CX - 3.4 and CZ + 0.8 < w < CZ + 6.6: continue
            if any((OFF[int(s[1])] - 3 < (w - CZ + .5 if s[0] == "x" else u - CX + .5) < OFF[int(s[1])] + 4) for s in S["w"]): continue
            e = math.hypot(u - x, w - z) + (0.3 if p == "Cam2" else 0) * abs(i - 3)
            if best is None or e < best[0]: best = (e, u, w)
    return best[1:] if best else (x, z)


class Player(threading.Thread):
    def __init__(s, p, stone, bow, solo): super().__init__(daemon=True); s.p, s.stone, s.bow, s.solo = p, stone, bow, solo; s.fwd = s.use = False; s.low = 20; s.blows = s.shots = 0; s.beef = 8; s.dead = 0
    def key(s, k, on):
        if getattr(s, k) != on: act(s.p, f"!{k}_{'on' if on else 'off'}"); setattr(s, k, on)
    def turn(s, x, y, z, q): R("execute as %s at @s run rotate @s %.1f %.1f" % (s.p, math.degrees(math.atan2(-(x - q[0]), z - q[2])), -math.degrees(math.atan2(y - q[1] - 1.62, math.hypot(x - q[0], z - q[2])))))
    def go(s, x, z, tol=0.45):
        q = pos(s.p)
        if math.hypot(q[0] - x, q[2] - z) < tol: s.key("fwd", False); return True
        if s.use: s.key("use", False)
        x, z = by_hatch(q, x, z); s.turn(x, q[1] + 1.4, z, q); s.key("fwd", True); return False
    def shoot(s):
        """draws for a second, aims before the head where it will be, lets go"""
        s.key("fwd", False); s.key("use", True); t = time.time()
        while time.time() - t < 1.15:
            if S["w"] and not s.ok(): s.key("use", False); return
            time.sleep(0.05)
        v, p = S.get("v", (0, 0, 0)), S["p"]; q = pos(s.p); f = math.hypot(v[0], v[2]) or 1; h = (p[0] + v[0] / f * 5, p[1] + 1.5, p[2] + v[2] / f * 5); n = math.dist(h, q) / 2.75 / 20; lead = n + 0.2 + time.time() - S["t"]
        s.turn(h[0] + v[0] * lead, h[1] + v[1] * lead + 0.05 * (n * 20) ** 2 / 2 * .9, h[2] + v[2] * lead, q); time.sleep(0.08); s.key("use", False); s.shots += 1; time.sleep(0.1)
    def ok(s): q = pos(s.p); return not any((OFF[int(w[1])] - 2.4 < (q[2] - CZ + .5 if w[0] == "x" else q[0] - CX + .5) < OFF[int(w[1])] + 3.4) for w in S["w"])
    def eat(s):
        s.key("fwd", False); s.key("use", False); R(f"item replace entity {s.p} weapon.offhand with cooked_beef {s.beef}"); time.sleep(0.15); s.key("use", True); time.sleep(1.9); s.key("use", False); s.beef -= 1; R(f"item replace entity {s.p} weapon.offhand with bow" if s.bow else f"item replace entity {s.p} weapon.offhand with air"); log(s.p, "ate")
    def run(s):
        while not END.is_set():
            try: s.step()
            except Exception as e: log(s.p, "error", repr(e)); time.sleep(0.2)
        [act(s.p, k) for k in ("!fwd_off", "!use_off")]
    def step(s):
        h = T.hp(s.p); s.low = min(s.low, h if h is not None else 20)
        if not h: s.dead += 1; s.dead == 1 and log(s.p, "died"); time.sleep(0.5); return
        if s.dead: return time.sleep(0.5)
        c = S["c"]; q = pos(s.p); food = T.tc.num(R(f"data get entity {s.p} foodLevel")) or 20
        if 90 <= c <= 93:
            m = T.muzz(c - 90, 4.6); two = not s.solo and S["pin"] == 0
            if two: s.go(*STONE[s.stone]) and time.sleep(0.05); return
            if S["pin"] != 1 and 0 < S["bt"] <= 20:          # it roared: a step back out of the bite, then at it again
                a = T.SIDE[c - 90]; s.go(m[0] - a[0] * 6, m[1] - a[1] * 6, 0.6); return
            side = 1.1 if s.stone == "north" else -1.1; a = T.SIDE[c - 90]; x, z = m[0] - a[0] * 1.6 + a[1] * side, m[1] - a[1] * 1.6 + a[0] * side
            if s.go(x, z, 0.7):
                q = pos(s.p); s.turn(m[0], ROOF + 4.3, m[1], q); act(s.p, "!hit"); s.blows += 1; time.sleep(0.52)
            return
        if S["w"] and not s.ok(): s.go(*safe_spot(s.p, q[0], q[2])); return
        s.key("fwd", False)
        if h <= 13 and food < 20 and s.beef: s.eat(); return
        if not S["w"] and c != 1 and not s.go(CX + (1.5 if s.stone == "north" else -1.5), CZ + (-3 if s.stone == "north" else 3), 1.5): return
        s.shoot() if s.bow else time.sleep(0.1)


def main():
    n = 1 if "1" in sys.argv[1:] else 2; bow = "sword" not in sys.argv; who = T.BOTH[:n]
    T.stage(True); T.quiet(); R("difficulty normal"); [T.tc.setc(1, 4, 1, p) for p in T.BOTH]; R("scoreboard objectives add t.dmg minecraft.custom:minecraft.damage_taken"); lost = lambda p: (T.tc.score(p, "t.dmg") or 0) / 10; [T.away(p) for p in T.BOTH]
    for p in who:
        R(f"clear {p}"); [R(f"item replace entity {p} {s} with {i}") for s, i in (("armor.head", "iron_helmet[enchantments={protection:2}]"), ("armor.chest", "iron_chestplate[enchantments={protection:2}]"), ("armor.legs", "iron_leggings[enchantments={protection:2}]"), ("armor.feet", "iron_boots[enchantments={protection:2}]"), ("weapon.mainhand", "iron_sword"), ("container.20", "arrow 64"))]
        bow and R(f"item replace entity {p} weapon.offhand with bow"); R(f"gamemode adventure {p}")
    for i, p in enumerate(who): T.roof(p, CX - 1 + 2 * i, CZ)
    R("effect clear @a"); [T.heal(p) for p in who]; R("effect clear @a"); assert T.wait(lambda: d("st") == 1, 15, 0.05), "no fight"
    T0[0] = time.time(); d0 = {p: lost(p) for p in who}; full = d("max") / 100; a = {k: d(k) for k in ("fires", "grips", "bites", "pins")}; w = threading.Thread(target=watch, daemon=True); w.start()
    while "p" not in S or "c" not in S: time.sleep(0.05)
    P = [Player(p, k, bow, n == 1) for p, k in zip(who, ("north", "south"))]; [p.start() for p in P]; h0 = full; tick = 0
    while not END.is_set() and time.time() - T0[0] < 600:
        time.sleep(1); tick += 1
        if tick % 10 == 0: h = T.dh(); log("dragon", h, "of", full, *[(p.p, T.hp(p.p), "blows", p.blows, "shots", p.shots) for p in P])
    t = time.time() - T0[0]; END.set(); [p.join(5) for p in P]; won = d("st") == 2 or d("die") > 0
    print(f"{n} player(s), {'sword and bow' if bow else 'sword only'}: {'WON' if won else 'not won'} in {t:.0f} s = {t / 60:.1f} min; health {full:.0f};", {k: d(k) - v for k, v in a.items()}, *[f"{p.p}: lost {lost(p.p) - d0[p.p]:.0f} in all, the lowest {p.low:.1f}, blows {p.blows}, shots {p.shots}, eaten {8 - p.beef}, died {bool(p.dead)}" for p in P], sep="\n  ")
    R("difficulty easy")


if __name__ == "__main__": main()
