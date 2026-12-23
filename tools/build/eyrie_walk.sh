#!/usr/bin/env bash
# T-044: the walk bot over the Eagle's Eyrie and the mine, no jumps, there and back: e_fort, e_stair, e_mine, e_face, e_work1..4 and the trails
# of T-041 at the two ends (20 -> 21, 21 -> gate). The gusts are off (#wind_off), the grate is open, the infested wall dug at its hole; all put back.
# Usage: tools/build/eyrie_walk.sh [filter]     (server + client Cam) -> server/build/walk/eyrie_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/eyrie_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/eyrie_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then
  python3 tools/build/r2_routes.py >/dev/null; python3 tools/build/eyrie_routes.py
  R "difficulty peaceful"; R "scoreboard players set #wind_off le.ey 1"; R "scoreboard players set #grate le.ey 1"; R "time set noon"
  R "gamemode spectator $P"; R "tp $P -959.5 74 -411.5"; sleep 5; R "fill -960 73 -415 -959 74 -415 air"
fi
for n in ${ROUTES:-e_fort e_fort_b e_stair e_stair_b e_mine e_mine_b e_face e_face_b e_work1 e_work1_b e_work2 e_work2_b e_work3 e_work3_b e_work4 e_work4_b r2_20_21 r2_20_21_b r2_21_gate r2_21_gate_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
if [ -z "${KEEP:-}" ]; then
  R "gamemode spectator $P"; R "tp $P -959.5 74 -411.5"; sleep 5; R "fill -960 73 -415 -959 73 -415 minecraft:infested_stone"
  R "scoreboard players set #wind_off le.ey 0"; R "scoreboard players set #grate le.ey 0"; R "difficulty easy"
fi
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
