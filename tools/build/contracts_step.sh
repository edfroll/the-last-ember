#!/usr/bin/env bash
# T-037: the lairs of the three R1 contracts onto the world (server STOPPED; the last place step of tools/build/r1_apply.sh, after the
# band of One-Hand; place name in the world cache: contracts; three boxes far apart, three snapshots: wolf, leshy, womb):
#   wolf  — the burrow under the big oak east of the mill of Heather, the furnace and the father's hiding place in the miller's house,
#           the way from the mill door to the burrow, the path from the street to the mill, the level ritual circle (T-037b)
#           (inside the place heather);
#   leshy — the glade of the Leshy east of the Mushroom Grove (a place of its own off r1_plots.txt: leshy_place.json) and the trail of
#           clues from the trail of T-022;
#   womb  — the pool in the Crooked Fens, its bank from the decks, the reeds (inside the place fens).
# The places come from the search (python3 tools/build/r1_contracts.py search -> tools/build/contracts_spots.json, committed); the boxes
# below are those of contracts_plan.boxes() (the step stops if they differ). The step writes the R1 lines of contracts/contracts.txt.
set -euo pipefail
cd "$(dirname "$0")/../.."
WB="58 -512 146 -446"       # wolf: the burrow, the bait, the circle, the points it comes from + 10, the path from the street (T-037b)
LB="-364 -44 -275 11"       # leshy: the glade + its seam (8) + 10 and the start of the trail of clues
MB="-380 282 -313 349"      # womb: the pool, the bank, the branches + 10
python3 -c "import sys; sys.path.insert(0, 'tools/build'); import contracts_plan as P; b = P.boxes(); \
assert ' '.join(map(str, b['wolf'])) == '$WB' and ' '.join(map(str, b['leshy'])) == '$LB' and ' '.join(map(str, b['womb'])) == '$MB', b"
tools/terrain.sh scan $WB server/build/r1/wolf_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan $LB server/build/r1/leshy_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan $MB server/build/r1/womb_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_contracts.py
python3 tools/gen_contracts.py >/dev/null
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
tools/terrain.sh apply server/build/r1/contracts_terrain_wolf.bin | grep -v JAVA_TOOL
tools/terrain.sh apply server/build/r1/contracts_terrain_leshy.bin | grep -v JAVA_TOOL
tools/terrain.sh apply server/build/r1/contracts_terrain_womb.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/contracts.txt | tail -1
tools/blockwriter.sh apply server/build/r1/contracts.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $WB server/build/r1/wolf_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan $LB server/build/r1/leshy_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan $MB server/build/r1/womb_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places wolf+heather leshy womb+fens
python3 tools/build/contracts_check.py
