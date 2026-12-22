#!/usr/bin/env bash
# T-041: the frame of Р2 (the Ring Mountains and the Misty Shore) onto the world (server STOPPED), after tools/build/r1_apply.sh.
# Section `r2` of the world cache (python3 tools/world_cache.py redo r2). Its input, server/build/r2/base.bin, is the world before its first
# run and is kept: a re-run gives the same result and writes only the columns that differ (0 on a finished world).
# Two snapshots: the region (its chunks are not shared with any place of Р1) and the northern slope of the Watch ridge (north of z -592).
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p server/build/r2; RB="-1600 -672 -600 751"
tools/terrain.sh scan -1600 -592 -657 751 server/build/r2/r2_main_pre.bin
tools/terrain.sh scan -1600 -672 -657 -593 server/build/r2/r2_ridge_pre.bin
[ -f server/build/r2/base.bin ] || tools/terrain.sh scan $RB server/build/r2/base.bin
tools/terrain.sh scan $RB server/build/r2/now.bin
python3 tools/build/r2.py
for g in gen_bonfires gen_death gen_gates gen_zones gen_seer gen_elites gen_biomes; do python3 tools/$g.py >/dev/null; done
tools/terrain.sh apply server/build/r2/terrain.bin
python3 tools/build/validate.py server/build/r2/r2.txt | tail -1
tools/blockwriter.sh apply server/build/r2/r2.txt | grep -v JAVA_TOOL | tail -1
tools/biomepaint.sh | grep -v JAVA_TOOL | sed -n 1p
tools/borders.sh apply | grep -v JAVA_TOOL | tail -3
tools/server.sh sync
tools/terrain.sh scan $RB server/build/r2/after.bin
python3 tools/build/r2_check.py ground keep water
