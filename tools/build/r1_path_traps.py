#!/usr/bin/env python3
"""T-039: the traps and lairs on the main path of R1 (tools/build/path_traps_step.sh, server STOPPED; place name in the world cache:
path_traps)
  python3 tools/build/r1_path_traps.py search   the six points by the rules -> tools/build/path_traps_spots.json (+ the plan png)
  python3 tools/build/r1_path_traps.py          the build (see path_traps_build.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import path_traps_plan as P

if __name__ == "__main__" and sys.argv[1:2] == ["search"]:
    P.search()
elif __name__ == "__main__":
    import path_traps_build as B
    B.main()
