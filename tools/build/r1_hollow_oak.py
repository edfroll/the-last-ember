#!/usr/bin/env python3
"""T-038: the Hollow Oak of the junk dealer (tools/build/hollow_oak_step.sh, server STOPPED; place name in the world cache: hollow_oak)
  python3 tools/build/r1_hollow_oak.py search   the rules, the height, the way and the pendants -> tools/build/hollow_oak_spot.json
  python3 tools/build/r1_hollow_oak.py          the build (see hollow_oak_build.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hollow_oak_plan as P

if __name__ == "__main__" and sys.argv[1:2] == ["search"]:
    P.search()
elif __name__ == "__main__":
    import hollow_oak_build as HB
    HB.main()
