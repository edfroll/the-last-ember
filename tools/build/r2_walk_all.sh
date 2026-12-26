#!/usr/bin/env bash
# T-053: every walk of Р2 on one world, in a row, two bots at once where the switches allow it. Routes: --routes writes them anew first
# (every fire built, save-all flush). A route that fails twice stays a PROBLEM.
#   lanes 1 (Cam, Cam2)  the trails of the frame, then the places: peaceful, traps, wind and grates off, both gates open
#   lanes 2              thorns (Cam), ebb (Cam2)
#   alone                hunt, wayside (Cam; the traps of the roads are on there, the edge must not fire them)
# Usage: tools/build/r2_walk_all.sh [--routes] [1|2|3]    summary -> server/build/walk/all_<lane>.log, printed at the end
set -uo pipefail
cd "$(dirname "$0")/../.."
D=server/build/walk; mkdir -p $D; R() { python3 tools/rcon.py "$1" >/dev/null; }
# the hall of the Ebb is full of water on a peaceful world: dry for its route. A fire is built when its chunk is first loaded: its stela stands in the way of a route written before that (p_halls_b, T-053): all of them first
fires() { grep -E '^[0-9]+ +r2_' bonfires/bonfires.txt | awk '{print $4, $6}'; }
if [ "${1:-}" = --routes ]; then shift; R "difficulty easy"; R "function last_ember:treasury/gen/tide/reset"; R "forceload add -1235 -160 -1208 -141"; fires | while read -r x z; do R "forceload add $x $z"; done; sleep 12; fires | while read -r x z; do R "forceload remove $x $z"; done; R "save-all flush"; sleep 3; R "forceload remove -1235 -160 -1208 -141"; for f in r1 r2 valley black_water eyrie harbor chalice watch isle passes ebb hunt thorns wayside; do python3 tools/build/${f}_routes.py >/dev/null || { echo "routes: $f"; exit 1; }; done; fi
lane() { local P=$1 L=$2; shift 2; : > "$D/all_$L.log"; for s in "$@"; do BOTH=1 PLAYER=$P KEEP=1 tools/build/${s%%:*}_walk.sh "${s#*:}" >> "$D/all_$L.log" 2>&1; done; }
if [ "${1:-1}" = 1 ]; then
  for p in Cam Cam2; do R "gamemode survival $p"; R "effect give $p minecraft:resistance infinite 4 true"; done
  R 'function last_ember:gate/open {id:"west_pass"}'; R 'function last_ember:gate/open {id:"watch_gates"}'; R "difficulty peaceful"; R "time set noon"; R "scoreboard players set #path_off le.tr 1"
  R "scoreboard players set #wind_off le.ey 1"; R "scoreboard players set #grate le.ey 1"; R "function last_ember:black_water/gen/lever"
  R "gamemode spectator Cam"; R "tp Cam -959.5 74 -411.5"; sleep 5; R "fill -960 73 -415 -959 74 -415 air"; R "gamemode survival Cam"
  lane Cam a 'r2:r2_(12|16|from|to)' 'valley:^y_' 'harbor:^hb' 'isle:^is' &
  lane Cam2 b 'r2:r2_(13|2|h)' 'black_water:^p_' 'eyrie:^e_' 'chalice:^ch' 'watch:^wt' 'passes:^ps' &
  wait
  R "gamemode spectator Cam"; R "tp Cam -959.5 74 -411.5"; sleep 5; R "fill -960 73 -415 -959 73 -415 minecraft:infested_stone"; R "gamemode survival Cam"
  R "scoreboard players set #wind_off le.ey 0"; R "scoreboard players set #grate le.ey 0"; R "scoreboard players set #path_off le.tr 0"; R 'function last_ember:gate/close {id:"watch_gates"}'; R 'function last_ember:gate/close {id:"west_pass"}'
fi
if [ "${1:-2}" = 2 ]; then
  R "gamemode survival Cam2"; R "time set noon"; R "function last_ember:ebb/reset"; lane Cam2 d ebb: & tools/build/thorns_walk.sh > $D/all_c.log 2>&1; wait
  R "function last_ember:treasury/setup"; R "function last_ember:treasury/gen/tide/reset"
fi
if [ "${1:-3}" = 3 ]; then tools/build/hunt_walk.sh > $D/all_e.log 2>&1; tools/build/wayside_walk.sh > $D/all_f.log 2>&1; fi
R "effect clear @a"; R "difficulty normal"; R "gamemode survival Cam2"
grep -h '::' $D/all_[a-f].log | awk -F' ::' '{split($1,a," "); if ($1 ~ /RETRY/) t[a[1]]=1; r[a[1]]=$0} END{for(k in r){n++; if (r[k] ~ /PROBLEM|FIRED/){b++; print r[k]} if (t[k]) s=s" "k} print n" routes, problems "b+0", second try:"s}'
