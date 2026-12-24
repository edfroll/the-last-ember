#!/usr/bin/env python3
"""T-049: how fast the captain of the «Black Carrack» comes to a player he sees, by the number added to his movement_speed. A pool 41 x 26 x 7
is built for the time of the measure over the test place (1100, 200, 1100); five captains start side by side, the client (survival) hangs 29
blocks before them; what counts is a straight of 12 blocks, already under way (6..18 blocks from the wall), by the game time.
  python3 tools/build/carrack_swim.py [value ...]        without values: 0 and SWIM of carrack_dp.py, in the water
  python3 tools/build/carrack_swim.py --dry [value ...]  the same on a dry floor (at night: by day a drowned leaves alone who is out of the water)
  PLAYER=Cam2 ... another client. Server and client running, nobody else about."""
import math, os, re, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rcon as rc
R = rc.run; X, Y, Z, L, W, H, N = 1100, 200, 1100, 40, 25, 7, 5; WHO = os.environ.get("PLAYER", "Cam")
def pool(b):
    R(f"forceload add {X - 2} {Z - 2} {X + L + 2} {Z + W + 2}"); time.sleep(4); R(f"fill {X - 1} {Y - 1} {Z - 1} {X + L + 1} {Y + H} {Z + W + 1} minecraft:stone"); R(f"fill {X} {Y} {Z} {X + L} {Y + H - 1} {Z + W} {b}"); R(f"fill {X} {Y + H} {Z} {X + L} {Y + H} {Z + W} minecraft:air")
def captain():
    s = next(l for l in open(os.path.join(ROOT, "datapack/data/last_ember/function/treasury/gen/carrack/summon.mcfunction"), encoding="utf-8") if '"le.tr_cap"' in l).strip()
    s = re.sub(r"drowned \S+ \S+ \S+ ", "drowned %s %s %s ", s); return re.sub(r'"le.tr_cap","le.boss","le.tr_cstuff"', '"capm","%s"', s).replace(',"le.trnew"', "").replace("NoAI:1b", "NoAI:1b,Invulnerable:1b").replace("Rotation:[90f,0f]", "Rotation:[-90f,0f]")
def measure(v, dry):
    y = Y if dry else Y + 2; R("kill @e[tag=capm]"); R("kill @e[type=minecraft:trident]"); R(f"gamemode survival {WHO}"); [R(f"effect give {WHO} minecraft:{e} infinite 4 true") for e in ("water_breathing", "resistance", "regeneration")]; at = f"tp {WHO} {X + 31.5} {y} {Z + W / 2} 90 0"; R(at)
    for i in range(N):
        R(captain() % (X + 2.5, y, Z + 2.5 + i * 5, "cm%d" % i))
        if v: R(f"attribute @e[tag=cm{i},limit=1] minecraft:movement_speed modifier add last_ember:measure {v} add_multiplied_base")
    time.sleep(1); R("execute as @e[tag=capm] run data merge entity @s {NoAI:0b}"); tr = [[] for _ in range(N)]; t0 = time.time()
    while time.time() - t0 < 40 and not all(q and q[-1][1] > X + 18 for q in tr):
        R(at)
        for i in range(N):
            t = int(re.search(r"(\d+)", R("time query gametime")).group(1)); m = re.findall(r"(-?[\d.]+)d", R(f"data get entity @e[tag=cm{i},limit=1] Pos"))
            if len(m) == 3: tr[i].append((t, *map(float, m)))
        time.sleep(0.15)
    a = [[s for s in q if X + 6 <= s[1] <= X + 18] for q in tr]; g = [math.dist(s[0][1:], s[-1][1:]) * 20 / (s[-1][0] - s[0][0]) for s in a if len(s) > 1 and s[-1][1] - s[0][1] >= 8]
    print("%s %+.2f (movement_speed %.3f): %d of %d passes, " % ("dry  " if dry else "water", v, 0.23 * (1 + v), len(g), N) + ("%.2f / %.2f / %.2f blocks a second (least, mean, most)" % (min(g), sum(g) / len(g), max(g)) if g else "-"), flush=True); return g
if __name__ == "__main__":
    import carrack_dp
    a = sys.argv[1:]; dry = "--dry" in a; vals = [float(x) for x in a if x != "--dry"] or [0.0, carrack_dp.SWIM]
    R("time set 18000"); pool("minecraft:air" if dry else "minecraft:water")
    try: [measure(v, dry) for v in vals]
    finally:
        R("kill @e[tag=capm]"); R("kill @e[type=minecraft:trident]"); R(f"effect clear {WHO}"); R(f"gamemode creative {WHO}"); R(f"tp {WHO} 0 120 0"); R(f"fill {X - 1} {Y - 1} {Z - 1} {X + L + 1} {Y + H} {Z + W + 1} minecraft:air"); R(f"forceload remove {X - 2} {Z - 2} {X + L + 2} {Z + W + 2}"); R("time set noon")
