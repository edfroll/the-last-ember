#!/usr/bin/env bash
# T-048: the walk bot over the Secret Tunnel, the Dangerous Climb and the way to the Ice Grotto, no jumps, there and back (passes_routes.py).
# Usage: tools/build/passes_walk.sh [filter]     (server + client Cam) -> server/build/walk/passes_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/passes_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/passes_walk_$P.log; mkdir -p server/build/walk; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then
  R "save-all flush"; sleep 2; python3 tools/build/passes_routes.py
  R "difficulty peaceful"; R "time set noon"; R "scoreboard players set #path_off le.tr 1"      # the crumbling ledges hold (test_passes.py collapse)
fi
for n in ${ROUTES:-ps_tunnel ps_tunnel_b ps_river ps_river_b ps_west ps_west_b ps_east ps_east_b ps_ice ps_ice_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
if [ -z "${KEEP:-}" ]; then R "difficulty easy"; R "scoreboard players set #path_off le.tr 0"; fi
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
