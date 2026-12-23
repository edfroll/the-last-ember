#!/usr/bin/env bash
# T-043: the walk bot over the Poison Caves and the Black Lake (no jumps), there and back: bonfire 13 -> the doors (trails of T-041), every
# hall down to the flooded passage, the hidden bridge (the second time with the weight of the black water), the dry stairs with the grate open.
# Usage: tools/build/black_water_walk.sh [filter]     (server + client Cam) -> server/build/walk/black_water_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/black_water_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; R() { tools/server.sh rcon "$1" >/dev/null; }
[ -n "${KEEP:-}" ] || { R "save-all flush"; python3 tools/build/r2_routes.py >/dev/null; python3 tools/build/black_water_routes.py; R "difficulty peaceful"; R "time set noon"; R "function last_ember:black_water/gen/lever"; [ -n "${BOTH:-}" ] || R "gamemode spectator Cam2"; }
mkdir -p server/build/walk; LOG=server/build/walk/black_water_walk_$P.log; : > "$LOG"
for n in r2_13_poison r2_13_poison_b p_halls p_halls_b p_shore p_shore_b p_bridge p_bridge_b p_bridge_b+w p_bridge+w p_dry p_dry_b r2_13_lake r2_13_lake_b; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  f="${n%+w}"
  for try in "" " RETRY"; do
    if [ "$n" != "$f" ]; then R "data modify storage last_ember:bonfires by.b15.state set value 0"; sleep 1; R "tag $P add le.bwheavy"; fi      # heavy all the way: its fire is out meanwhile
    out=$(python3 tools/walkbot.py "server/build/walk/$f.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    if [ "$n" != "$f" ]; then w=$(tools/server.sh rcon "execute if entity @a[name=$P,tag=le.bwheavy]"); R "data modify storage last_ember:bonfires by.b15.state set value 1"; R "tag $P remove le.bwheavy"; out="$out [heavy to the end: $w]"; fi
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -n "${KEEP:-}" ] || { R "difficulty easy"; }
