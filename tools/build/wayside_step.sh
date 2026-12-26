#!/usr/bin/env bash
# T-052: the traps and the lairs on the roads of Р2 onto the world (server STOPPED; the last place of tools/build/r2_places.sh; the place
# `wayside` of the world cache). The boxes = boxes() of tools/build/wayside_plan.py (wayside_check.py compares them with these lines); only
# blocks are written, no terrain grid.
# The snapshots (world_cache.py) are named by these scans: $O/wayside_f_pre.bin $O/wayside_h_pre.bin $O/wayside_glint_pre.bin
# $O/wayside_wolf_pre.bin $O/wayside_camp_pre.bin
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
one() { rm -f "$O/$6_$1.bin"; tools/terrain.sh scan "$2" "$3" "$4" "$5" "$O/$6_$1.bin" 2>&1 | grep -v JAVA; [ -s "$O/$6_$1.bin" ]; }      # pre | post, the box, its name
export -f one; export O
scan() {        # the first alone (terrain.sh may have to compile its tools), then four at a time: the scans only read the world
  one "$1" -782 -274 -719 -197 wayside_f && printf '%s\n' "-1150 141 -1073 204 wayside_h" \
    "-949 -501 -910 -467 wayside_glint" \
    "-727 -42 -681 4 wayside_wolf" \
    "-820 109 -786 143 wayside_camp" |
    xargs -P 4 -I{} bash -c "one $1 {}"
}
scan pre
python3 tools/build/wayside_build.py ${WAYSIDE_ARGS:-}
for g in gen_traps gen_loot gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/wayside.txt | tail -1
tools/blockwriter.sh apply $O/wayside.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/wayside_check.py
