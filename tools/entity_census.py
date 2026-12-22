#!/usr/bin/env python3
"""T-040: census of the entities of a saved world (reads <world>/dimensions/minecraft/overworld/entities/*.mca, or the old path).

  python3 tools/entity_census.py <world> [--top N] [--json out.json] [--region r1]

Counts per chunk and per region (death/regions.txt, the first matching line wins, by the entity's own x y z):
  frame-limited ("lim"):  armor_stand, item_frame + glow_item_frame, item_display + block_display + text_display
  separately:             interaction, marker, mannequin, mobs with PersistenceRequired (any other entity with Health)
Passengers are counted (a rider is an entity of its own). The framework (framework.md, "Технические рамки"): stands, frames and
display entities - at most 30 per chunk and 300 per region. Chunks over 30 and the region totals are printed; the per-place table
uses tools/build/r1_plots.txt (rect / circle + margin, the first plot that holds the entity), then the boxes of the places' steps
(server/cache/snap/*/box.json, the smallest first); "-" = outside all of them.
Only what is saved is seen: entities of a chunk that was never loaded since their place was built do not exist yet (forceload the
places first, then save-all, then run this on the world folder)."""
import collections, gzip, json, os, struct, sys, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from world_diff import read_nbt

LIM = {"armor_stand": "stand", "item_frame": "frame", "glow_item_frame": "frame",
       "item_display": "display", "block_display": "display", "text_display": "display"}
SEP = {"interaction": "interaction", "marker": "marker", "mannequin": "mannequin"}
CHUNK_MAX, REGION_MAX = 30, 300


def chunks(path):
    data = open(path, "rb").read()
    for i in range(1024):
        if len(data) < 4096: break
        off = struct.unpack_from(">I", data, i * 4)[0]
        if not off: continue
        sector = off >> 8
        length, comp = struct.unpack_from(">IB", data, sector * 4096)
        raw = data[sector * 4096 + 5: sector * 4096 + 4 + length]
        if comp == 2: raw = zlib.decompress(raw)
        elif comp == 1: raw = gzip.decompress(raw)
        elif comp != 3: continue
        yield read_nbt(raw)


def regions():
    out = []
    for ln in open(os.path.join(ROOT, "death/regions.txt")):
        f = ln.split("#")[0].split()
        if len(f) >= 9 and f[2] == "overworld":
            out.append((f[0], *map(int, f[3:9])))
    return out


def plots():
    out = []
    for ln in open(os.path.join(ROOT, "tools/build/r1_plots.txt")):
        f = ln.split("#")[0].split()
        if len(f) < 4: continue
        m = 16
        for t in f:
            if t.startswith("margin="): m = int(t[7:])
        if f[1] == "rect":
            cx, cz, w, d = map(int, f[2:6]); out.append((f[0], "r", cx - w / 2 - m, cz - d / 2 - m, cx + w / 2 + m, cz + d / 2 + m))
        elif f[1] == "circle":
            cx, cz, r = map(int, f[2:5]); out.append((f[0], "c", cx, cz, r + m, 0))
    # then the boxes of the places' steps (the world cache's snapshots, server/cache/snap/<name>/box.json: place + seam + 10), the smallest
    # first -- places not in r1_plots.txt (the hollow oak, the lairs, the contracts' spots) get their own name
    snap = os.path.join(ROOT, "server/cache/snap"); sb = []
    if os.path.isdir(snap):
        for n in os.listdir(snap):
            f = os.path.join(snap, n, "box.json")
            if os.path.exists(f):
                x1, z1, x2, z2 = json.load(open(f))["box"]; sb.append(((x2 - x1) * (z2 - z1), (n, "r", x1, z1, x2, z2)))
    return out + [b for _, b in sorted(sb)]


def kind(e):
    i = str(e.get("id", "")).replace("minecraft:", "")
    if i in LIM: return LIM[i]
    if i in SEP: return SEP[i]
    if e.get("PersistenceRequired") and "Health" in e: return "persist"
    return None


