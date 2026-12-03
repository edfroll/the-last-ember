#!/usr/bin/env python3
"""T-036: the scrap of the map from the leader's table of the band (item model last_ember:bands/mill_map): a 32 x 32 sprite drawn as with a
rough pen on a torn bit of parchment: the ravine (two banks), the stream in it, the mill wheel on the bank, a cross under the wheel.
Deterministic (a hash, no randomness): tools/check_gen.sh runs it.
  python3 tools/make_bands_textures.py"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lab"))
import png

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RP = os.path.join(ROOT, "resourcepack/assets/last_ember")


def h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 2654435761) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


PAPER = [(214, 196, 158), (206, 188, 150), (220, 204, 168), (198, 180, 142)]
EDGE = (168, 146, 106)
INK = (52, 40, 30)
INK_L = (92, 74, 56)
WATER = (64, 84, 110)
RED = (128, 34, 26)


def mill_map():
    N = 32
    img = [[(0, 0, 0, 0)] * N for _ in range(N)]
    # the scrap: an irregular torn outline (radius wobbles by a hash per angle step)
    cx, cy = 15.5, 15.5
    for y in range(N):
        for x in range(N):
            a = math.atan2(y - cy, x - cx); k = int((a + math.pi) / (2 * math.pi) * 24) % 24
            r = 13.2 + 2.2 * h(k, 0, 11) - 0.8 * h(x, y, 12)
            d = max(abs(x - cx) / 1.0, abs(y - cy) / 0.92) * 0.6 + math.hypot(x - cx, y - cy) * 0.4
            if d < r - 0.9: img[y][x] = PAPER[int(h(x, y, 1) * 4) % 4] + (255,)
            elif d < r: img[y][x] = EDGE + (255,)
    def ink(x, y, c=INK):
        if 0 <= x < N and 0 <= y < N and img[y][x][3]: img[y][x] = c + (255,)
    # the ravine: two wavy banks from the upper right to the lower left
    for t in range(0, 300):
        s = t / 299.0
        x = 27 - 22 * s; y = 6 + 18 * s + 1.6 * math.sin(s * 7.0)
        ink(int(round(x)), int(round(y - 3)))
        ink(int(round(x)), int(round(y + 3)))
        # the hatching of the slopes (short ticks)
        if t % 22 == 0:
            ink(int(round(x)), int(round(y - 4)), INK_L); ink(int(round(x)), int(round(y + 4)), INK_L)
        # the stream in the middle
        if t % 3: ink(int(round(x)), int(round(y + 0.3 * math.sin(s * 19))), WATER)
    # the wheel on the upper bank in the middle: a ring with spokes
    wx, wy = 14, 9
    for k in range(32):
        a = k / 32 * 2 * math.pi; ink(int(round(wx + 3 * math.cos(a))), int(round(wy + 3 * math.sin(a))))
    for k in range(4):
        a = k / 4 * math.pi; ink(int(round(wx + 2 * math.cos(a))), int(round(wy + 2 * math.sin(a))), INK_L)
        ink(int(round(wx - 2 * math.cos(a))), int(round(wy - 2 * math.sin(a))), INK_L)
    ink(wx, wy)
    # the cross under the wheel (red)
    for d in range(-2, 3):
        ink(wx + 3 + d, 16 + d, RED); ink(wx + 3 + d, 16 - d, RED)
    return img


def main():
    os.makedirs(os.path.join(RP, "textures/item/bands"), exist_ok=True)
    png.write(os.path.join(RP, "textures/item/bands/mill_map.png"), mill_map())
    os.makedirs(os.path.join(RP, "models/item/bands"), exist_ok=True)
    os.makedirs(os.path.join(RP, "items/bands"), exist_ok=True)
    json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "last_ember:item/bands/mill_map"}},
              open(os.path.join(RP, "models/item/bands/mill_map.json"), "w"))
    json.dump({"model": {"type": "minecraft:model", "model": "last_ember:item/bands/mill_map"}},
              open(os.path.join(RP, "items/bands/mill_map.json"), "w"))


if __name__ == "__main__":
    main()
