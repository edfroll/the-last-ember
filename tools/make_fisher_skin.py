#!/usr/bin/env python3
"""T-045: the skin of the Fisher of the Harbor (resource pack, the profile texture last_ember:entity/fisher of his mannequin): an old man
in a tarred jacket, a scarf up to his nose, a knitted cap, high boots; and the drawing on sailcloth (item model last_ember:harbor/drawing).
Classic 64 x 64 layout, made like tools/make_falconer_skin.py. Deterministic: tools/check_gen.sh runs it.
  python3 tools/make_fisher_skin.py"""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png
from make_falconer_skin import h
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RP = os.path.join(ROOT, "resourcepack/assets/last_ember")
TAR = [(38, 40, 42), (33, 35, 37), (44, 46, 48), (30, 31, 34)]
SEAM = (66, 60, 48)
SCARF = [(104, 58, 46), (94, 51, 41), (114, 66, 52)]
CAP = [(62, 76, 80), (55, 69, 73), (69, 84, 88)]
HAIR = [(182, 182, 176), (166, 166, 161), (196, 196, 190)]
SKIN = [(176, 134, 108), (166, 125, 100), (184, 142, 116)]
SKIN_D = (130, 94, 76)
WOOL = [(120, 114, 98), (110, 104, 89), (130, 124, 107)]
TROUSER = [(58, 54, 46), (52, 48, 41), (64, 60, 51)]
BOOT = [(48, 40, 30), (42, 35, 27), (54, 45, 34)]
ROPE = (150, 128, 88)
EYE = (92, 122, 128)


def pick(pal, x, y, s): return pal[int(h(x, y, s) * len(pal)) % len(pal)] + (255,)
def skin():
    img = [[(0, 0, 0, 0)] * 64 for _ in range(64)]; clear = (0, 0, 0, 0)
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2): img[y][x] = f(x - x1, y - y1, x, y)
    pal = lambda q, s: (lambda u, v, x, y: pick(q, x, y, s))
    tar, scarf, cap, hair, bare, wool, trouser, boot = (pal(q, i) for i, q in enumerate((TAR, SCARF, CAP, HAIR, SKIN, WOOL, TROUSER, BOOT), 21))
    # ---- the head: white hair, wrinkles round pale eyes; the scarf covers him from the nose down
    for q in ((8, 0, 16, 8), (0, 8, 8, 16), (16, 8, 24, 16), (24, 8, 32, 16)): box(*q, lambda u, v, x, y: scarf(u, v, x, y) if v >= 5 and y >= 8 else hair(u, v, x, y))
    box(16, 0, 24, 8, scarf)
    def face(u, v, x, y):
        if v < 2: return hair(u, v, x, y) if v == 0 else SKIN_D + (255,)
        if v == 3 and u in (1, 2, 5, 6): return hair(u, v, x, y)
        if v == 4 and u in (1, 6): return (206, 202, 194, 255)
        if v == 4 and u in (2, 5): return EYE + (255,)
        if v == 4 and u in (0, 7): return SKIN_D + (255,)
        if v == 5 and u not in (3, 4): return SKIN_D + (255,) if u in (1, 6) else bare(u, v, x, y)
        if v >= 6: return (78, 42, 34, 255) if v == 6 and u % 3 == 0 else scarf(u, v, x, y)
        return bare(u, v, x, y)
    box(8, 8, 16, 16, face)
    # ---- the knitted cap and the thickness of the scarf (hat layer)
    box(40, 0, 48, 8, cap); box(48, 0, 56, 8, lambda u, v, x, y: clear)
    knit = lambda u, v, x, y: cap(u, v, x, y) if v < 2 else (46, 58, 62, 255) if v == 2 and x % 2 else cap(u, v, x, y) if v == 2 else scarf(u, v, x, y) if v >= 6 else clear
    for q in ((32, 8, 40, 16), (40, 8, 48, 16), (48, 8, 56, 16), (56, 8, 64, 16)): box(*q, knit)
    # ---- the jacket: seams, a rope for a belt, a wool jersey at the throat
    def body(u, v, x, y):
        if v < 2: return scarf(u, v, x, y) if u in (2, 3, 4, 5) else tar(u, v, x, y)
        if v < 4 and u in (3, 4): return wool(u, v, x, y)
        if v == 9: return ROPE + (255,)
        if v in (10, 11) and u == 5: return ROPE + (255,)
        if u in (3, 4) and v in (5, 7): return (120, 116, 104, 255)
        return SEAM + (255,) if u == 2 and v > 3 else tar(u, v, x, y)
    side = lambda u, v, x, y: ROPE + (255,) if v == 9 else tar(u, v, x, y)
    box(20, 16, 28, 20, scarf); box(28, 16, 36, 20, tar); box(16, 20, 20, 32, side); box(20, 20, 28, 32, body); box(28, 20, 32, 32, side); box(32, 20, 40, 32, side)
    def arm(u, v, x, y): return bare(u, v, x, y) if v >= 10 else SEAM + (255,) if v == 9 else tar(u, v, x, y)
    for ax, ay in ((40, 16), (32, 48)): box(ax + 4, ay, ax + 8, ay + 4, tar); box(ax + 8, ay, ax + 12, ay + 4, bare); box(ax, ay + 4, ax + 16, ay + 16, arm)
    for lx, ly in ((0, 16), (16, 48)):
        box(lx + 4, ly, lx + 8, ly + 4, trouser); box(lx + 8, ly, lx + 12, ly + 4, boot)
        box(lx, ly + 4, lx + 16, ly + 16, lambda u, v, x, y: (70, 60, 46, 255) if v == 5 else boot(u, v, x, y) if v > 5 else tar(u, v, x, y) if v < 2 else trouser(u, v, x, y))
    # ---- the skirts of the jacket over the thighs (the second layer of the body)
    box(20, 36, 28, 48, lambda u, v, x, y: tar(u, v, x, y) if v == 11 else clear)
    return img


DRAW = ["................", "..aaaaaaaaaaaa..", ".abbbbbbbbbbbba.", ".abbbbbcbbbbbba.", ".abbbbbccbbbbba.", ".abbbbbcbbbbbba.", ".abddbbcbbddbba.", ".aeeeeeeeeeeeea.", ".abbbbbcbbbbbba.", ".abbbffcfffbbba.", ".abbffffffffbba.", ".abbbffffffbbba.", ".abggbbbbbbggba.", ".aabbbbbbbbbbaa.", "...aaaaaaaaaa...", "................"]
DPAL = {"a": (142, 128, 100, 255), "b": (204, 192, 160, 255), "c": (62, 52, 42, 255), "d": (176, 164, 134, 255), "e": (74, 98, 106, 255), "f": (86, 70, 54, 255), "g": (160, 146, 114, 255)}


if __name__ == "__main__":
    for d in ("textures/entity", "textures/item/harbor", "models/item/harbor", "items/harbor"): os.makedirs(os.path.join(RP, d), exist_ok=True)
    png.write(os.path.join(RP, "textures/entity/fisher.png"), skin()); png.write(os.path.join(RP, "textures/item/harbor/drawing.png"), [[DPAL.get(c, (0, 0, 0, 0)) for c in r] for r in DRAW])
    json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "last_ember:item/harbor/drawing"}}, open(os.path.join(RP, "models/item/harbor/drawing.json"), "w"))
    json.dump({"model": {"type": "minecraft:model", "model": "last_ember:item/harbor/drawing"}}, open(os.path.join(RP, "items/harbor/drawing.json"), "w"))
    print("fisher skin and the drawing on sailcloth written")
