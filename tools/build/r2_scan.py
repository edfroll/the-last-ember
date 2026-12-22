#!/usr/bin/env python3
"""T-041: the saved world block by block over the frame of Р2 (x -1600..-700, z -672..751), 4 processes:
  ore      ore blocks in every chunk of the area outside the mine of T-044 (its own list in server/build/r2/eyrie.json): 0 (gen_no_ore)
  flow     flowing water (level 1..15) within 12 blocks of the trails, pads and the door, from 6 below the ground of the trail up: 0
           (run it after the server has ticked there: r2_walk.sh)
Usage: python3 tools/build/r2_scan.py [world_dir]      exit 1 when any"""
import collections, json, os, re, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fens_scan as FS
ROOT = FS.ROOT; ORE = re.compile(r"_ore$|raw_(iron|copper|gold)_block|ancient_debris"); BOX = (-1600, -672, -700, 751)
M = json.load(open(os.path.join(ROOT, "server/build/r2/r2.json"))); NEAR = {}
EY = os.path.join(ROOT, "server/build/r2/eyrie.json"); MINE = {(o[0], o[1], o[2]) for o in json.load(open(EY))["ore"]} if os.path.exists(EY) else set()
def mark(x, z, y):
    for cx in range((int(x) - 12) >> 4, ((int(x) + 12) >> 4) + 1):
        for cz in range((int(z) - 12) >> 4, ((int(z) + 12) >> 4) + 1): NEAR.setdefault((cx, cz), []).append((x, y, z))
for t in M["trails"]:
    for p in t["prof"][::3]: mark(p[0], p[1], p[2])
for b in M["bonfires"]: mark(b[2], b[4], b[3])
mark(M["door"][0], M["door"][2], M["door"][1])
def idx(bs, n):
    data = bs.get("data") or []
    if n == 1: return [0] * 4096
    bits = max(4, (n - 1).bit_length()); per = 64 // bits; out = []; m = (1 << bits) - 1
    for v in data:
        v &= (1 << 64) - 1
        for k in range(per): out.append((v >> (k * bits)) & m)
    return out[:4096]
def region(path):
    ore = collections.Counter(); flow = []; n = 0
    for c in FS.sb.chunks(path):
        cx, cz = c.get("xPos"), c.get("zPos")
        if cx is None or cx * 16 + 15 < BOX[0] or cx * 16 > BOX[2] or cz * 16 + 15 < BOX[1] or cz * 16 > BOX[3]: continue
        n += 1; pts = NEAR.get((cx, cz))
        for s in c.get("sections", []):
            bs = s.get("block_states") or {}; pal = bs.get("palette", [])
            Y = s.get("Y", 0) * 16; hot = {}
            for i, p in enumerate(pal):
                nm = p if isinstance(p, str) else (p.get("id") or p.get("Name") or p.get("") or "")
                if ORE.search(nm): hot[i] = nm
            if hot:
                for k, i in enumerate(idx(bs, len(pal))):
                    if i in hot: ore["mine" if (cx * 16 + k % 16, Y + k // 256, cz * 16 + (k // 16) % 16) in MINE else hot[i]] += 1
            if not pts or not any(p[1] - 6 - 16 < Y < p[1] + 20 for p in pts): continue
            fl = {i for i, p in enumerate(pal) if isinstance(p, dict) and (p.get("id") or p.get("Name")) == "minecraft:water" and str((p.get("properties") or p.get("Properties") or {}).get("level", "0")) != "0"}
            if not fl: continue
            for k, i in enumerate(idx(bs, len(pal))):
                if i in fl:
                    x, y, z = cx * 16 + k % 16, Y + k // 256, cz * 16 + (k // 16) % 16
                    if any(abs(x - p[0]) <= 12 and abs(z - p[2]) <= 12 and p[1] - 6 <= y <= p[1] + 20 for p in pts): flow.append((x, y, z))
    return n, ore, flow
if __name__ == "__main__":
    w = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "server/world"); d = os.path.join(w, "dimensions/minecraft/overworld/region")
    ps = [os.path.join(d, f"r.{x}.{z}.mca") for x in range(-1600 // 512, -700 // 512 + 1) for z in range(-672 // 512, 751 // 512 + 1)]
    ps = [p for p in ps if os.path.exists(p)]; n = 0; ore = collections.Counter(); flow = []
    with Pool(4) as po:
        for a, b, c in po.imap_unordered(region, ps): n += a; ore += b; flow += c
    mine = ore.pop("mine", 0); ore = +ore
    print(f"{n} chunks: ore: {sum(ore.values())} outside the mine {dict(ore)}, {mine} in it; flowing water near trails, pads, the door: {len(flow)} {flow[:8]}"); sys.exit(1 if ore or flow else 0)
