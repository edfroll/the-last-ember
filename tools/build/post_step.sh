#!/usr/bin/env bash
# T-056: the Black Post of the Watch and its road onto the world (server STOPPED; a section of tools/build/r3_places.sh; the place `post` of
# the world cache). The box = BOX of tools/build/post_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r3
scan() { tools/terrain.sh scan -892 -849 -498 -645 "$O/post_$1.bin" | grep -v JAVA_TOOL; }
scan pre
python3 tools/build/post_build.py
for g in gen_bonfires gen_loot gen_traders gen_zones gen_seer gen_regions; do python3 tools/$g.py >/dev/null; done
python3 tools/build/validate.py $O/post.txt | tail -1
tools/blockwriter.sh apply $O/post.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/post_check.py
