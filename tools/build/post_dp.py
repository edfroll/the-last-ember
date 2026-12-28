#!/usr/bin/env python3
"""T-056: the datapack part of the Black Post"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); DP = os.path.join(ROOT, "datapack/data/last_ember")


def data(M):
    """our lines of the shared data files"""
    from r1 import replace_lines
    from chalice_dp import in_place
    x1, z1, x2, z2 = M["platform"]
    replace_lines(os.path.join(ROOT, "bonfires/bonfires.txt"), ["23 "], ["23 r3_post       overworld  %d %d %d  normal  r1  nofade   # T-056: the yard of the Black Post" % tuple(M["fire"])])
    in_place(os.path.join(ROOT, "zones/zones.txt"), lambda l: re.match(r"post\s", l), ["%-12s overworld box  %d 70 %d  %d 125 %d  no_spawn   # T-056: the Black Post" % ("post", x1, z1, x2, z2)], end=True)


def run(M): data(M)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); run(json.load(open(os.path.join(ROOT, "server/build/r3/post.json"), encoding="utf-8")))
