#!/usr/bin/env bash
# T-048: the Secret Tunnel (Р2) onto the world (server STOPPED; a section of tools/build/r2_places.sh; the place `tunnel` of the
# world cache). The box = BOXES of tools/build/tunnel_plan.py; only blocks are written, no terrain grid.
set -euo pipefail
cd "$(dirname "$0")/../.."
O=server/build/r2
scan() {
  tools/terrain.sh scan -926 14 -894 142 "$O/tunnel_$1.bin" | grep -v JAVA_TOOL
  tools/terrain.sh scan -952 138 -902 190 "$O/tunnel_bed_$1.bin" | grep -v JAVA_TOOL
}
scan pre
python3 tools/build/tunnel_build.py
for g in gen_zones gen_seer; do python3 tools/$g.py >/dev/null; done      # the fire zones of the staves read zones.txt
python3 tools/build/validate.py $O/tunnel.txt | tail -1
tools/blockwriter.sh apply $O/tunnel.txt | grep -v JAVA_TOOL | tail -1
scan post
python3 tools/build/tunnel_check.py
