#!/usr/bin/env python3
"""T-056: placeholder textures of the Black Post (resource pack): the map of the land beyond the Wall on the table of the council (item model
last_ember:post/map, a flat sheet 3 x 2 blocks: the Wall in the south, the river, the hill with its turret, the field of strokes, the mountains, red marks from camp to
camp; no words) and the halberd of the gate (last_ember:post/halberd, a 32 x 32 sprite). Deterministic: tools/check_gen.sh runs it.
  python3 tools/make_post_textures.py"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png
from make_falconer_skin import h, RP
W, H = 96, 64


def sheet():
    I = [[None] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            e = min(x, y, W - 1 - x, H - 1 - y); g = 0.93 + 0.1 * h(x, y, 1) - 0.12 * h(x // 7, y // 6, 2) - (0.22 if e < 1 else 0.1 if e < 3 else 0) - (0.06 if x in (32, 64) or y == 32 else 0)
            I[y][x] = (int(214 * g), int(196 * g), int(158 * g), 255) if not (e == 0 and h(x, y, 3) < 0.35) else (0, 0, 0, 0)
    ink, blue, red, dk = (66, 50, 38, 255), (92, 118, 140, 255), (168, 40, 34, 255), (104, 84, 62, 255)
    def p(x, y, c):
        x, y = int(round(x)), int(round(y))
        if 1 <= x < W - 1 and 1 <= y < H - 1: I[y][x] = c
    def line(a, b, c):
        n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1]), 1))
        for i in range(n + 1): p(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, c)
    for x in range(3, W - 3):                                                  # the Wall: two lines along the south, teeth between
        p(x, 57, ink); p(x, 60, ink)
        if x % 4 == 0: p(x, 58, ink); p(x, 59, ink)
    for x in range(44, 50): p(x, 57, dk); p(x, 56, ink if x in (44, 49) else dk)      # its gate
    for x in range(3, W - 3):                                                  # the river from the west to the east
        y = 42 + 4 * math.sin(x / 11) + 2 * math.sin(x / 4.3); p(x, y, blue); p(x, y + 1, blue)
        if x % 9 == 4: p(x + 1, y + 2, blue)
    for a in range(180, 361, 6): p(24 + 11 * math.cos(math.radians(a)), 30 + 7 * math.sin(math.radians(a)), ink)                        # the hill, its turret
    for x in range(22, 27):
        for y in range(15, 24): p(x, y, ink if x in (22, 26) or y in (15, 23) else dk)
    p(22, 14, ink); p(24, 14, ink); p(26, 14, ink); p(24, 18, (226, 184, 84, 255)); p(24, 19, (226, 184, 84, 255))
    for i in range(34):                                                        # the field: strokes
        x, y = 50 + (i % 9) * 3.6 + 2 * h(i, 0, 5), 24 + (i // 9) * 3.8 + 2 * h(i, 1, 5); p(x, y, ink); p(x, y + 1, ink)
    for k, (x, hh) in enumerate(((8, 6), (17, 9), (28, 7), (40, 10), (52, 8), (63, 11), (76, 9), (87, 7))):                               # the mountains in the north
        line((x - 6, 12), (x, 12 - hh), ink); line((x, 12 - hh), (x + 6, 12), ink); line((x, 12 - hh), (x + 2, 9), dk)
    T = [(47, 54), (54, 50), (60, 46), (66, 39), (74, 33), (70, 21), (56, 18), (42, 21)]                                                # the red marks from camp to camp
    for a, b in zip(T, T[1:]):
        n = int(math.dist(a, b) / 2.4)
        for i in range(n): p(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, red)
    for x, y in T[1::2]: p(x, y - 1, red); p(x - 1, y, ink); p(x + 1, y, ink); p(x, y, red)
    return I


def halberd():
    I = [[(0, 0, 0, 0)] * 32 for _ in range(32)]; wood = [(94, 70, 46, 255), (80, 58, 38, 255)]; st = [(176, 180, 186, 255), (146, 150, 157, 255), (110, 114, 121, 255)]
    for i in range(27):
        x, y = 2 + i, 29 - i; I[y][x] = wood[i % 5 == 0]; I[y][x + 1] = wood[1]
    for x, y, c in ((29, 1, 0), (28, 2, 0), (29, 2, 1), (28, 3, 1), (27, 3, 1), (30, 1, 0)): I[y][x] = st[c]
    for k, (a, b) in enumerate(((17, 22), (16, 22), (16, 22), (17, 23), (18, 24))):                                                      # the axe on the upper left
        for x in range(a, b): I[4 + k][x] = st[0 if x == a else 1 if x < b - 1 else 2]
    for x, y, c in ((27, 9, 1), (28, 10, 0), (28, 11, 1), (26, 8, 2), (27, 8, 2)): I[y][x] = st[c]                                      # the hook on the other side
    return I


def main():
    def dump(p, o):
        p = os.path.join(RP, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(json.dumps(o, separators=(",", ":")))
    os.makedirs(os.path.join(RP, "textures/item/post"), exist_ok=True)
    png.write(os.path.join(RP, "textures/item/post/map.png"), sheet()); png.write(os.path.join(RP, "textures/item/post/halberd.png"), halberd())
    dump("models/item/post/map.json", {"textures": {"m": "last_ember:item/post/map", "particle": "last_ember:item/post/map"}, "elements": [{"from": [-15, 8, -7], "to": [31, 8.3, 23], "faces": {"up": {"uv": [0, 0, 16, 16], "texture": "#m"}, "down": {"uv": [0, 0, 16, 16], "texture": "#m"}}}]})
    dump("models/item/post/halberd.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": "last_ember:item/post/halberd"}, "display": {"thirdperson_righthand": {"rotation": [0, -90, -35], "translation": [0, 6, 1], "scale": [1.7, 1.7, 1.0]}, "thirdperson_lefthand": {"rotation": [0, 90, 35], "translation": [0, 6, 1], "scale": [1.7, 1.7, 1.0]}}})
    for k in ("map", "halberd"): dump("items/post/%s.json" % k, {"model": {"type": "minecraft:model", "model": "last_ember:item/post/" + k}})
    print("post textures written")


if __name__ == "__main__": main()
