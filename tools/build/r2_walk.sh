#!/usr/bin/env bash
# T-041: the walk bot over every trail of the frame of Р2 there and back (no jumps), after r1_routes.py + r2_routes.py; a failed route once more.
# PLAYER=Cam2 KEEP=1 tools/build/r2_walk.sh ... : a second bot at the same time (KEEP: the gate and the difficulty stay as they are).
# Usage: tools/build/r2_walk.sh [filter]    summary -> server/build/walk/r2_walk_<player>.log
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG="server/build/walk/r2_walk_$P.log"; : > "$LOG"
tools/server.sh rcon 'function last_ember:gate/open {id:"west_pass"}' >/dev/null; sleep 2
DIFF=$(tools/server.sh rcon difficulty | awk '{print tolower($NF)}'); tools/server.sh rcon "difficulty peaceful" >/dev/null
tools/server.sh rcon "scoreboard players set #path_off le.tr 1" >/dev/null   # T-052: the traps of the roads are walked round by path_traps_walk.sh and wayside_walk.sh
for f in server/build/walk/r2_*.json; do
  n=$(basename "$f" .json); [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "$f" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -n "${KEEP:-}" ] || { tools/server.sh rcon "scoreboard players set #path_off le.tr 0" >/dev/null; tools/server.sh rcon 'function last_ember:gate/close {id:"west_pass"}' >/dev/null; tools/server.sh rcon "difficulty ${DIFF:-normal}" >/dev/null; }
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
