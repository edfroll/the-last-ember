#!/usr/bin/env bash
# T-049: the places of the band of the Ebb (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `ebb` of the
# world cache): three camps, five traces, the band's footpath and the steps to camp 2. The boxes = boxes() of tools/build/ebb_plan.py; only
# blocks are written, no terrain grid. Trace 2 shares chunks with `valley`.
# The snapshots (world_cache.py) are named by these scans: $O/ebb_camp_1_pre.bin $O/ebb_camp_2_pre.bin $O/ebb_camp_3_pre.bin
# $O/ebb_trace_1_pre.bin $O/ebb_trace_2_pre.bin $O/ebb_trace_3_pre.bin $O/ebb_trace_4_pre.bin $O/ebb_trace_5_pre.bin $O/ebb_path_pre.bin
# $O/ebb_spur_pre.bin
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
one() { tools/terrain.sh scan "$2" "$3" "$4" "$5" "$O/$6_$1.bin" 2>&1 | grep -v JAVA; }      # pre | post, the box, its name
export -f one; export O
scan() {        # four at a time: the scans only read the world
  printf '%s\n' "-1210 -318 -1173 -283 ebb_camp_1" \
    "-1228 35 -1197 64 ebb_camp_2" \
    "-1076 162 -1043 193 ebb_camp_3" \
    "-1241 48 -1214 79 ebb_trace_1" \
    "-1222 -398 -1195 -359 ebb_trace_2" \
    "-728 -178 -699 -151 ebb_trace_3" \
    "-850 -322 -825 -297 ebb_trace_4" \
    "-1002 147 -975 172 ebb_trace_5" \
    "-1207 -302 -1154 8 ebb_path" \
    "-1217 50 -1182 74 ebb_spur" |
    xargs -P 4 -I{} bash -c "one $1 {}"
}
scan pre
python3 tools/build/ebb_build.py ${EBB_ARGS:-}
python3 tools/build/validate.py $O/ebb.txt | tail -1
tools/blockwriter.sh apply $O/ebb.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/ebb_check.py
