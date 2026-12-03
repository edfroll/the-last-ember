#!/usr/bin/env bash
# T-036: the walk bot to the band's camps, its traces and through the Mill of One-Hand (routes from tools/build/bands_routes.py):
# b_mill / b_mill_b (a trail -> the slot behind the wheel, natural ground and the ravine's bank, --jump), b_cellar / b_cellar_b (the slot
# -> the cellar -> the secret room -> the ladder -> the hatch -> the mill's floor and back, no jumps; the bin pushed aside first, the hatch
# opened by the bot's way: the secret room visited, then the hatch open for good), b_camp<k>(_b), b_trace<n>(_b) (the trail -> the camp /
# the trace; --jump where the route file says so). Peaceful (the band and One-Hand away), --clear. Needs the server and the dev client
# Cam. Optional filter: a part of the route name. Summary -> server/build/walk/bands_walk.log.
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1" >/dev/null; }
LOG=server/build/walk/bands_walk.log; : > "$LOG"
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
for n in b_mill b_mill_b b_cellar b_cellar_b b_camp1 b_camp1_b b_camp2 b_camp2_b b_camp3 b_camp3_b b_trace1 b_trace1_b b_trace2 b_trace2_b \
         b_trace3 b_trace3_b b_trace4 b_trace4_b b_trace5 b_trace5_b; do
  [ -n "${1:-}" ] && [[ "$n" != *$1* ]] && continue
  if [ "$n" = b_cellar ]; then
    R "forceload add -262 -312 -228 -290"; R "function last_ember:bands/gen/bin_open"; R "scoreboard players set #mh le.bd 0"
  fi
  if python3 -c "import json,sys; sys.exit(0 if json.load(open('server/build/walk/$n.json')).get('jumps') else 1)"; then walk $n --jump; else walk $n; fi
  [ "$n" = b_cellar_b ] && R "forceload remove -262 -312 -228 -290"
done
R "difficulty ${DIFF:-easy}"; R "gamemode survival Cam2"
