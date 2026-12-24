#!/usr/bin/env bash
# T-051: the walk bot of the Tower of Thorns, there and back, without jumps (tools/build/thorns_routes.py): the trail, each stone -> the door,
# the door -> the roof, the roof -> the chambers -> the door. For the run the dragon is off (#d.off), the traps are off (#path_off), the
# suitors are away, the door is open (#ever) and the chambers too (#d.st 2); afterwards everything is as in a new world.
# Usage: tools/build/thorns_walk.sh [filter]     (server + client Cam) -> server/build/walk/thorns_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/thorns_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
mkdir -p server/build/walk; P="${PLAYER:-Cam}"; LOG=server/build/walk/thorns_walk_$P.log; : > "$LOG"; R() { python3 tools/rcon.py "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then
  python3 tools/build/thorns_routes.py || exit 1
  R "difficulty easy"; R "time set noon"; R "scoreboard players set #d.off le.tr 1"; R "gamemode survival $P"; R "execute as $P run function last_ember:thorns/gen/tp_hall"; sleep 4; R "function last_ember:thorns/gen/reset"
  R "scoreboard players set #d.off le.tr 1"; R "scoreboard players set #path_off le.tr 1"; for k in 1 2 3 4 5 6 7; do R "scoreboard players set #g$k.st le.th 1"; done; R "kill @e[tag=le.thgr]"
  R "scoreboard players set #ever le.th 1"; R "scoreboard players set #open le.th 1"; R "function last_ember:thorns/gen/door_sync"; R "scoreboard players set #d.st le.tr 2"; R "function last_ember:treasury/gen/thorns/unlock"
fi
for n in ${ROUTES:-th_trail th_trail_b th_north th_north_b th_south th_south_b th_tower th_tower_b th_rooms th_rooms_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
if [ -z "${KEEP:-}" ]; then R "scoreboard players set #path_off le.tr 0"; R "function last_ember:thorns/gen/reset"; fi
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
