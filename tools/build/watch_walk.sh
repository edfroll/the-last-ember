#!/usr/bin/env bash
# T-046: the walk bot over the Northern Gate of the Watch, no jumps, there and back, the gate open: wt_in (bonfire 21 - 22 - the gate - 16 blocks beyond),
# wt_out (the gate and the square), and the trail of T-041 (21 - the gate).
# Usage: tools/build/watch_walk.sh [filter]     (server + client Cam) -> server/build/walk/watch_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/watch_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/watch_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then
  python3 tools/build/r2_routes.py >/dev/null; python3 tools/build/watch_routes.py
  R "difficulty peaceful"; R "time set noon"; R "function last_ember:gate/open {id:\"watch_gates\"}"
fi
for n in ${ROUTES:-r2_21_gate r2_21_gate_b wt_in wt_in_b wt_out wt_out_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
if [ -z "${KEEP:-}" ]; then R "difficulty easy"; R "function last_ember:gate/close {id:\"watch_gates\"}"; fi
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
