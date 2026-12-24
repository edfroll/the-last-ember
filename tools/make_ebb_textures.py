#!/usr/bin/env python3
"""T-049: the models and textures of the band of the Ebb, the Tide Cave and the Black Carrack: the scrap of the sea chart (a sprite), the
boat hook and the oar (cuboids with vanilla textures). Deterministic: tools/check_gen.sh runs it.   python3 tools/make_ebb_textures.py"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png
from make_bands_textures import h, PAPER, EDGE, INK, INK_L, WATER, RED
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RP = os.path.join(ROOT, "resourcepack/assets/last_ember")


def chart():
    """the coast from the north to the south, the sea to the west of it, a hook on the edge, a cross under it in the water"""
    N = 32; img = [[(0, 0, 0, 0)] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            a = math.atan2(y - 15.5, x - 15.5); k = int((a + math.pi) / (2 * math.pi) * 20) % 20; r = 13.6 + 2.0 * h(k, 3, 21) - 0.8 * h(x, y, 22); d = max(abs(x - 15.5), abs(y - 15.5)) * 0.6 + math.hypot(x - 15.5, y - 15.5) * 0.4
            if d < r - 0.9: img[y][x] = PAPER[int(h(x, y, 23) * 4) % 4] + (255,)
            elif d < r: img[y][x] = EDGE + (255,)
    def ink(x, y, c=INK):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < N and 0 <= y < N and img[y][x][3]: img[y][x] = c + (255,)
    coast = lambda y: 17 + 2.2 * math.sin(y * 0.42) + 1.1 * math.sin(y * 1.1 + 1)
    for y in range(N):
        ink(coast(y), y)
        if y % 4 == 1: ink(coast(y) + 1, y, INK_L); ink(coast(y) + 2, y, INK_L)
    for y in range(4, 30, 5):                                                      # waves
        for x in range(4, 13): ink(x, y + (1 if (x + y) % 4 < 2 else 0), WATER)
    for x, y in ((21, 9), (21, 10), (21, 11), (21, 12), (20, 13), (19, 12), (19, 11)): ink(x, y)      # the hook, its point up
    for i in range(-2, 3): ink(13 + i, 17 + i, RED); ink(13 + i, 17 - i, RED)
    for y in range(20, 29): ink(22 + 0.8 * math.sin(y), y, INK_L) if y % 2 else None      # the old way up from the south
    return img


BLACK = [(24, 24, 29), (20, 20, 25), (29, 29, 35), (17, 17, 21)]; FOLD = (12, 12, 15); LACE = (58, 58, 66); PALE = [(196, 190, 186), (188, 181, 178), (203, 198, 194)]; SHADE = (150, 140, 142); GREY = [(74, 72, 76), (62, 60, 64), (88, 86, 90), (52, 50, 54)]
def widow():
    """the Widow of the Storm over the vanilla illusioner (the one monster of the game whose texture this map replaces: HQ T-049, 5; it is met
    nowhere else): a woman in black, grey hair under a mourning hood, a black dress to the ground. The layout of the illager's model 64 x 64"""
    img = [[(0, 0, 0, 0)] * 64 for _ in range(64)]; p = lambda q, x, y, s: q[int(h(x, y, s) * len(q)) % len(q)] + (255,)
    def box(x1, y1, x2, y2, f):
        for y in range(y1, y2):
            for x in range(x1, x2):
                c = f(x - x1, y - y1, x, y); img[y][x] = c if len(c) == 4 else c + (255,)
    cloth = lambda u, v, x, y: FOLD if (x * 7 + int(h(x, 0, 31) * 3)) % 5 == 0 and v > 2 else p(BLACK, x, y, 32); hair = lambda u, v, x, y: p(GREY, x, y // 2, 33); skin = lambda u, v, x, y: p(PALE, x, y, 34)
    # the head 8 x 10 x 8: hair at the sides and behind, a parting; the face
    box(8, 0, 16, 8, hair); box(16, 0, 24, 8, skin); [box(*q, hair) for q in ((0, 8, 8, 18), (16, 8, 24, 18), (24, 8, 32, 18))]
    FACE = ["hhhsshhh", "hhsssshh", "hssssssh", "hsddddsh", "hddssddh", "heEssEeh", "hsdssdsh", "ssssssss", "sssmmsss", "dssssssd"]
    C = {"s": None, "h": None, "d": SHADE, "e": (226, 226, 222), "E": (96, 132, 140), "m": (122, 72, 76)}
    box(8, 8, 16, 18, lambda u, v, x, y: C[FACE[v][u]] or (hair if FACE[v][u] == "h" else skin)(u, v, x, y))
    # the nose of the illagers (24, 0) is left clear: she has none of it; the hood (hat layer 8 x 12 x 8) opens round the face, lace at its edge
    box(40, 0, 48, 8, cloth); RIM = [0, 0, 1, 1, 2, 2, 2, 1, 1, 0]
    def hood(side):
        def f(u, v, x, y):
            if side == "front": return LACE if v == 1 and 0 < u < 7 or u in (0, 7) and 1 <= v < 9 else cloth(u, v, x, y) if v < 1 else (0, 0, 0, 0)
            return LACE if v == 11 and x % 2 else (0, 0, 0, 0) if v == 11 else cloth(u, v, x, y)
        return f
    box(32, 8, 40, 20, hood("side")); box(40, 8, 48, 20, hood("front")); box(48, 8, 56, 20, hood("side")); box(56, 8, 64, 20, hood("side"))
    # the body 8 x 12 x 6 and the dress over it (8 x 20 x 6): a high collar with a brooch, a cord, folds down to a frayed hem
    box(22, 20, 30, 26, cloth); box(30, 20, 38, 26, lambda *a: FOLD); [box(*q, cloth) for q in ((16, 26, 22, 38), (28, 26, 34, 38), (34, 26, 42, 38))]
    box(22, 26, 30, 38, lambda u, v, x, y: skin(u, v, x, y) if v == 0 and u in (3, 4) else (112, 128, 132) if (u, v) == (3, 2) or (u, v) == (4, 2) else LACE if v == 1 and 1 < u < 6 else cloth(u, v, x, y))
    box(6, 38, 14, 44, cloth); box(14, 38, 20, 44, lambda *a: FOLD)
    def dress(front):
        def f(u, v, x, y):
            if v == 19 and h(x, 7, 35) < 0.45: return (0, 0, 0, 0)
            if front and v < 2 and u in (3, 4): return (0, 0, 0, 0)
            if v == 7: return (66, 60, 52)
            if front and u in (3, 4) and v in (9, 10, 11) and (u == 4 or v < 10): return (66, 60, 52)
            if v == 18: return LACE if x % 3 else FOLD
            return cloth(u, v, x, y)
        return f
    box(0, 44, 6, 64, dress(False)); box(6, 44, 14, 64, dress(True)); box(14, 44, 20, 64, dress(False)); box(20, 44, 28, 64, dress(False))
    # the legs (0, 22), the crossed arms (44, 22) and (40, 38), the arms with the bow (40, 46): black sleeves, pale hands
    box(4, 22, 12, 26, cloth); box(0, 26, 16, 38, lambda u, v, x, y: p([(34, 30, 28), (28, 25, 24)], x, y, 36) if v > 9 else cloth(u, v, x, y))
    box(48, 22, 56, 26, cloth); box(44, 26, 60, 34, cloth); box(44, 38, 60, 42, cloth); box(40, 42, 64, 46, lambda u, v, x, y: skin(u, v, x, y) if 8 <= u < 12 else cloth(u, v, x, y))
    box(44, 46, 48, 50, cloth); box(48, 46, 52, 50, skin); box(40, 50, 56, 62, lambda u, v, x, y: skin(u, v, x, y) if v >= 10 else LACE if v == 9 else cloth(u, v, x, y)); return img


def portrait():
    """the captain, half turned, a tricorne, a grey beard; dark varnish, a gilded frame"""
    N = 32; img = [[None] * N for _ in range(N)]; j = lambda c, x, y, a=10: tuple(max(0, min(255, int(v + (h(x, y, 41) - 0.5) * a))) for v in c) + (255,)
    for y in range(N):
        for x in range(N):
            e = min(x, y, 31 - x, 31 - y); c = (38, 34, 28) if y < 20 else (32, 30, 27)
            if e < 3: c = ((150, 116, 48), (112, 82, 32), (186, 150, 70))[e]
            else:
                d = lambda cx, cy, rx, ry: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d(15.5, 30, 11, 9) < 1: c = (30, 38, 52)                                       # the coat, its collar and buttons
                if d(15.5, 30, 11, 9) < 1 and (abs(x - 12) < 1 or abs(x - 19) < 1) and y > 23: c = (138, 112, 56)
                if d(15.5, 24, 3, 3) < 1: c = (170, 164, 150)
                if d(15.5, 16.5, 5, 6.2) < 1: c = (158, 118, 92) if x < 17 else (128, 92, 72)       # the face, the light from the left
                if d(15.5, 20.5, 5, 4) < 1 and (y > 19 or abs(x - 15.5) > 3.5): c = (112, 106, 98) if x < 17 else (86, 82, 76)      # the beard
                if y == 15 and x in (13, 18): c = (24, 22, 22)
                if y == 14 and x in (12, 13, 18, 19): c = (84, 74, 66)
                if y in (17,) and x == 15: c = (178, 136, 108)
                w = 9.5 - abs(y - 11) * 1.4                                                         # the tricorne
                if 8 <= y <= 12 and abs(x - 15.5) < w + 1.2 or 5 <= y < 8 and abs(x - 15.5) < 5: c = (20, 19, 20)
                if y == 12 and abs(x - 15.5) < 8: c = (150, 122, 58)
            img[y][x] = j(c, x, y)
    return img


def write(path, o): path = os.path.join(RP, path); os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(o, open(path, "w"), indent=1)
def item(name): write("items/ebb/%s.json" % name, {"model": {"type": "minecraft:model", "model": "last_ember:item/ebb/" + name}})
def cube(a, b, t, rot=None):
    e = {"from": a, "to": b, "faces": {f: {"uv": [0, 0, min(16, max(1, abs(b[i] - a[i]))), min(16, max(1, abs(b[j] - a[j])))], "texture": "#" + t} for f, i, j in (("north", 0, 1), ("south", 0, 1), ("east", 2, 1), ("west", 2, 1), ("up", 0, 2), ("down", 0, 2))}}
    if rot: e["rotation"] = rot
    return e


def main():
    os.makedirs(os.path.join(RP, "textures/item/ebb"), exist_ok=True); png.write(os.path.join(RP, "textures/item/ebb/chart.png"), chart())
    write("models/item/ebb/chart.json", {"parent": "minecraft:item/generated", "textures": {"layer0": "last_ember:item/ebb/chart"}}); item("chart")
    wood, iron = "minecraft:block/stripped_spruce_log", "minecraft:block/iron_block"
    # the boat hook: a pole 40 long held near its lower third, a spike and a hook that bends back
    write("models/item/ebb/hook.json", {"textures": {"w": wood, "i": iron, "particle": wood}, "elements": [cube([7.25, -12, 7.25], [8.75, 26, 8.75], "w"), cube([7, 24, 7], [9, 27, 9], "i"), cube([7.5, 27, 7.5], [8.5, 32, 8.5], "i"),
        cube([7.5, 25, 9], [8.5, 26, 13], "i"), cube([7.5, 22, 12], [8.5, 26, 13], "i"), cube([7.5, 21.4, 11], [8.5, 22.4, 12.4], "i")],
        "display": {"thirdperson_righthand": {"rotation": [0, 0, 0], "translation": [0, 1, 0.5], "scale": [0.95, 0.95, 0.95]}, "thirdperson_lefthand": {"rotation": [0, 0, 0], "translation": [0, 1, 0.5], "scale": [0.95, 0.95, 0.95]},
                    "firstperson_righthand": {"rotation": [0, -90, 25], "translation": [1.1, 2, 1.1], "scale": [0.6, 0.6, 0.6]}, "gui": {"rotation": [0, 0, -45], "translation": [-2, -2, 0], "scale": [0.38, 0.38, 0.38]}, "ground": {"scale": [0.5, 0.5, 0.5]}, "fixed": {"scale": [1, 1, 1]}}}); item("hook")
    write("models/item/ebb/oar.json", {"textures": {"w": wood, "p": "minecraft:block/spruce_planks", "particle": wood}, "elements": [cube([7.2, -4, 7.2], [8.8, 32, 8.8], "w"), cube([5, -16, 7.5], [11, -3, 8.5], "p"), cube([6.6, 28, 6.6], [9.4, 29, 9.4], "w")], "display": {"fixed": {"rotation": [0, 0, 0], "scale": [1, 1, 1]}}}); item("oar")
    png.write(os.path.join(RP, "textures/item/ebb/portrait.png"), portrait()); write("models/item/ebb/portrait.json", {"textures": {"p": "last_ember:item/ebb/portrait", "particle": "last_ember:item/ebb/portrait"}, "elements": [{"from": [0, 0, 7.5], "to": [16, 16, 8.5], "faces": {f: {"uv": [0, 0, 16, 16] if f in ("north", "south") else [0, 0, 16, 1], "texture": "#p"} for f in ("north", "south", "up", "down", "east", "west")}}],
        "display": {"fixed": {"rotation": [0, 0, 0], "scale": [2, 2, 1]}}}); item("portrait")
    felt, gold = "minecraft:block/black_wool", "minecraft:block/gold_block"          # the tricorne: a crown, a brim folded up on three sides, a braid
    R = lambda a, o: {"origin": o, "axis": "y", "angle": a}
    write("models/item/ebb/tricorne.json", {"textures": {"f": felt, "g": gold, "particle": felt}, "elements": [cube([4, 0, 4], [12, 5, 12], "f"), cube([1, 0, 1], [15, 1, 15], "f"), cube([1, 1, 13.6], [15, 4.6, 14.6], "f"), cube([1, 4.6, 13.6], [15, 5.1, 14.6], "g"),
        cube([1.6, 1, 0.4], [2.6, 4.4, 14.4], "f", R(-22.5, [2, 1, 14])), cube([1.6, 4.4, 0.4], [2.6, 4.9, 14.4], "g", R(-22.5, [2, 1, 14])), cube([13.4, 1, 0.4], [14.4, 4.4, 14.4], "f", R(22.5, [14, 1, 14])), cube([13.4, 4.4, 0.4], [14.4, 4.9, 14.4], "g", R(22.5, [14, 1, 14]))],
        "display": {"head": {"translation": [0, 6.4, 0], "scale": [0.95, 0.95, 0.95]}, "fixed": {"scale": [1, 1, 1]}, "ground": {"scale": [0.5, 0.5, 0.5]}}}); item("tricorne")
    f = os.path.join(ROOT, "resourcepack/assets/minecraft/textures/entity/illager/illusioner.png"); os.makedirs(os.path.dirname(f), exist_ok=True); png.write(f, widow()); print("ebb textures")


if __name__ == "__main__": main()
