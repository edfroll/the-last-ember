#!/usr/bin/env bash
# T-047: the walk bot over the Isle of Mists, no jumps, there and back: is_up (the end of the dock - bonfire 18 - the chapel), is_down (the
# chapel - the bottom of the well - the pool).
# Usage: tools/build/isle_walk.sh [filter]     (server + client Cam) -> server/build/walk/isle_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/isle_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
mkdir -p server/build/walk; P="${PLAYER:-Cam}"; LOG=server/build/walk/isle_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then python3 tools/build/isle_routes.py; R "difficulty peaceful"; R "time set noon"; fi
R "scoreboard players set #fog le.is 1"; R "data modify storage last_ember:isle fog set value 1"      # T-053: the mist open for good: a bot without the Drop is put back to the pier
for n in ${ROUTES:-is_up is_up_b is_down is_down_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -z "${KEEP:-}" ] && R "difficulty easy"
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
