#!/usr/bin/env bash
# T-035: the Sword in the Poplars and the Burnt Watchtower onto the world (server STOPPED; the last place step of tools/build/r1_apply.sh,
# after the Ogre's Den; both places in one step, like cemetery+lodge; place name in the world cache: landmarks; two boxes far apart, two
# snapshots: poplar_sword, watchtower). Also the notes and the echo points of swords 2..4 (datapack entities by their plaques: the blocks
# of those places are not touched).
set -euo pipefail
cd "$(dirname "$0")/../.."
PB="-282 -122 -218 -58"     # the Sword in the Poplars: the place + its seam (16) + 10
WB="-26 -746 106 -614"      # the Burnt Watchtower: r 40 + 16 + 10
tools/terrain.sh scan $PB server/build/r1/poplar_sword_pre.bin | grep -v JAVA_TOOL
tools/terrain.sh scan $WB server/build/r1/watchtower_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_landmarks.py
python3 tools/gen_zones.py >/dev/null
python3 tools/gen_seer.py >/dev/null      # the fire zones of the staves read zones.txt
tools/terrain.sh apply server/build/r1/landmarks_terrain_p.bin | grep -v JAVA_TOOL
tools/terrain.sh apply server/build/r1/landmarks_terrain_w.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/landmarks.txt | tail -1
tools/blockwriter.sh apply server/build/r1/landmarks.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $PB server/build/r1/poplar_sword_post.bin | grep -v JAVA_TOOL
tools/terrain.sh scan $WB server/build/r1/watchtower_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places poplar_sword watchtower
python3 tools/build/landmarks_check.py
python3 tools/build/watch_view.py
