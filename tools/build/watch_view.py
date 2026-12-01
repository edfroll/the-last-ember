#!/usr/bin/env python3
"""T-035: is the Wall seen from the view point of the Burnt Watchtower? Blocks of the saved world (the reader of cemetery_view.py: full
blocks and leaves block a ray; air, glass, plants, fences, walls, slabs, stairs... do not). Rays from the eye (landmarks.json tower.eye:
the step by the middle of the north parapet, feet + 1.62) to a grid on the south face of the Wall: x -60..140 every 10, y 80..215 every
15, z -850 (HQ T-035, 2). A ray is clear when the first block it hits is the Wall's: its body (the_wall_material.png = 100), the ice scree
strip in front of it (z <= -840) or, east of the Wall's end (x > 100), the ridge it is joined to (z <= -790); anything before that
(the Dol, trees, the tower's own parapet) is an obstruction. Needs >= 95 % clear and every ray to the crest (y 215).
Also: the chunk distance from the platform's chunk to the nearest chunk of the Wall.
  python3 tools/build/watch_view.py [eye_x eye_y eye_z]     (server stopped or after save-all)"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cemetery_view as CV
ROOT = CV.ROOT
FACE_Z = -850
XS = list(range(-60, 141, 10)); YS = list(range(80, 216, 15))


def main():
    meta = json.load(open(os.path.join(ROOT, "server/build/r1/landmarks.json")))
    a = [float(v) for v in sys.argv[1:]]
    eye = tuple(a[:3]) if a else tuple(meta["tower"]["eye"])
    from PIL import Image
    mk = np.array(Image.open(os.path.join(ROOT, "docs/design/heightmaps/the_wall_material.png")))
    box = (min(XS) - 12, FACE_Z - 12, max(XS) + 12, int(eye[2]) + 2)
    G = CV.grid(os.path.join(ROOT, "server/world"), box, 60, 230)
    A, x1, z1, y1 = G
    def first_hit(p):
        e = np.array(eye, float); q = np.array(p, float); d = q - e; n = int(np.linalg.norm(d) / 0.1)
        for k in range(3, n + 6):                  # a little past the face: the face block itself
            r = e + d * k / n; x, y, z = int(np.floor(r[0])), int(np.floor(r[1])), int(np.floor(r[2]))
            i, j, l = y - y1, z - z1, x - x1
            if 0 <= i < A.shape[0] and 0 <= j < A.shape[1] and 0 <= l < A.shape[2] and A[i, j, l]: return (x, y, z)
        return None
    def kind(h):
        if h is None: return "none"
        x, y, z = h
        if 0 <= z + 1000 < mk.shape[0] and 0 <= x + 1000 < mk.shape[1] and mk[z + 1000, x + 1000] == 100: return "wall"
        if z <= -840: return "scree"
        if x > 100 and z <= -790: return "ridge"
        return "obstruction"
    res = {}; bad = []
    for x in XS:
        for y in YS:
            h = first_hit((x + 0.5, y + 0.5, FACE_Z + 0.5)); k = kind(h); res[(x, y)] = k
            if k in ("obstruction",): bad.append((x, y, h))
    n = len(res); clear = sum(1 for k in res.values() if k != "obstruction")
    crest = [res[(x, 215)] != "obstruction" for x in XS]
    by = {k: sum(1 for v in res.values() if v == k) for k in ("wall", "scree", "ridge", "none", "obstruction")}
    pc = (int(math.floor(eye[0])) >> 4, int(math.floor(eye[2])) >> 4)
    wall_chunks = [((x >> 4), (FACE_Z >> 4)) for x in range(-650, 101)]
    cd = min(max(abs(pc[0] - c[0]), abs(pc[1] - c[1])) for c in wall_chunks)
    print("watch_view: eye %.2f %.2f %.2f; %d rays, %d clear (%.1f %%: wall %d, scree %d, ridge %d, nothing %d), obstructed %d; crest y 215 clear %d/%d"
          % (eye + (n, clear, 100.0 * clear / n, by["wall"], by["scree"], by["ridge"], by["none"], by["obstruction"], sum(crest), len(XS))))
    if bad: print("   obstructed e.g.", bad[:8])
    print("watch_view: chunk distance platform -> Wall %d (platform chunk %s, Wall face chunk row %d)" % (cd, pc, FACE_Z >> 4))
    ok = clear >= 0.95 * n and all(crest) and cd <= 12
    print("OK" if ok else "CHECK"); sys.exit(0 if ok else 1)


if __name__ == "__main__": main()
