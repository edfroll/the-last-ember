#!/usr/bin/env bash
# T-050: the walk bot along the three trails of the contracts of R2 to the lairs and back (no jumps); the contracts are taken, so every prop
# of the trails stands there (displays: nothing may stop him); peaceful: no husks. Routes: tools/build/hunt_routes.py.
# Usage: tools/build/hunt_walk.sh [filter]     (server + client Cam) -> server/build/walk/hunt_walk.log
set -uo pipefail
cd "$(dirname "$0")/../.."
R() { tools/server.sh rcon "$1" >/dev/null; }
R "save-all flush"; python3 tools/build/hunt_routes.py || exit 1
R "difficulty peaceful"; R "time set noon"; R "gamemode spectator Cam2"; R "function last_ember:black_water/gen/lever"
for i in r2_ghoul r2_centipede r2_maiden; do R "function last_ember:contract/reset {id:\"$i\"}"; R "function last_ember:contract/give {id:\"$i\"}"; done
mkdir -p server/build/walk; LOG=server/build/walk/hunt_walk.log; : > "$LOG"
for n in hn_ghoul hn_ghoul_b hn_cent hn_cent_b hn_maiden hn_maiden_b; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player Cam --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
for i in r2_ghoul r2_centipede r2_maiden; do R "function last_ember:contract/reset {id:\"$i\"}"; done
R "difficulty easy"
