#!/usr/bin/env bash
# T-045: the Rotting Harbor (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `harbor` of the world
# cache). The box = BOX of tools/build/harbor_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -1352 94 -1184 228 $O/harbor_pre.bin | grep -v JAVA_TOOL
python3 tools/build/harbor_build.py
for g in gen_bonfires gen_altars gen_traders gen_zones gen_seer gen_biomes gen_regions; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/harbor.txt | tail -1
tools/blockwriter.sh apply $O/harbor.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -1352 94 -1184 228 $O/harbor_post.bin | grep -v JAVA_TOOL
python3 tools/build/harbor_check.py
