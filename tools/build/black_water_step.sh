#!/usr/bin/env bash
# T-043: the Poison Caves and the Black Lake (Р2) into the rock under the northern ridge (server STOPPED; a section of tools/build/r2_places.sh;
# the place `black_water` of the world cache). One box = BOX of tools/build/black_water_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -972 -284 -800 -140 server/build/r2/black_water_pre.bin | grep -v JAVA_TOOL
python3 tools/build/black_water_build.py
for g in gen_bonfires gen_death gen_altars gen_loot gen_zones gen_seer gen_elites gen_biomes gen_regions; do python3 tools/$g.py > /dev/null; done      # (gen_seer: the fire zones of the staves read zones.txt)
python3 tools/build/validate.py $O/black_water.txt | tail -1
tools/blockwriter.sh apply $O/black_water.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -972 -284 -800 -140 server/build/r2/black_water_post.bin | grep -v JAVA_TOOL
python3 tools/build/black_water_check.py
