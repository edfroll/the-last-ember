#!/usr/bin/env bash
# T-045: the walk bot over the Rotting Harbor, no jumps, there and back: hb_in (road - quay - bonfire 17 - chapel), hb_cape (17 - lighthouse
# top), hb_pier, hb_ware (warehouses, office), hb_alley, hb_alley2, hb_h1..h11 (every house one may enter), and the trails of T-041 at the
# road's end (16 -> harbor, harbor -> climb).
# Usage: tools/build/harbor_walk.sh [filter]     (server + client Cam) -> server/build/walk/harbor_walk_<player>.log
# PLAYER=Cam2 KEEP=1 tools/build/harbor_walk.sh <filter>: a second bot at the same time (KEEP: the switches stay as they are)
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG=server/build/walk/harbor_walk_$P.log; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
if [ -z "${KEEP:-}" ]; then
  python3 tools/build/r2_routes.py >/dev/null; python3 tools/build/harbor_routes.py
  R "difficulty peaceful"; R "time set noon"
fi
H=""; for i in 1 2 3 4 5 6 7 8 9 10 11; do H="$H hb_h$i hb_h${i}_b"; done
for n in ${ROUTES:-r2_16_harbor r2_16_harbor_b hb_in hb_in_b hb_cape hb_cape_b hb_pier hb_pier_b hb_ware hb_ware_b hb_alley hb_alley_b hb_alley2 hb_alley2_b $H r2_harbor_climb r2_harbor_climb_b}; do
  [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  [ -f "server/build/walk/$n.json" ] || { echo "$n :: PROBLEM no such route" | tee -a "$LOG"; continue; }
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "server/build/walk/$n.json" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -z "${KEEP:-}" ] && R "difficulty easy"
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
