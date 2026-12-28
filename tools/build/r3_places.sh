#!/usr/bin/env bash
# T-056: the places of Р3 onto the world (server STOPPED), after tools/build/r3_apply.sh: one section per place, in this order, as in
# r2_places.sh. A new place = a comment `# T-0NN: ...` and the line of its step script tools/build/<place>_step.sh: the world cache takes its
# name from there (python3 tools/world_cache.py redo <place>); `redo r3 <places>` lays the frame of Р3 again and then all of them. A step scans
# its own box into server/build/r3/<name>_pre.bin and keeps the first scan as <name>_before.npz (the archive of the world keeps it).
set -euo pipefail
cd "$(dirname "$0")/../.."
# T-057: the living White Silence (the Field of the Frozen, seven polynyas, the chain that leads nowhere, powder snow, five camps, the swords 9..11)
tools/build/silence_step.sh
tools/biomepaint.sh | grep -v JAVA_TOOL | sed -n 1p
tools/borders.sh apply | grep -v JAVA_TOOL | tail -3
tools/server.sh sync
