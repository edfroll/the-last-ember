#!/usr/bin/env bash
# T-057: the living White Silence onto the world (server STOPPED; a section of tools/build/r3_places.sh; the place `silence` of the world
# cache): the Field, five camps, seven polynyas, the chain that leads nowhere, three swords, the patches of powder snow. The boxes = boxes() of
# tools/build/silence_plan.py (silence_check.py compares them with these lines); only blocks are written, no terrain grid.
# The snapshots (world_cache.py) are named by these scans: $O/silence_field_pre.bin $O/silence_camp1_pre.bin $O/silence_camp2_pre.bin
# $O/silence_camp4_pre.bin $O/silence_camp5_pre.bin $O/silence_chain_pre.bin $O/silence_p1_pre.bin $O/silence_p2_pre.bin $O/silence_p3_pre.bin
# $O/silence_p6_pre.bin $O/silence_p7_pre.bin $O/silence_p5_pre.bin $O/silence_sword9_pre.bin $O/silence_snow1_pre.bin $O/silence_snow2_pre.bin
# $O/silence_snow3_pre.bin $O/silence_snow4_pre.bin $O/silence_snow5_pre.bin $O/silence_snow6_pre.bin
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r3
one() { rm -f "$O/$6_$1.bin"; tools/terrain.sh scan "$2" "$3" "$4" "$5" "$O/$6_$1.bin" 2>&1 | grep -v JAVA; [ -s "$O/$6_$1.bin" ]; }      # pre | post, the box, its name
export -f one; export O
scan() {        # the first alone (terrain.sh may have to compile its tools), then four at a time: the scans only read the world
  one "$1" -606 -1156 -335 -1007 silence_field && printf '%s\n' \
    "-452 -970 -428 -946 silence_camp1" \
    "-560 -1172 -536 -1148 silence_camp2" \
    "202 -970 226 -946 silence_camp4" \
    "27 -1330 79 -1278 silence_camp5" \
    "-116 -1044 -12 -991 silence_chain" \
    "-628 -976 -613 -962 silence_p1" \
    "-406 -992 -390 -977 silence_p2" \
    "-168 -1036 -153 -1021 silence_p3" \
    "377 -1158 393 -1144 silence_p6" \
    "472 -1183 487 -1168 silence_p7" \
    "143 -1113 185 -1091 silence_p5" \
    "-540 -935 -520 -913 silence_sword9" \
    "-506 -958 -458 -942 silence_snow1" \
    "-385 -971 -329 -945 silence_snow2" \
    "-182 -1003 -132 -941 silence_snow3" \
    "-3 -1019 81 -951 silence_snow4" \
    "93 -997 141 -941 silence_snow5" \
    "-83 -1283 -29 -1211 silence_snow6" |
    xargs -P 4 -I{} bash -c "one $1 {}"
}
scan pre
python3 tools/build/silence_build.py ${SILENCE_ARGS:-}
for g in gen_death gen_loot gen_zones gen_seer gen_biomes; do python3 tools/$g.py >/dev/null; done
python3 tools/build/validate.py $O/silence.txt | tail -1
tools/blockwriter.sh apply $O/silence.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/silence_check.py