def walk(e, pos=None):
    p = e.get("Pos") or pos
    yield e, p
    for r in e.get("Passengers", []) or []:
        yield from walk(r, p)


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(1)
    world = a[0]; top = 25; jout = None; only = None
    if "--top" in a: top = int(a[a.index("--top") + 1])
    if "--json" in a: jout = a[a.index("--json") + 1]
    if "--region" in a: only = a[a.index("--region") + 1]
    d = os.path.join(world, "dimensions/minecraft/overworld/entities")
    if not os.path.isdir(d): d = os.path.join(world, "entities")
    RG, PL = regions(), plots()

    def region_of(x, y, z):
        for r, x1, y1, z1, x2, y2, z2 in RG:
            if x1 <= x <= x2 + 1 and y1 <= y <= y2 + 1 and z1 <= z <= z2 + 1: return r
        return "-"

    def plot_of(x, z):
        for n, t, a1, b1, a2, b2 in PL:
            if t == "r" and a1 <= x <= a2 and b1 <= z <= b2: return n
            if t == "c" and (x - a1) ** 2 + (z - b1) ** 2 <= a2 * a2: return n
        return "-"

    per_chunk = collections.defaultdict(collections.Counter)
    per_region = collections.defaultdict(collections.Counter)
    per_place = collections.defaultdict(collections.Counter)
    tags = collections.Counter()
    nfiles = 0
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"): continue
        nfiles += 1
        for c in chunks(os.path.join(d, fn)):
            cx, cz = (struct.unpack(">2i", c["Position"][1]) if isinstance(c.get("Position"), tuple) else (None, None))
            for e0 in c.get("Entities", []):
                for e, p in walk(e0):
                    k = kind(e)
                    if not k: continue
                    x, y, z = p if p else (0, 0, 0)
                    r = region_of(x, y, z)
                    if only and r != only: continue
                    pl = plot_of(x, z)
                    per_chunk[(cx, cz)][k] += 1
                    per_region[r][k] += 1
                    per_place[pl][k] += 1
                    if k in ("stand", "frame", "display"):
                        t = [s for s in e.get("Tags", []) if s.startswith("le.")]
                        tags[(pl, t[0] if t else "(no le. tag)", k)] += 1
    cols = ["stand", "frame", "display", "interaction", "marker", "mannequin", "persist"]
    lim = lambda c: c["stand"] + c["frame"] + c["display"]
    print("entity files: %d (%s)" % (nfiles, d))
    print("\n== regions (lim = stands + frames + displays; limit %d) ==" % REGION_MAX)
    print("%-8s %5s " % ("region", "lim") + " ".join("%11s" % c for c in cols))
    for r in sorted(per_region):
        c = per_region[r]; print("%-8s %5d " % (r, lim(c)) + " ".join("%11d" % c[k] for k in cols) + ("   OVER" if lim(c) > REGION_MAX else ""))
    print("\n== places (r1_plots.txt, then the step boxes) ==")
    print("%-14s %5s " % ("place", "lim") + " ".join("%11s" % c for c in cols))
    for p in sorted(per_place, key=lambda p: -lim(per_place[p])):
        c = per_place[p]; print("%-14s %5d " % (p, lim(c)) + " ".join("%11d" % c[k] for k in cols))
    over = sorted(((lim(c), ck) for ck, c in per_chunk.items() if lim(c) > CHUNK_MAX), reverse=True)
    print("\n== chunks over %d: %d ==" % (CHUNK_MAX, len(over)))
    for n, ck in over:
        c = per_chunk[ck]; print("chunk %s (x %d z %d): lim %d  stand %d frame %d display %d" % (ck, ck[0] * 16, ck[1] * 16, n, c["stand"], c["frame"], c["display"]))
    print("\n== top %d chunks by lim ==" % top)
    for n, ck in sorted(((lim(c), ck) for ck, c in per_chunk.items()), reverse=True)[:top]:
        print("chunk %s (x %d z %d): %d" % (ck, ck[0] * 16, ck[1] * 16, n))
    print("\n== frame-limited entities by place and first le. tag ==")
    for (pl, t, k), n in sorted(tags.items(), key=lambda kv: (kv[0][0], -kv[1])):
        print("%-14s %-24s %-8s %4d" % (pl, t, k, n))
    if jout:
        json.dump({"regions": {r: dict(c) for r, c in per_region.items()}, "places": {p: dict(c) for p, c in per_place.items()},
                   "chunks_over": [[list(ck), n] for n, ck in over]}, open(jout, "w"), indent=1)


if __name__ == "__main__":
    main()
