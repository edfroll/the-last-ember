#!/usr/bin/env bash
# T-056: the walk bot over the Gates of the Wall, one after the other, the cage rides by itself (the crank is turned by its function): wl_yard (the yard -
# the cage), the ride up, wl_high (out of the cage to the balcony and the shut gate), the cage called down, wl_low (the same round while the cage is below),
# chapter II: the gate opens, wl_down (the gate - the crest - eight ladders - bonfire 24), wl_t1..4 (the towers of the crest).
# Usage: tools/build/wall_walk.sh [filter]     (server + client Cam) -> server/build/walk/wall_walk_<player>.log
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/wall_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
python3 tools/build/wall_routes.py; R "difficulty peaceful"; R "time set noon"
walk() {
  [ -n "${F:-}" ] && [[ ! "$1" =~ $F ]] && return
  [ -f "server/build/walk/$1.json" ] || { echo "$1 :: PROBLEM no such route" | tee -a "$LOG"; return; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$1.json" --clear --player "$P" --out "server/build/walk/$1" 2>&1 | grep -E "PROBLEM|END")
    echo "$1$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
}
state() { R "scoreboard players set #lift le.wl 1"; R "scoreboard players set #cage le.wl $1"; R "function last_ember:gate/$2 {id:\"wall_gates\"}"; R "tp $P -559.5 79 -840.5"; sleep 4; [ "$1" = 1 ] && { R "tp $P -559.5 216 -857.5"; sleep 3; }; }
F="${1:-}"
R "function last_ember:wall/reset"; state 0 close; walk wl_yard; walk wl_yard_b
if [ -z "$F" ]; then
  R "gamemode survival $P"; R "tp $P -559.5 79 -862.5"; sleep 1.5; R "execute as $P at @s run function last_ember:wall/start"; sleep 24; y=$(python3 tools/rcon.py "data get entity $P Pos[1]" | grep -oE "[0-9]+\.[0-9]+d" )
  echo "the ride :: $([ "${y%%.*}" = 216 ] && echo "END y $y" || echo "PROBLEM y $y")" | tee -a "$LOG"
fi
state 1 close; walk wl_high; walk wl_high_b
state 0 close; R "tp $P -559.5 216 -857.5"; sleep 3; walk wl_low; walk wl_low_b
state 0 open; R "tp $P -559.5 216 -857.5"; sleep 3; walk wl_down
for k in 1 2 3 4; do walk wl_t$k; walk wl_t${k}_b; done
R "function last_ember:gate/close {id:\"wall_gates\"}"; R "difficulty easy"
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
