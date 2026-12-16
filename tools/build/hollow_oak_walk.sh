#!/usr/bin/env bash
# T-038: the walk bot to the Hollow Oak (routes from tools/build/hollow_oak_routes.py): j_way / j_way_b (the trail R -> 6 -> past the
# pendants -> the way in, natural ground, --jump: the bot jumps where it is stuck, the count reported), j_in / j_out (the way in -> the
# counter -> the stair -> the nest and back: no jumps). Peaceful, --clear. Needs the server and the dev client Cam. Optional filter: a part
# of the route name. Summary -> server/build/walk/hollow_oak_walk.log.
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1" >/dev/null; }
LOG=server/build/walk/hollow_oak_walk.log; : > "$LOG"
DIFF=$(tools/server.sh rcon difficulty | awk '{print tolower($NF)}'); R "difficulty peaceful"; R "gamemode spectator Cam2"; R "time set noon"
R "execute as Cam run function last_ember:sleep/set_awake {ticks:0}"
walk() {
  n=$1; shift; out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --out "server/build/walk/$n" "$@" 2>&1 | grep -E "PROBLEM|END|jump")
  echo "$n :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
  if echo "$out" | grep -q PROBLEM; then
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --out "server/build/walk/$n" "$@" 2>&1 | grep -E "PROBLEM|END|jump")
    echo "$n RETRY :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
  fi
}
for n in j_way j_in j_out j_way_b; do
  [ -n "${1:-}" ] && [[ "$n" != *$1* ]] && continue
  case "$n" in
    j_way*) walk $n --jump ;;
    *) walk $n ;;
  esac
done
R "difficulty ${DIFF:-easy}"; R "gamemode survival Cam2"
