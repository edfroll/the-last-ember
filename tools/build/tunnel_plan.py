#!/usr/bin/env python3
"""T-048: the Secret Tunnel (Р2): every number of the place on the frame of T-041 (ground.npz). Read by tunnel_build.py (the blocks),
tunnel_dp.py (datapack), tunnel_check.py, passes_routes.py. y of a floor = its block; feet = floor + 1; heights of the way in half blocks.

  python3 tools/build/tunnel_plan.py        the stop conditions of HQ and docs/reports/T-048/tunnel_plan.png (section along the way, top views)"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chalice_plan import Before, D, X0, Z0, gh, ROOT, OUT, AIR, WATER
BOXES = {"tunnel": (-926, 14, -894, 142, 62, 116), "tunnel_bed": (-952, 138, -902, 190, 62, 90)}      # x1 z1 x2 z2 y1 y2; the same x and z in tunnel_step.sh
KIND = D["kind"]
def kd(x, z): return int(KIND[z - Z0, x - X0])
DOOR = (-918, 84, 20); DOOR_KEEP = (-924, 18, -911, 24)      # the shortcut door of T-041 and its niche: not touched
PAD = (-907, 143, -894, 156)                                  # the pad of the bonfire 16: not touched

# ------------------------------------------------------------------ the way
ZS, ZN = 138, 27                                              # the first and the last cells of the tunnel (5 wide); the exit is z 26..25
SHIFT = (108, 52)                                             # south of the first the middle is x -905, then -906, north of the second -907
def ax(z): return -905 if z > SHIFT[0] else -906 if z > SHIFT[1] else -907
def feet2(z):
    """the feet of the way at row z, in half blocks: 73 at the portal, 79 at the collapse, 84 at the northern exit; the last step to the
    mound before the shortcut door (85) is a half slab in the exit"""
    if z <= 25: return 169
    if z > 88: return 146 + min(12, max(0, (135 - z) // 3))
    return 158 + min(10, max(0, (72 - z) // 4 + (z <= 72)))
def feet(z): return feet2(z) / 2
def top(z): return math.ceil(feet(z)) + 2                      # the last air block of the vault (three high)
EXIT = (-908, -907); EXIT_Z = (26, 25)
def channel(z): return ax(z) + 2
# ------------------------------------------------------------------ the collapse and the river
F79 = 79; HOLE = (87, 78)                                      # the floor is gone in these rows, but for the channel
RX = (ax(80) - 2, ax(80) + 1)                                  # the columns of the hole
BED, WAT = 72, 74                                              # the bed of the river (a block); the water is 73 and 74, three blocks of air under the floor
RIVER = (-918, -909, 81, 84)                                   # the river goes west: x1 x2 z1 z2
NICHE = (-923, -919, 80, 85)                                   # its dry end: feet 75
BARREL = (-923, 75, 82)
BACK = [(-922, -921, 86, 91)]                                  # south out of the niche, then east by four steps into the tunnel, south of the hole
BACK_E = (-920, -909, 90, 91); BACK_STEPS = (-917, -916, -915, -914)
# ------------------------------------------------------------------ the southern portal
ARCH = (-908, -902, 139, 140)                                  # the arch of the aqueduct: its two piers, its two rows; the opening 5 wide, 4 high is x -907..-903
SIDE = (-908, 73, 138)                                         # the way in: 1 x 2 in its western wall, seen from the west only
YARD = (-912, 137, -909, 142)                                  # the hollow before it: feet 73
# ------------------------------------------------------------------ the dry bed: its middle line
BED_LINE = [(-906, 141), (-912, 142), (-918, 146), (-921, 150), (-923, 155), (-928, 160), (-931, 166), (-937, 171)]
SIGNS = [(134, "w"), (112, "w"), (92, "e"), (74, "w"), (29, "w")]                       # row and wall of the five signs
WORDS = ["Вода шла здесь раньше нас. Иди за ней, только в другую сторону.", "Пили из ладоней. Здесь пресная, у моря солёная. Одна и та же вода.", "Жёлоб клали на века. Пол на сто лет. Держись жёлоба.",
         "Свет погас. Слышно, как внизу идёт то, что осталось от реки.", "Донеси до озера и не расплескай. Я расплескал."]
SPIDERS = [(-906, 66), (-907, 52), (-906, 40)]


def tunnel_air():
    """the hollow of the way: {(x, y, z)}"""
    H = set()
    for z in range(ZN, ZS + 1):
        for x in range(ax(z) - 2, ax(z) + 3):
            for y in range(math.floor(feet(z)), top(z) + 1): H.add((x, y, z))
    for z in EXIT_Z:
        for x in EXIT:
            for y in (84, 85, 86, 87)[: 3 if z == 26 else 4]: H.add((x, y, z))
    return H
def deep_air():
    """the hollow under the way: the hole, the river, the niche, the way back; {cell: 'air'|'water'}"""
    H = {}
    for x in range(RX[0], RX[1] + 1):
        for z in range(HOLE[1], HOLE[0] + 1):
            for y in range(BED + 1, F79): H[(x, y, z)] = "water" if y <= WAT else "air"
    x1, x2, z1, z2 = RIVER
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(BED + 1, WAT + 4): H[(x, y, z)] = "water" if y <= WAT else "air"
    x1, x2, z1, z2 = NICHE
    for x in range(x1, x2 + 1):
        for z in range(z1, z2 + 1):
            for y in range(WAT + 1, WAT + 4 + (x1 < x < x2 and z1 < z < z2)): H[(x, y, z)] = "air"
    for x1, x2, z1, z2 in BACK:
        for x in range(x1, x2 + 1):
            for z in range(z1, z2 + 1):
                for y in range(75, 78): H[(x, y, z)] = "air"
    f = 75
    for x in range(BACK_E[0], BACK_E[1] + 1):
        if x in BACK_STEPS: f += 1
        for z in range(BACK_E[2], BACK_E[3] + 1):
            for y in range(f - (x in BACK_STEPS), f + 3 + (x + 1 in BACK_STEPS)): H[(x, y, z)] = "air"
    return H
def road(x, z): return any(kd(x + i, z + j) in (2, 3) for i in (-1, 0, 1) for j in (-1, 0, 1))
def bed():
    """the dry bed: {(x, z): depth 1..2 (0 at its edge)}, three wide along BED_LINE, broken off at the road and where it ends"""
    from castle_build import vnoise3
    out = {}; cum = 0; line = []
    for (x1, z1), (x2, z2) in zip(BED_LINE, BED_LINE[1:]):
        n = int(math.hypot(x2 - x1, z2 - z1) * 4)
        for i in range(n): line.append((x1 + (x2 - x1) * i / n, z1 + (z2 - z1) * i / n))
    for i, (px, pz) in enumerate(line):
        t = i / len(line); w = 1.0 if t < 0.85 else 1.0 - (t - 0.85) * 5
        px += 1.2 * (vnoise3(int(px), 3, int(pz), 6.0, 4801) - 0.5) * (t > 0.2)
        for x in range(int(px) - 3, int(px) + 4):
            for z in range(int(pz) - 3, int(pz) + 4):
                d = math.hypot(x + 0.5 - px, z + 0.5 - pz)
                if d <= w + 0.55: out[(x, z)] = max(out.get((x, z), 0), 2 if d <= 0.8 and 0.12 < t < 0.9 else 1)
    return {c: v for c, v in out.items() if not (PAD[0] <= c[0] <= PAD[2] and PAD[1] <= c[1] <= PAD[3]) and kd(*c) not in (2, 3, 4, 5) and not road(*c) and c[1] >= 141}


def checks(out=print):
    bad = []
    def rep(ok, t): bad.append(t) if not ok else None; out(("  ok   " if ok else "  STOP ") + t)
    H = tunnel_air(); G = deep_air(); cov = {}
    for x, y, z in H:
        if z <= ZS - 6 and z >= ZN + 4: cov[z] = min(cov.get(z, 99), gh(x, z) - top(z))
    rep(min(cov.values()) >= 4, "rock over the vault: least %d at z %s (>= 4; the last 6 cells at each portal do not count)" % (min(cov.values()), [z for z in cov if cov[z] == min(cov.values())][:4]))
    out("       at the southern portal, z 138..132: %s; at the northern, z 25..30: %s" % ([min(gh(x, z) for x in range(ax(z) - 2, ax(z) + 3)) - top(z) for z in range(138, 131, -1)], [min(gh(x, z) for x in (range(*(ax(z) - 2, ax(z) + 3)) if z >= ZN else EXIT)) - (top(z) if z >= ZN else 87) for z in range(25, 31)]))
    s = [feet2(z) for z in range(ZS, 24, -1)]; rep(all(0 <= b - a <= 1 for a, b in zip(s, s[1:])), "the way rises %s -> %s by half blocks only, never two in a row: %s" % (s[0] / 2, s[-1] / 2, all(b - a + d - c <= 1 for a, b, c, d in zip(s, s[1:], s[1:], s[2:]))))
    rep(all(feet(z) == F79 for z in range(76, 93)), "the way is level (feet %d) from z 92 to z 76, round the collapse" % F79)
    side = min(gh(x, z) - (WAT + 4) for x, y, z in G); rep(side >= 20, "rock over the river and the niche: %d" % side)
    b = {(x, z) for x, y, z in G}; w = min(min(abs(x - bx) + abs(z - bz) for bx, bz in b) for x in (BOXES["tunnel"][0],) for z in range(70, 100)); rep(w >= 2, "the niche to the edge of the box: %d" % w)
    d = math.hypot(EXIT[0] + 0.5 - DOOR[0], 25 - DOOR[2]); rep(10 <= d <= 13, "the northern exit to the shortcut door: %.1f (10..12)" % d)
    q = bed(); n = len({round(math.hypot(x + 905, z - 141)) for x, z in q}); out("       the dry bed: %d cells, %d..%d deep, from the portal %d blocks to the south-west" % (len(q), min(q.values()), max(q.values()), max(math.hypot(x + 905, z - 141) for x, z in q)))
    if bad: raise SystemExit("STOP (HQ): " + "; ".join(bad))


COLOR = [("water", (62, 110, 190)), ("smooth_stone", (200, 200, 200)), ("chiseled", (90, 90, 95)), ("calcite", (225, 226, 222)), ("mossy", (105, 125, 85)), ("moss", (90, 112, 45)), ("stone_brick", (118, 118, 118)), ("gravel", (131, 127, 126)), ("clay", (160, 166, 178)), ("cobble", (110, 110, 108)), ("barrel", (150, 105, 50)), ("grass", (110, 140, 80)), ("dirt", (134, 96, 67)), ("vine", (60, 100, 40)), ("roots", (150, 90, 70)), ("andesite", (136, 136, 137)), ("tuff", (108, 109, 102)), ("stone", (150, 150, 150)),
         ("spruce", (114, 84, 48)), ("ladder", (190, 150, 90)), ("chain", (60, 65, 80)), ("campfire", (240, 150, 40)), ("snow", (245, 250, 255)), ("ice", (150, 190, 240)), ("froglight", (120, 240, 150)), ("cauldron", (50, 50, 55)), ("leaves", (60, 90, 50)), ("log", (90, 65, 35))]
def colour(s): n = s.split("[")[0]; return next((c for k, c in COLOR if k in n), (180, 180, 180))
def view(w, h, k, f):
    from PIL import Image
    I = np.zeros((h, w, 3), np.uint8)
    for j in range(h):
        for i in range(w): I[j, i] = f(i, j)
    return Image.fromarray(I).resize((w * k, h * k), 0)
def sheet(path, parts):
    """[(title, image)] one under the other"""
    from PIL import Image, ImageDraw
    W = Image.new("RGB", (max(i.width for _, i in parts) + 8, sum(i.height + 20 for _, i in parts)), "white"); d = ImageDraw.Draw(W); y = 0
    for t, i in parts: d.text((4, y + 4), t, fill="black"); W.paste(i, (4, y + 18)); y += i.height + 20
    p = os.path.join(ROOT, "docs/reports/T-048", path); os.makedirs(os.path.dirname(p), exist_ok=True); W.quantize(96).save(p, optimize=True)


def picture(b):
    sky = (225, 235, 245); now = b.now; c = lambda s: sky if s == AIR or "air" in s.split("[")[0][-8:] else colour(s)
    sec = lambda off: view(129, 50, 6, lambda i, j: c(now(ax(142 - i if 142 - i <= ZS else ZS) + off, 112 - j, 142 - i)))
    def plan(y): return view(33, 129, 5, lambda i, j: c(now(-926 + i, y, 14 + j)))
    def topv(i, j):
        x, z = -952 + i, 134 + j
        for y in range(90, 62, -1):
            s = now(x, y, z)
            if s != AIR: v = np.array(c(s), float) * (0.55 + 0.45 * min(1, (y - 66) / 16)); return v.astype(int)
        return sky
    from PIL import Image
    rows = [plan(79), plan(75), plan(73)]; P3 = Image.new("RGB", (sum(r.width + 10 for r in rows), rows[0].height), "white"); x = 0
    for r in rows: P3.paste(r, (x, 0)); x += r.width + 10
    sheet("tunnel_plan.png", [("section along the middle of the way, z 142 (left) .. 14, y 112..63", sec(0)), ("the same along the channel", sec(2)), ("levels y 79 | 75 | 73, x -926..-894 z 14..142 (north up)", P3), ("top view of the portal and the dry bed, x -952..-902, z 134..190", view(51, 57, 7, topv))])


if __name__ == "__main__":
    checks()
    if "--check" not in sys.argv:
        import tunnel_build; b, m = tunnel_build.build(); picture(b)
