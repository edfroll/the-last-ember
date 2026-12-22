#!/usr/bin/env bash
# T-042: the walk bot over the Pass and the Healing Vale (no jumps): the road 12 -> 13 and back, the same with every niche, the towers, the
# note of the sword, bonfire 13 -> the font -> the pier; the trails of T-041 through the vale. The rockfall is off (#path_off).
# Usage: tools/build/valley_walk.sh [filter]     (server + client Cam) -> server/build/walk/valley_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/valley_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; [ -n "${KEEP:-}" ] || { python3 tools/build/r2_routes.py >/dev/null; python3 tools/build/valley_routes.py; }
LOG=server/build/walk/valley_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
R "difficulty peaceful"; R "scoreboard players set #path_off le.tr 1"; [ "$P" = Cam2 ] || [ -n "${BOTH:-}" ] || R "gamemode spectator Cam2"; R "time set noon"
for n in r2_12_13 r2_12_13_b y_niches y_niches_b y_tower y_tower_b y_ruin y_ruin_b y_note y_note_b y_pier y_pier_b r2_13_poison r2_13_poison_b r2_13_lake r2_13_lake_b; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -n "${KEEP:-}" ] || { R "scoreboard players set #path_off le.tr 0"; R "difficulty easy"; }
