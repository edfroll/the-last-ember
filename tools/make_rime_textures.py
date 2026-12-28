#!/usr/bin/env python3
"""T-057: the armour of rime of the dead of the White Silence (equipment asset last_ember:rime, worn by mobs only: no icon) and the lantern of the dead
(item model last_ember:silence/dead_light: the vanilla lantern with the texture of the soul lantern, every face shining by itself). Generated, no PIL; no vanilla
texture is touched or copied. Usage: python3 tools/make_rime_textures.py"""
import json, os, struct, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "resourcepack/assets/last_ember")
ICE = [(176, 203, 226), (193, 215, 233), (160, 189, 217)]; FROST = [(232, 241, 247), (246, 250, 252)]; DEEP = [(112, 147, 189), (128, 163, 201)]


def png(path, px):
    h, w = len(px), len(px[0]); os.makedirs(os.path.dirname(path), exist_ok=True); raw = b"".join(b"\x00" + b"".join(bytes(p) for p in row) for row in px)
    def chunk(t, d): c = struct.pack(">I", len(d)) + t + d; return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def hsh(x, y, s=0):
    n = (x * 73856093) ^ (y * 19349663) ^ (s * 83492791); n &= 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n ^= n >> 16
    return (n & 0xffff) / 0x10000


def tone(x, y, s):
    """patches of ice 3x3, thin dark cracks along them, frost on the upper edges"""
    a, b = hsh(x // 3, (y + x // 5) // 3, s), hsh(x, y, s + 1)
    if hsh((x + y) // 2, x // 6, s + 2) < 0.10: return DEEP[int(b * 2)]
    if a > 0.72 or b > 0.93: return FROST[int(b * 2)]
    return ICE[int(a / 0.72 * 2.99)]


def layer(w, h, regions, clear=(), fringe=()):
    """regions: rectangles of the net; clear: left open (the eyes); fringe: the lowest rows end in icicles (x1, y1, x2, y2): the lower, the more is open"""
    px = [[(0, 0, 0, 0)] * w for _ in range(h)]
    for r, (x1, y1, x2, y2) in enumerate(regions):
        for y in range(y1, y2):
            for x in range(x1, x2): px[y][x] = (*(FROST[1] if y == y1 and hsh(x, 0, r) < 0.7 else tone(x, y, 7 * r + 3)), 255)
    for x1, y1, x2, y2 in fringe:
        for x in range(x1, x2):
            k = y1 + int(hsh(x, 3, 91) ** 1.3 * (y2 - y1 + .99))
            for y in range(k, y2): px[y][x] = (0, 0, 0, 0)
    for x1, y1, x2, y2 in clear:
        for y in range(y1, y2):
            for x in range(x1, x2): px[y][x] = (0, 0, 0, 0)
    return px


def js(p, o): p = os.path.join(OUT, p); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w"), indent=1)


HEAD, BODY, ARM, LEG = (0, 0, 32, 16), (16, 16, 40, 32), (40, 16, 56, 32), (0, 16, 16, 32); E = os.path.join(OUT, "textures/entity/equipment")
png(os.path.join(E, "humanoid/rime.png"), layer(64, 32, [HEAD, BODY, ARM, LEG], clear=[(9, 11, 15, 14), (8, 12, 16, 13)], fringe=[(0, 13, 8, 16), (8, 14, 16, 16), (16, 13, 32, 16), (16, 28, 40, 32), (40, 26, 56, 32), (0, 20, 16, 23)]))
png(os.path.join(E, "humanoid_leggings/rime.png"), layer(64, 32, [LEG, BODY], fringe=[(0, 27, 16, 32)]))
png(os.path.join(E, "humanoid_baby/rime.png"), layer(64, 64, [(0, 0, 36, 16), (0, 16, 64, 42)], clear=[(9, 11, 16, 14)], fringe=[(0, 13, 9, 16), (16, 13, 27, 16)]))
js("equipment/rime.json", {"layers": {k: [{"texture": "last_ember:rime"}] for k in ("humanoid", "humanoid_baby", "humanoid_leggings")}})
F = lambda **k: {a: {"uv": uv, "texture": "#lantern"} for a, uv in k.items()}
side = lambda uv: dict(north=uv, south=uv, west=uv, east=uv)
js("models/item/silence/dead_light.json", {"ambientocclusion": False, "textures": {"lantern": "minecraft:block/soul_lantern", "particle": "minecraft:block/soul_lantern"}, "elements": [
    {"from": [5, 2, 5], "to": [11, 9, 11], "light_emission": 15, "faces": F(down=[0, 9, 6, 15], up=[0, 9, 6, 15], **side([0, 2, 6, 9]))},
    {"from": [6, 9, 6], "to": [10, 11, 10], "light_emission": 15, "faces": F(up=[1, 10, 5, 14], **side([1, 0, 5, 2]))}]})
js("items/silence/dead_light.json", {"model": {"type": "minecraft:model", "model": "last_ember:item/silence/dead_light"}})
print("rime armour, lantern of the dead: done")
