#!/usr/bin/env bash
# T-039: the traps and the lairs on the main path of R1 onto the world (server STOPPED; the last place step of tools/build/r1_apply.sh,
# after the Hollow Oak; place name in the world cache: path_traps): the pits of the two lairs with the cavities, the ways out and the
# rock round them (the Pit of the Horned One, lair a; the Burrow of the Bog Catcher, lair b), the tripwire, the scree, the spore stumps
# and the wayfarer's chest. Six parts, one place each off r1_plots.txt (path_traps_<k>_place.json); the points come from the search
# (python3 tools/build/r1_path_traps.py search -> tools/build/path_traps_spots.json, committed); the boxes below are
# path_traps_build.boxes() (the step stops if they differ). The step writes the pt_* lines of traps/traps.txt, the zones lair_<a|b>*,
# the loot tables of the lairs and the datapack (function/path_traps/gen, treasury/gen/lair_<a|b>).
set -euo pipefail
cd "$(dirname "$0")/../.."
R=server/build/r1
BOXES="a -200 -224 -123 -147;b -386 -110 -306 -33;tripwire 122 -399 164 -351;scree 7 -245 55 -203;spores 209 -90 257 -48;chest 62 342 110 384"
python3 -c "import sys; sys.path.insert(0, 'tools/build'); import path_traps_build as B; b = B.boxes(); \
s = ';'.join('%s %d %d %d %d' % ((k,) + tuple(b[k])) for k in B.ORDER); assert s == '$BOXES', s"
scan() {   # $1 = pre | post
  tools/terrain.sh scan -200 -224 -123 -147 $R/path_traps_a_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan -386 -110 -306 -33 $R/path_traps_b_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 122 -399 164 -351 $R/path_traps_tripwire_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 7 -245 55 -203 $R/path_traps_scree_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 209 -90 257 -48 $R/path_traps_spores_$1.bin | grep -v JAVA_TOOL
  tools/terrain.sh scan 62 342 110 384 $R/path_traps_chest_$1.bin | grep -v JAVA_TOOL
}
# the snapshots (world_cache.py) are named by these scans: path_traps_a_pre.bin path_traps_b_pre.bin path_traps_tripwire_pre.bin path_traps_scree_pre.bin path_traps_spores_pre.bin path_traps_chest_pre.bin
# (as paths: $R/path_traps_a_pre.bin $R/path_traps_b_pre.bin $R/path_traps_tripwire_pre.bin $R/path_traps_scree_pre.bin $R/path_traps_spores_pre.bin $R/path_traps_chest_pre.bin)
scan pre
python3 tools/build/r1_path_traps.py
python3 tools/gen_traps.py >/dev/null
python3 tools/gen_loot.py >/dev/null      # the tables loot_table/lair/r1_<a|b>
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $R/path_traps.txt | tail -1
tools/blockwriter.sh apply $R/path_traps.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/r1_check.py places path_traps_a path_traps_b path_traps_tripwire path_traps_scree path_traps_spores path_traps_chest
python3 tools/build/path_traps_check.py
