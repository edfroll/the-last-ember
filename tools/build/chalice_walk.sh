#!/usr/bin/env bash
# T-046: the walk bot over the Chalice of Two Waters, no jumps, there and back: ch_in (bonfire 13 - the stair - the platform - round the pit on both
# sides), ch_pit (every pedestal, down into the pit), and the trail of T-041 past the foot of the stair (13 - the lake).
# Usage: tools/build/chalice_walk.sh [filter]     (server + client Cam) -> server/build/walk/chalice_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/chalice_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/chalice_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then
  python3 tools/build/r2_routes.py >/dev/null; python3 tools/build/chalice_routes.py
  R "difficulty peaceful"; R "time set noon"
fi
for n in ${ROUTES:-r2_13_lake r2_13_lake_b ch_in ch_in_b ch_pit ch_pit_b}; do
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
