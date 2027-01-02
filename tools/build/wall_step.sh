#!/usr/bin/env bash
# T-056: the Gates of the Wall (the shaft, the crest, the northern descent) onto the world (server STOPPED; a section of tools/build/r3_places.sh; the place `wall` of
# the world cache). The box = BOX of tools/build/wall_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r3
scan() { tools/terrain.sh scan -652 -912 102 -847 "$O/wall_$1.bin" | grep -v JAVA_TOOL; }
scan pre
python3 tools/build/wall_build.py
for g in gen_gates gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done
python3 tools/build/validate.py $O/wall.txt | tail -1
tools/blockwriter.sh apply $O/wall.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/wall_check.py
