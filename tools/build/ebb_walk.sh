#!/usr/bin/env bash
# T-049: the walk bot to the places of the band of the Ebb and in its cave, there and back. No jumps: eb_trail (the trail of T-041 -> the
# footpath -> camp 1), eb_camp2, eb_camp3, tc_hall (the pier - the low floor - the walkways - the gallery). With jumps, where the ground of
# nature steps: eb_trace1..5. The band is sent away (#done) for the run, for the hall the Widow is put away.
# Usage: tools/build/ebb_walk.sh [filter]     (server + client Cam) -> server/build/walk/ebb_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/ebb_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
mkdir -p server/build/walk; P="${PLAYER:-Cam}"; LOG=server/build/walk/ebb_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then python3 tools/build/ebb_routes.py; R "difficulty peaceful"; R "time set noon"; R "function last_ember:ebb/reset"; fi
for n in ${ROUTES:-eb_trail eb_trail_b eb_camp2 eb_camp2_b eb_camp3 eb_camp3_b eb_trace1 eb_trace1_b eb_trace2 eb_trace2_b eb_trace3 eb_trace3_b eb_trace4 eb_trace4_b eb_trace5 eb_trace5_b tc_hall tc_hall_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  J=""; [[ "$n" == eb_trace* ]] && J="--jump"
  if [[ "$n" == tc_* ]]; then R "schedule clear last_ember:treasury/second"; R "schedule clear last_ember:treasury/loop"; R "difficulty easy"; R "forceload add -1230 -156 -1210 -145"; sleep 2; R "function last_ember:treasury/gen/tide/clear"; R "function last_ember:treasury/gen/tide/dry"; R "forceload remove -1230 -156 -1210 -145"; fi      # nobody in the cave, its low floor dry (the bot may still be far: load it first)
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear $J --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -z "${KEEP:-}" ] && { R "difficulty easy"; R "function last_ember:treasury/setup"; R "function last_ember:treasury/gen/tide/reset"; }
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
