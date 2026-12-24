"""T-049: a ship's hull computed straight in tilted axes (the wrecks of the band, the Carrack): `Tilt` turns a cell of the world into the
ship's own axes: s along the keel (0 at the stern), a across (0 in the middle), h up from the keel. The heel leans the masts towards -p."""
import math
D6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


class Tilt:
    """along: the world axis of the keel ("x" or "z"), dir: +1 / -1 the way from the stern to the bow, s0: the world coordinate of the stern,
    (p0, q0): the keel's middle across and in height, heel in degrees, side: +1 the masts lean towards -p, -1 towards +p"""
    def __init__(self, along, dir, s0, p0, q0, heel, side=1):
        self.al, self.dir, self.s0, self.p0, self.q0, self.side = along, dir, s0, p0, q0, side; t = math.radians(heel); self.c, self.sn = math.cos(t), math.sin(t)
    def local(self, x, y, z):
        u, p = (x, z) if self.al == "x" else (z, x); dp = (p - self.p0) * self.side; dq = y - self.q0
        return (u - self.s0) * self.dir, dp * self.c + dq * self.sn, -dp * self.sn + dq * self.c
    def world(self, s, a, h):
        """the middle of a local point, not rounded"""
        dp = a * self.c - h * self.sn; dq = a * self.sn + h * self.c; u = self.s0 + s * self.dir; p = self.p0 + dp * self.side
        return (u, self.q0 + dq, p) if self.al == "x" else (p, self.q0 + dq, u)
    def cell(self, s, a, h): return tuple(int(math.floor(v + 0.5)) for v in self.world(s, a, h))


def solid_of(T, inside, box):
    """{cell: (s, a, h)} of the full body; inside(s, a, h) in the ship's axes; box x1 y1 z1 x2 y2 z2"""
    out = {}
    for x in range(box[0], box[3] + 1):
        for y in range(box[1], box[4] + 1):
            for z in range(box[2], box[5] + 1):
                l = T.local(x, y, z)
                if inside(*l): out[(x, y, z)] = l
    return out


def shell_of(body, opened=lambda c, n: False):
    """the outer cells of the body (6 neighbours); opened(cell, neighbour) True: this side has no planks (an open deck, a broken end)"""
    return {c for c in body if any((n := (c[0] + d[0], c[1] + d[1], c[2] + d[2])) not in body and not opened(c, n) for d in D6)}
