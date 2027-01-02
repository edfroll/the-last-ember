#!/usr/bin/env bash
# T-057: the walk bot over the living White Silence (routes of tools/build/silence_routes.py): to every camp, sword and note from its nearest bonfire and
# back, over the Field and back; the bot jumps where a step is a whole block. The cold is off (#cold_off le.reg 1). Out of every polynya: test_silence.py climb.
# A failed route once more. PLAYER=Cam2: a second bot at the same time. Usage: tools/build/silence_walk.sh [filter]    -> server/build/walk/silence_walk_<player>.log
set -uo pipefail
cd "$(dirname "$0")/../.."
P="${PLAYER:-Cam}"; LOG="server/build/walk/silence_walk_$P.log"; : > "$LOG"; R() { tools/server.sh rcon "$1" >/dev/null; }
R "scoreboard players set #cold_off le.reg 1"; R "difficulty peaceful"; R "time set noon"; R "weather clear"; R "gamemode survival $P"; R "effect give $P minecraft:resistance infinite 4 true"
for f in server/build/walk/z_*.json; do
  n=$(basename "$f" .json); [ -n "${1:-}" ] && [[ ! "$n" =~ $1 ]] && continue
  for try in "" " RETRY"; do
    out=$(python3 tools/walkbot.py "$f" --jump --clear --player "$P" --out "server/build/walk/$n" 2>&1 | grep -E "PROBLEM|END|jump")
    echo "$n$try :: $(echo "$out" | tr '\n' ' ')" | tee -a "$LOG"
    echo "$out" | grep -q PROBLEM || break
  done
done
[ -n "${KEEP:-}" ] || { R "difficulty normal"; R "scoreboard players set #cold_off le.reg 0"; }
echo "$(grep -c '::' "$LOG") runs, problems left: $(awk -F' ::' '{split($1,a," "); r[a[1]]=$0} END{n=0; for(k in r) if (r[k] ~ /PROBLEM/) n++; print n}' "$LOG")"
