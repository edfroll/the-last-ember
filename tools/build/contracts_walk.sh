#!/usr/bin/env bash
# T-037: the walk bot along the routes of tools/build/contracts_routes.py: k_mill(_b) (Heather's street -> the path of T-037b -> the mill's
# door, no jumps), k_burrow(_b) (the mill's door -> the burrow, no jumps), k_circle(_b) (the bait -> the ritual circle -> the miller's
# door, no jumps), k_bank(_b) (the boardwalk -> the bait bank of the womb, no jumps), k_branch(_b) (the bank -> the branch b clue,
# --jump), k_leshy(_b) (the T-022 trail -> the clues -> the glade -> both braziers, --jump). Peaceful, --clear. Needs the server and the
# dev client Cam. Optional filter: a part of the route name. Summary -> server/build/walk/contracts_walk.log.
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1" >/dev/null; }
LOG=server/build/walk/contracts_walk.log; : > "$LOG"
DIFF=$(tools/server.sh rcon difficulty | awk '{print tolower($NF)}'); R "difficulty peaceful"; R "gamemode spectator Cam2"; R "time set noon"
R "execute as Cam run function last_ember:sleep/set_awake {ticks:0}"
walk() {
  n=$1; shift; out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --out "server/build/walk/$n" "$@" 2>&1 | grep -E "PROBLEM|END|jump|NUDGE")
  echo "$n :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
  if echo "$out" | grep -q PROBLEM; then
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --out "server/build/walk/$n" "$@" 2>&1 | grep -E "PROBLEM|END|jump|NUDGE")
    echo "$n RETRY :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
  fi
}
for n in k_mill k_mill_b k_burrow k_burrow_b k_circle k_circle_b k_bank k_bank_b k_branch k_branch_b k_leshy k_leshy_b; do
  [ -n "${1:-}" ] && [[ "$n" != *$1* ]] && continue
  if python3 -c "import json,sys; sys.exit(0 if json.load(open('server/build/walk/$n.json')).get('jumps') else 1)"; then walk $n --jump; else walk $n; fi
done
R "difficulty ${DIFF:-easy}"; R "gamemode survival Cam2"
