#!/usr/bin/env bash
# T-046: the Northern Gate of the Watch (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `watch`
# of the world cache). The box = BOX of tools/build/watch_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -900 -644 -866 -577 $O/watch_pre.bin | grep -v JAVA_TOOL
python3 tools/build/watch_build.py
for g in gen_bonfires gen_gates gen_zones gen_seer gen_regions; do python3 tools/$g.py >/dev/null; done
python3 tools/build/validate.py $O/watch.txt | tail -1
tools/blockwriter.sh apply $O/watch.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -900 -644 -866 -577 $O/watch_post.bin | grep -v JAVA_TOOL
python3 tools/build/watch_check.py
