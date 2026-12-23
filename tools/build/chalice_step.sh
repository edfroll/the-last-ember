#!/usr/bin/env bash
# T-046: the Chalice of Two Waters (Р2, Altar II) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `chalice`
# of the world cache). The box = BOX of tools/build/chalice_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
tools/terrain.sh scan -988 -206 -932 -164 $O/chalice_pre.bin | grep -v JAVA_TOOL
python3 tools/build/chalice_build.py
for g in gen_altars gen_zones gen_seer gen_biomes gen_regions; do python3 tools/$g.py >/dev/null; done
python3 tools/build/validate.py $O/chalice.txt | tail -1
tools/blockwriter.sh apply $O/chalice.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan -988 -206 -932 -164 $O/chalice_post.bin | grep -v JAVA_TOOL
python3 tools/build/chalice_check.py
