#!/usr/bin/env bash
# T-052: the walk bot through the traps and the lairs of the roads of Р2 (no jumps): ws_lair_f/h (from the floor under the pit to the chest, the
# notes, by the way out onto the ground) and _b (back down), ws_wolf_out, ws_barrel, ws_edge_* / ws_lane_camp1..3 (the road past each point, the
# traps on: none may fire). The owners sleep (#lair_hold), the pits are opened for the walks under them. Needs the server and the dev client Cam;
# the routes from tools/build/wayside_routes.py. Optional filter: a part of the name. Exit 1: a problem left or a trap fired.
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1"; }; fails=0
LOG=server/build/walk/wayside_walk.log; : > "$LOG"
DIFF=$(R difficulty | awk '{print tolower($NF)}'); R "difficulty easy" >/dev/null; R "gamemode spectator Cam2" >/dev/null; R "time set noon" >/dev/null; R "gamemode survival Cam" >/dev/null
R "execute as Cam run function last_ember:sleep/set_awake {ticks:0}" >/dev/null; R "scoreboard players set #lair_hold le.tr 1" >/dev/null; R "scoreboard players set #path_off le.tr 0" >/dev/null
R "effect give Cam minecraft:resistance infinite 4 true" >/dev/null; R "effect give Cam minecraft:regeneration infinite 4 true" >/dev/null
T="ws_pit_f ws_pit_h ws_wolf ws_smoke ws_ember"; reset() { for t in $T; do R "function last_ember:trap/reset {id:\"$t\"}" >/dev/null; done; }
for f in server/build/walk/ws_*.json; do
  n=$(basename "$f" .json); [ -n "${1:-}" ] && [[ "$n" != *$1* ]] && continue
  read -r X Z < <(python3 -c "import json,sys; d=json.load(open('$f')); p=(d['points'] if isinstance(d,dict) else d)[0]; print(int(p[0]),int(p[1]))")
  R "forceload add $X $Z" >/dev/null; sleep 1; reset
  case "$n" in
    ws_lair_f*) R 'function last_ember:trap/fire {id:"ws_pit_f"}' >/dev/null; sleep 1.5 ;;
    ws_lair_h*) R 'function last_ember:trap/fire {id:"ws_pit_h"}' >/dev/null; sleep 1.5 ;;
    ws_wolf_out*) R 'function last_ember:trap/fire {id:"ws_wolf"}' >/dev/null; sleep 1.5 ;;
  esac
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "$f" --clear --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"; echo "$out" | grep -q PROBLEM || break
  done
  echo "$out" | grep -q PROBLEM && fails=$((fails+1)); [ -n "$out" ] || fails=$((fails+1))
  case "$n" in ws_edge_*|ws_lane_*|ws_barrel*) for t in $T ws_arrows ws_glint; do s=$(R "scoreboard players get #${t}_st le.tr" | grep -oE 'has -?[0-9]+' | grep -oE -- '-?[0-9]+'); [ "${s:-0}" = 0 ] || { echo "$n :: FIRED $t ($s)" | tee -a "$LOG"; fails=$((fails+1)); }; done ;; esac
  R "forceload remove $X $Z" >/dev/null
done
reset; R "scoreboard players set #lair_hold le.tr 0" >/dev/null; R "effect clear Cam" >/dev/null; R "difficulty ${DIFF:-normal}" >/dev/null; R "gamemode survival Cam2" >/dev/null
echo "$(grep -c '::' "$LOG") runs, problems: $fails"; [ "$fails" = 0 ]
