#!/usr/bin/env bash
# T-054: the walk bot over every trail of the frame of Р3 there and back (no jumps), after tools/build/r3_routes.py; a failed route once more.
# The region is shut: the bot is put in by a teleport. PLAYER=Cam2 tools/build/r3_walk.sh ... : a second bot at the same time.
# Usage: tools/build/r3_walk.sh [filter]    summary -> server/build/walk/r3_walk_<player>.log
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG="server/build/walk/r3_walk_$P.log"; : > "$LOG"
DIFF=$(tools/server.sh rcon difficulty | awk '{print tolower($NF)}'); tools/server.sh rcon "difficulty peaceful" >/dev/null
for f in server/build/walk/r3_*.json; do
  n=$(basename "$f" .json); [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "$f" --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -n "${KEEP:-}" ] || tools/server.sh rcon "difficulty ${DIFF:-normal}" >/dev/null
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
