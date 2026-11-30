#!/usr/bin/env bash
# T-035: the walk bot to the Sword in the Poplars and up the Burnt Watchtower (routes from tools/build/landmarks_routes.py): l_poplar /
# l_poplar_b (the trail -> the glade over the natural ground, --jump: the bot jumps where it is stuck, the count reported), l_watch /
# l_watch_b (the trail to the mouth of the Dragon Ridge -> the foot of the serpentine, natural ground, --jump), l_watch_up / l_watch_down
# (the serpentine, the stair, the platform: no jumps). Peaceful, --clear. Needs the server and the dev client Cam. Optional filter: a part
# of the route name. Summary -> server/build/walk/landmarks_walk.log.
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1" >/dev/null; }
LOG=server/build/walk/landmarks_walk.log; : > "$LOG"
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
for n in l_poplar l_poplar_b l_watch l_watch_up l_watch_down l_watch_b; do
  [ -n "${1:-}" ] && [[ "$n" != *$1* ]] && continue
  case "$n" in
    l_poplar*|l_watch|l_watch_b) walk $n --jump ;;
    *) walk $n ;;
  esac
done
R "difficulty ${DIFF:-easy}"; R "gamemode survival Cam2"
