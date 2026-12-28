#!/usr/bin/env bash
# T-054: the frame of Р3 (the White Silence) onto the world (server STOPPED), after tools/build/r2_places.sh.
# Section `r3` of the world cache (python3 tools/world_cache.py redo r3). Its input, server/build/r3/base.bin, is the world before its first
# run and is kept: a re-run gives the same result and writes only the columns that differ (0 on a finished world).
# Three snapshots: the region north of the Wall and the two ends of the wall ridge beyond the old area (no chunk is shared with a place of Р1, Р2).
# Order: relief -> blocks (trails, posts, spruces) -> winter (ice and snow on whatever stands under the open sky) -> biomes -> barriers.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p server/build/r3; RB="-1600 -1600 1599 -641"
tools/terrain.sh scan -1600 -1600 1599 -881 server/build/r3/r3_main_pre.bin
tools/terrain.sh scan 752 -880 1599 -641 server/build/r3/r3_east_pre.bin
tools/terrain.sh scan -1600 -880 -1505 -673 server/build/r3/r3_west_pre.bin
[ -f server/build/r3/base.bin ] || tools/terrain.sh scan $RB server/build/r3/base.bin
tools/terrain.sh scan $RB server/build/r3/now.bin
python3 tools/build/r3.py
for g in gen_bonfires gen_death gen_gates gen_zones gen_seer gen_elites gen_biomes; do python3 tools/$g.py >/dev/null; done
tools/terrain.sh apply server/build/r3/terrain.bin
python3 tools/build/validate.py server/build/r3/r3.txt | tail -1
tools/blockwriter.sh apply server/build/r3/r3.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh snow server/build/r3/snow.bin server/build/r3/seal.txt
tools/biomepaint.sh | grep -v JAVA_TOOL | sed -n 1p
tools/borders.sh apply | grep -v JAVA_TOOL | tail -3
tools/server.sh sync
tools/terrain.sh scan $RB server/build/r3/after.bin
python3 tools/build/r3_check.py ground keep water snow trees profiles markers
