#!/usr/bin/env bash
# T-022 terrain backend (server STOPPED; world = server/world or LE_WORLD). See tools/seedmap/Terrain.java.
#   tools/terrain.sh scan x1 z1 x2 z2 <out.bin>     ground/top/water per column
#   tools/terrain.sh apply <grid.bin>               rewrite the grid's columns (tools/build/r1.py writes the grid)
#   tools/terrain.sh snow <mask.bin> [seal.txt]     T-054: the northern winter over the columns of the mask
#   tools/terrain.sh look <rays.txt>                T-054: what stands in the way of a look, block by block
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; SRV="$ROOT/server"; WORLD="${LE_WORLD:-$SRV/world}"
. "$ROOT/tools/env.sh"; JAVA_HOME="$(le_java_home)"; export JAVA_HOME
B="$SRV/seedmap-build"; mkdir -p "$B"; INNER="$B/server-inner.jar"
[ -f "$INNER" ] || unzip -p "$SRV/server-26.3.jar" META-INF/versions/26.3/server-26.3.jar > "$INNER"
CP="$INNER:$(find "$SRV/libraries" -name '*.jar' | tr '\n' ':')"
if [ ! -f "$B/Terrain.class" ] || [ "$ROOT/tools/seedmap/Terrain.java" -nt "$B/Terrain.class" ]; then
  "$JAVA_HOME/bin/javac" -cp "$CP" -d "$B" "$ROOT/tools/seedmap/Terrain.java"
fi
# world cache (tools/world_cache.py): the scan before a place's step also keeps that place's chunks as they are now
if [ "${1:-}" = scan ] && [ -n "${LE_SNAPDIR:-}" ] && [[ "${6:-}" == *_pre.bin ]]; then
  python3 "$ROOT/tools/world_cache.py" snap "$WORLD" "$2" "$3" "$4" "$5" "$LE_SNAPDIR/$(basename "$6" _pre.bin)"
fi
cd "$ROOT"; MODE=$1; shift
exec "$JAVA_HOME/bin/java" -Xmx6G -cp "$B:$CP" Terrain "$MODE" "$WORLD" "$@" 2>&1 | grep -v "WARN\|JAVA_TOOL_OPTIONS" | sed "s/^\[[^]]*\] \[[^]]*\]: \[STD[A-Z]*\]: //"
