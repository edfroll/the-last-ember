#!/usr/bin/env bash
# T-039: the walk bot through the traps and lairs of the main path (no jumps): p_exit_a/b (from the floor under the pit by the way out
# onto the ground and back), p_tour_a/b (in the cavity: the chest, the bed, the notes), p_scree_out (up out of the washout and back),
# p_round_* (the trail past each trap by its edge, the traps on: none may fire). The lair owners stay asleep (#lair_hold), the pits are
# opened for the walks under them and closed after. Needs the server and the dev client Cam; routes from tools/build/path_traps_routes.py
# (the server stopped). Optional filter: a part of the route name. Summary -> server/build/walk/path_traps_walk.log.
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1"; }
LOG=server/build/walk/path_traps_walk.log; : > "$LOG"
DIFF=$(R difficulty | awk '{print tolower($NF)}'); R "difficulty easy" >/dev/null; R "gamemode spectator Cam2" >/dev/null; R "time set noon" >/dev/null
R "execute as Cam run function last_ember:sleep/set_awake {ticks:0}" >/dev/null
R "scoreboard players set #lair_hold le.tr 1" >/dev/null; R "scoreboard players set #path_off le.tr 0" >/dev/null
R "effect give Cam minecraft:resistance infinite 4 true" >/dev/null; R "effect give Cam minecraft:regeneration infinite 4 true" >/dev/null
fired() { R "scoreboard players get #pt_$1_st le.tr" | grep -oE 'has -?[0-9]+' | grep -oE -- '-?[0-9]+'; }
walk() {
  n=$1; shift; out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --out "server/build/walk/$n" "$@" 2>&1 | grep -E "PROBLEM|END")
  echo "$n :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
  if echo "$out" | grep -q PROBLEM; then
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --out "server/build/walk/$n" "$@" 2>&1 | grep -E "PROBLEM|END")
    echo "$n RETRY :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
  fi
}
for f in server/build/walk/p_*.json; do
  n=$(basename "$f" .json)
  [ -n "${1:-}" ] && [[ "$n" != *$1* ]] && continue
  for t in pt_pit_a pt_pit_b pt_arrows pt_plate pt_scree pt_spores; do R "function last_ember:trap/reset {id:\"$t\"}" >/dev/null; done
  case "$n" in
    p_exit_*|p_tour_*) R "function last_ember:trap/fire {id:\"pt_pit_${n: -1}\"}" >/dev/null; sleep 2 ;;
    p_scree_out) R "function last_ember:trap/fire {id:\"pt_scree\"}" >/dev/null; sleep 3 ;;
  esac
  walk "$n"
  case "$n" in
    p_round_pit_*) k=${n: -1}; s=$(fired pit_$k); echo "$n :: the pit state after the walk $s (0: not fired)" | tee -a "$LOG" ;;
    p_round_tripwire) s=$(fired arrows); echo "$n :: the arrows state after the walk $s (0: not fired)" | tee -a "$LOG" ;;
    p_round_scree) s=$(fired scree); echo "$n :: the scree state after the walk $s (0: not fired)" | tee -a "$LOG" ;;
    p_round_spores) s=$(fired spores); echo "$n :: the spores state after the walk $s (0: not fired)" | tee -a "$LOG" ;;
  esac
done
for t in pt_pit_a pt_pit_b pt_arrows pt_plate pt_scree pt_spores; do R "function last_ember:trap/reset {id:\"$t\"}" >/dev/null; done
R "scoreboard players set #lair_hold le.tr 0" >/dev/null; R "effect clear Cam" >/dev/null
R "difficulty ${DIFF:-easy}" >/dev/null; R "gamemode survival Cam2" >/dev/null
