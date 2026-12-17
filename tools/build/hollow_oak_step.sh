#!/usr/bin/env bash
# T-038: the Hollow Oak of the junk dealer onto the world (server STOPPED; the last place step of tools/build/r1_apply.sh, after the
# lairs of the contracts; place name in the world cache: hollow_oak): the hollow trunk with the shop and the nest, the roots, the boughs,
# the way in; the pendants on the way from the trail R -> 6 (decoration outside the place: hollow_oak_deco.json). A place of its own off
# r1_plots.txt (hollow_oak_place.json); the point is HQ's answer T-038 (B), the height and the pendants come from the search
# (python3 tools/build/r1_hollow_oak.py search -> tools/build/hollow_oak_spot.json, committed); the box below is hollow_oak_plan.box()
# (the step stops if it differs). The step writes traders/r1_junk.gen.txt and the zone hollow_oak.
set -euo pipefail
cd "$(dirname "$0")/../.."
HB="-358 -274 -282 -166"     # the place + seam + 10, the way of the pendants and their trees + 10
python3 -c "import sys; sys.path.insert(0, 'tools/build'); import hollow_oak_plan as P; b = P.box(); \
assert ' '.join(map(str, b)) == '$HB', b"
tools/terrain.sh scan $HB server/build/r1/hollow_oak_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_hollow_oak.py
python3 tools/gen_traders.py >/dev/null
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
tools/terrain.sh apply server/build/r1/hollow_oak_terrain.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/hollow_oak.txt | tail -1
tools/blockwriter.sh apply server/build/r1/hollow_oak.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $HB server/build/r1/hollow_oak_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places hollow_oak
python3 tools/build/hollow_oak_check.py
