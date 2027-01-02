#!/usr/bin/env bash
# T-056: the walk bot over the road before the Wall and the Black Post, no jumps, there and back: po_road (the Watch gate - the gate of the Post - bonfire 23),
# po_yard (every house), po_keep (the keep up to its roof), po_wall (the walk of the fortress on all three sides). KEEP=1 PLAYER=Cam2: a second bot at once.
# Usage: tools/build/post_walk.sh [filter]     (server + client Cam) -> server/build/walk/post_walk_<player>.log
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/post_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then python3 tools/build/post_routes.py; R "difficulty peaceful"; R "time set noon"; fi
for n in ${ROUTES:-po_road po_road_b po_yard po_yard_b po_keep po_keep_b po_wall po_wall_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
if [ -z "${KEEP:-}" ]; then R "difficulty easy"; fi
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
