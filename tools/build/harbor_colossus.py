#!/usr/bin/env python3
"""T-045: the colossus over the entrance of the Rotting Harbor: a body of simple solids sampled block by block, so that the same torso and
head can lie in the sea after the fall. Local frame: f = out of the chest (west while it stands), u = up from the soles, s = to its LEFT
(south while it stands). The right arm is gone (it lies between the feet), the head is bowed.

  stand() -> {(x, y, z): state}  the whole statue on its two isles, the lost arm on the sea floor
  fallen() -> the legs up to the knees, the thighs on the floor, the torso face down in the sea to the west, the head on a heap, face to the town"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from castle_build import PatchMix, vnoise3
import harbor_plan as P
# oxidized copper stays as it is, the younger copper only waxed (it would darken in a few days of play)
SKIN = PatchMix({"oxidized_copper": 52, "waxed_weathered_copper": 30, "waxed_exposed_copper": 13, "oxidized_cut_copper": 5}, 4510)
CLOTH = PatchMix({"oxidized_copper": 48, "waxed_weathered_copper": 26, "oxidized_cut_copper": 20, "waxed_exposed_copper": 6}, 4511)
PLATE = PatchMix({"oxidized_cut_copper": 70, "oxidized_copper": 22, "waxed_weathered_copper": 8}, 4512)
DARK = "minecraft:polished_blackstone"
SOLE = 68                                     # the first level of the feet (the isles end at 67)
KNEE = 16; H = 60
V = lambda *a: np.array(a, float)


def cap(p, a, b, ra, rb):
    """signed distance to a tapered capsule"""
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[..., None] * ab), axis=-1) - (ra + (rb - ra) * t)
def ell(p, c, r): q = (p - c) / r; return (np.linalg.norm(q, axis=-1) - 1) * min(r)
def box(p, c, h, r=0.0): q = np.abs(p - c) - (h - r); return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def legs(p):
    d = np.full(p.shape[:-1], 99.0); m = np.zeros(p.shape[:-1], int)
    def add(q, k): nonlocal d, m; m = np.where(q < d, k, m); d = np.minimum(d, q)
    for s in (-1, 1):
        ank, kne, hip = V(-0.6, 3, 11 * s), V(0.6, KNEE + 0.5, 9.2 * s), V(0, 31, 4.6 * s)
        add(box(p, V(0.9, 1.0, 11.2 * s), V(4.4, 1.6, 2.6), 1.0), 1)                         # the foot
        add(cap(p, ank, V(-0.5, 9, 10.4 * s), 2.3, 3.2), 1); add(cap(p, V(-0.5, 9, 10.4 * s), kne, 3.2, 2.7), 1)      # the shin
        for u in (5.0, 12.8): add(np.maximum(cap(p, V(-0.5, u, (10.9 - (u - 5) * 0.12) * s), V(-0.5, u + 1.2, (10.8 - (u - 5) * 0.12) * s), 3.6, 3.6), np.abs(p[..., 1] - u - 0.6) - 0.9), 3)      # bands of the greave
        add(ell(p, kne + V(1.4, 0, 0), V(2.4, 2.4, 2.6)), 3)                                   # the knee plate
        add(cap(p, kne, hip, 3.1, 4.4), 1)                                                      # the thigh
    return d, m


def torso(p):
    d = np.full(p.shape[:-1], 99.0); m = np.zeros(p.shape[:-1], int)
    def add(q, k): nonlocal d, m; m = np.where(q < d, k, m); d = np.minimum(d, q)
    f, u, s = p[..., 0], p[..., 1], p[..., 2]
    # the skirt: a cone with deep folds from the belt down over the thighs
    t = np.clip((36 - u) / 13, 0, 1); a = np.arctan2(s, f); R = np.hypot(f / (4.3 + 1.6 * t), s / (6.0 + 3.4 * t)); fold = 0.10 * np.sign(np.sin(a * 11)) * t
    hem = 23 + 1.2 * np.sin(a * 5 + 1); add(np.maximum((R - 1 - fold) * 4.5, np.maximum(hem - u, u - 36)), 2)
    add(np.maximum(np.maximum(np.hypot(f / 4.6, s / 6.4) - 1, 0) * 5 + np.where(np.hypot(f / 4.6, s / 6.4) < 1, -1, 0), np.abs(u - 36.2) - 1.1), 3)      # the belt
    add(cap(p, V(0, 36, -2.2), V(0, 45, -3.4), 4.0, 4.7), 1); add(cap(p, V(0, 36, 2.2), V(0, 45, 3.4), 4.0, 4.7), 1)      # the trunk
    add(ell(p, V(2.4, 44.2, -3.3), V(3.2, 3.4, 3.7)), 3); add(ell(p, V(2.4, 44.2, 3.3), V(3.2, 3.4, 3.7)), 3)             # the breastplate
    add(cap(p, V(-0.6, 48, -6.5), V(-0.6, 48, 6.5), 2.9, 2.9), 1)                              # the shoulders
    add(cap(p, V(0.2, 48, 0), V(1.8, 52.5, 0), 2.9, 2.5), 1)                                   # the neck
    # the cloak on the back, in folds, to the hem of the skirt
    w = 7.4 + (48 - u) * 0.10; add(np.maximum(np.abs(f + 4.7 + 0.05 * (48 - u) + 0.5 * np.sign(np.sin(s * 1.6))) - 0.9, np.maximum(np.abs(s) - w, np.maximum(24.5 + 1.0 * np.sin(s * 0.9) - u, u - 49.5))), 2)
    # the left arm hangs, the hand on the hilt of a sword sheathed at the hip
    add(ell(p, V(-0.4, 47.4, 8.6), V(3.5, 3.6, 3.2)), 3)
    add(cap(p, V(-0.4, 46, 9.2), V(-0.9, 38, 10.6), 2.4, 2.1), 1); add(cap(p, V(-0.9, 38, 10.6), V(3.4, 33.2, 9.0), 2.1, 1.7), 1); add(ell(p, V(4.4, 32.6, 8.6), V(1.9, 1.7, 1.8)), 1)
    add(cap(p, V(5.6, 33.4, 8.6), V(-5.2, 25.4, 10.0), 0.8, 0.8), 4)
    # the stump of the right arm, torn at an angle
    add(np.maximum(cap(p, V(-0.4, 47.2, -7.6), V(-0.8, 41, -9.6), 3.2, 2.5), 42.6 + 0.5 * (s + 9) + 0.35 * f - u), 1)
    return d, m


def head(p):
    """round its own middle (0, 0, 0): the face to +f; a helmet with a broken crest, a short beard"""
    d = np.full(p.shape[:-1], 99.0); m = np.zeros(p.shape[:-1], int)
    def add(q, k): nonlocal d, m; m = np.where(q < d, k, m); d = np.minimum(d, q)
    f, u, s = p[..., 0], p[..., 1], p[..., 2]
    add(ell(p, V(0, 0.4, 0), V(4.6, 5.3, 4.1)), 1); add(box(p, V(1.0, -3.0, 0), V(3.2, 2.2, 2.7), 1.0), 1)              # the skull, the jaw
    add(np.maximum(ell(p, V(-0.3, 0.9, 0), V(5.2, 5.8, 4.9)), np.minimum(1.6 - u, f + 0.4) * 1.0), 3)                    # the helmet: over the brow, down the nape and the cheeks
    add(np.maximum(np.abs(s) - 0.6, np.maximum(np.hypot(f + 0.6, u - 1.0) - 7.3, np.maximum(1.8 - u, np.where(f > 0.9, 2.2, -1)))), 2)      # the crest, its front broken off
    add(box(p, V(4.5, 1.6, 0), V(1.0, 0.7, 3.4)), 3)                                           # the brow
    add(box(p, V(4.9, -0.5, 0), V(1.0, 1.7, 0.6)), 1)                                          # the nose
    add(box(p, V(3.6, -4.6, 0), V(1.5, 2.1, 2.1), 0.6), 2)                                     # the beard
    eye = (np.abs(np.abs(s) - 1.9) < 1.05) & (np.abs(u - 0.1) < 1.05) & (f > 3.1); m = np.where(eye & (d <= 0), np.where(f > 4.0, 9, 5), m); d = np.where(eye & (f > 4.0), 9.0, d)
    mouth = (np.abs(s) < 1.6) & (np.abs(u + 2.6) < 0.55) & (f > 3.4); m = np.where(mouth, 5, m); d = np.where(mouth & (f > 4.4), 9.0, d)
    return d, m


def rot(axis, deg):
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return {"s": np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]), "u": np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]]), "f": np.array([[1, 0, 0], [0, c, -s_], [0, s_, c]])}[axis]


def sample(fn, box_, M, org, warp=0.0):
    """blocks of a solid: world point -> local = M (w - org); returns {(x, y, z): kind}"""
    x1, y1, z1, x2, y2, z2 = box_; X, Y, Z = np.meshgrid(np.arange(x1, x2 + 1), np.arange(y1, y2 + 1), np.arange(z1, z2 + 1), indexing="ij")
    W = np.stack([X + 0.5, Y + 0.5, Z + 0.5], -1) - np.array(org, float); d, m = fn(W @ M.T)
    return {(int(X[i]), int(Y[i]), int(Z[i])): int(m[i]) for i in zip(*np.nonzero(d <= warp))}


# world -> local while it stands: f = -(x - X), u = y - SOLE, s = z - Z
UP = np.array([[-1.0, 0, 0], [0, 1, 0], [0, 0, 1]]); ORG = (P.COL[0] + 0.5, SOLE, P.COL[1] + 0.5)
NECK = V(2.6, 55.0, 0); BOW = rot("s", -24)                # the middle of the head; bowed: the face goes down


def paint(c, moss=True):
    """kinds -> blocks: verdigris runs down in streaks (the noise is stretched along y), moss lies on what looks up"""
    out = {}
    for (x, y, z), k in c.items():
        pal = {1: SKIN, 2: CLOTH, 3: PLATE, 4: PLATE, 5: None}[k]; s = DARK if pal is None else pal.at(x, y // 3, z)
        if moss and k in (1, 2, 3) and (x, y + 1, z) not in c and vnoise3(x, y, z, 3.0, 4513) > (0.50 if y < 100 else 0.62): s = "minecraft:moss_block"
        out[(x, y, z)] = s
    return out


def hollow(c):
    """only a shell 2 thick stays (the blocks inside are never seen; a lighter template)"""
    D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)); sk = {q for q in c if any((q[0] + a, q[1] + b, q[2] + e) not in c for a, b, e in D6)}
    return c


def lost_arm():
    a = lambda p: (np.minimum(np.minimum(cap(p, V(-7.5, 0, 0), V(0.4, 0.3, 0.6), 2.4, 2.1), cap(p, V(0.4, 0.3, 0.6), V(7.2, -0.6, -1.4), 2.1, 1.6)), np.minimum(ell(p, V(8.6, -0.7, -1.7), V(2.0, 1.4, 1.9)), np.minimum(cap(p, V(9.4, -0.9, -2.8), V(11.2, -1.4, -3.6), 0.7, 0.6), cap(p, V(9.6, -0.8, -0.9), V(11.6, -1.4, -0.6), 0.7, 0.6)))), np.ones(p.shape[:-1], int))
    return sample(a, (-1318, 50, 157, -1292, 59, 169), rot("u", 12) @ np.eye(3), (-1304.5, 55.4, 163.2))


def stand():
    c = sample(legs, (-1314, SOLE, 146, -1292, SOLE + 36, 181), UP, ORG); c.update(sample(torso, (-1318, SOLE + 20, 146, -1290, SOLE + 56, 181), UP, ORG))
    c.update(sample(lambda q: head((q - NECK) @ BOW.T), (-1318, SOLE + 45, 152, -1292, SOLE + 63, 175), UP, ORG))
    c.update(lost_arm()); return paint({q: k for q, k in c.items() if k != 9})


def fallen():
    c = {}
    c.update({q: k for q, k in sample(legs, (-1314, SOLE, 146, -1292, SOLE + 20, 181), UP, ORG).items() if q[1] < SOLE + KNEE - 1 + int(3.4 * vnoise3(q[0], 7, q[2], 2.4, 4514))})
    c.update(lost_arm())
    # the thighs and what was round them: on the floor under the water
    for a, b, r1, r2 in ((V(-1312, 55, 151), V(-1321, 55.5, 148.6), 3.6, 3.0), (V(-1311, 55, 175), V(-1322, 55, 177.5), 3.6, 2.9), (V(-1309.5, 60.0, 158.0), V(-1309.5, 60.0, 169.0), 3.6, 3.6)):      # the last one: the hips, wedged between the isles up to the water line
        lo, hi = np.minimum(a, b) - 6, np.maximum(a, b) + 6
        for x in range(int(lo[0]), int(hi[0]) + 1):
            for y in range(50, P.SEA + 1):
                for z in range(int(lo[2]), int(hi[2]) + 1):
                    if cap(V(x + .5, y + .5, z + .5)[None], a, b, r1, r2)[0] + 1.6 * vnoise3(x, y, z, 2.2, 4515) < 0.8: c[(x, y, z)] = 1 if vnoise3(x, y, z, 3, 4516) < 0.6 else 2
    # the torso: face down, the neck to the west, a little on its left side. local f -> down, u -> west
    T = rot("u", 0) @ rot("s", 90); base = 25.0; org = (-1323.5, 59.6, 161.0)
    M = np.array([[0.0, -1, 0], [-1, 0, 0], [0, 0, -1]])                                        # x east, y up, z south -> f = -y, u = -x, s = -z (a turn, no mirror)
    roll = rot("u", 9); f2 = lambda p: torso((p @ roll.T) + V(-0.6, base, 0))
    q = sample(f2, (-1350, 50, 146, -1322, 70, 178), M, org); cut = lambda x, y, z: x > -1325 - 2.2 * vnoise3(x, y, z, 2.5, 4517)
    c.update({k: v for k, v in q.items() if not cut(*k) and k[0] >= -1348 and 150 <= k[2] <= 172})
    # the heap under the head, the head: upright, the face to the east (the town), tilted
    for x in range(-1324, -1311):
        for z in range(156, 170):
            top = 58.2 - 0.42 * math.hypot(x + 1317.5, (z - 162.5)) ** 1.35 + 2.2 * vnoise3(x, 3, z, 2.4, 4518)
            for y in range(50, 60):
                if y <= top: c.setdefault((x, y, z), 2 if vnoise3(x, y, z, 2.6, 4519) < 0.5 else 1)
    E = np.array([[1.0, 0, 0], [0, 1, 0], [0, 0, -1]]); tilt = rot("f", 13) @ rot("s", 8)
    c.update(sample(lambda p: head(p @ tilt.T), (-1325, 55, 153, -1310, 74, 173), E, (-1317.6, 63.4, 162.9)))
    c = {q: k for q, k in c.items() if k != 9}; lo = [min(q[i] for q in c) - 1 for i in range(3)]; hi = [max(q[i] for q in c) + 1 for i in range(3)]      # the folds that would hold a swimmer: filled
    seen = set(); st = [(x, y, z) for x in range(lo[0], hi[0] + 1) for y in range(lo[1], P.SEA + 1) for z in range(lo[2], hi[2] + 1) if (x in (lo[0], hi[0]) or z in (lo[2], hi[2])) and (x, y, z) not in c]
    while st:
        q = st.pop()
        if q in seen: continue
        seen.add(q); st += [n for n in ((q[0] + 1, q[1], q[2]), (q[0] - 1, q[1], q[2]), (q[0], q[1] + 1, q[2]), (q[0], q[1] - 1, q[2]), (q[0], q[1], q[2] + 1), (q[0], q[1], q[2] - 1)) if n not in seen and n not in c and all(lo[i] <= n[i] <= (hi[i] if i != 1 else P.SEA) for i in range(3))]
    for x in range(lo[0], -1311):
        for y in range(54, P.SEA + 1):
            for z in range(lo[2], hi[2] + 1):
                if (x, y, z) not in c and (x, y, z) not in seen: c[(x, y, z)] = 1
    return paint(c)


def views(c, path, k=6):
    """offline look at a model: from the west, the south, the east and from above, shaded by depth"""
    from PIL import Image
    A = np.array(list(c)); lo, hi = A.min(0), A.max(0); n = hi - lo + 1; G = np.zeros((*n, 3), np.uint8); M = np.zeros(n, bool)
    for q, s in c.items(): i = tuple(np.array(q) - lo); G[i] = P.colour(s); M[i] = True
    ims = []
    for ax, flip in ((0, False), (2, True), (0, True), (1, True)):
        m, g = (np.flip(M, ax), np.flip(G, ax)) if flip else (M, G); m = np.moveaxis(m, ax, 0); g = np.moveaxis(g, ax, 0); dep = m.argmax(0); hit = m.any(0); im = np.take_along_axis(g, dep[None, ..., None], 0)[0].astype(float)
        sh = 1.12 - 0.035 * dep; e = np.zeros_like(sh); e[1:] += (dep[1:] - dep[:-1]).clip(-3, 3) * 0.05; e[:, 1:] += (dep[:, 1:] - dep[:, :-1]).clip(-3, 3) * 0.05; im *= np.clip(sh - e, 0.35, 1.35)[..., None]; im[~hit] = (205, 215, 225)
        im = np.clip(im, 0, 255).astype(np.uint8)
        im = im if ax == 1 else (im[::-1] if ax == 0 else np.transpose(im, (1, 0, 2))[::-1])
        if ax == 1: im = np.transpose(im, (1, 0, 2))
        ims.append(Image.fromarray(im).resize((im.shape[1] * k, im.shape[0] * k), 0))
    W = Image.new("RGB", (sum(i.width for i in ims) + 30, max(i.height for i in ims)), "white"); x = 0
    for i in ims: W.paste(i, (x, 0)); x += i.width + 10
    W.save(path)


if __name__ == "__main__":
    from collections import Counter
    d = sys.argv[1] if len(sys.argv) > 1 else "/tmp"
    for n, f in (("stand", stand), ("fallen", fallen)):
        c = f(); A = np.array(list(c)); print(n, len(c), A.min(0), A.max(0), Counter(s[10:] for s in c.values()).most_common(8)); views(c, os.path.join(d, "col_%s.png" % n))
