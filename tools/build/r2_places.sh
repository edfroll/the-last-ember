#!/usr/bin/env bash
# T-042: the places of Р2 onto the world (server STOPPED), after tools/build/r2_apply.sh: one section per place, in this order. A new place =
# a comment `# T-0NN: ...` and the line of its step script tools/build/<place>_step.sh: the world cache takes its name from there
# (python3 tools/world_cache.py redo <place>); `redo r2` runs all of them again. A step scans its own boxes into
# server/build/r2/<name>_pre.bin (several small boxes, not one over the whole region) and keeps the first scan as <name>_before.npz.
set -euo pipefail
cd "$(dirname "$0")/../.."
# T-042: the Pass and the Healing Vale (the outpost, the two rockfall stretches, the sword on the saddle; the meadows, the lake floor, the
# brooks, the sanctuary; the ragged edge of the forest at the border of the Ring Mountain)
tools/build/valley_step.sh
# T-044: the Eagle's Eyrie (the bridge, the fortress, the spring) and the silverfish mine
tools/build/eyrie_step.sh
# T-043: the Poison Caves and the Black Lake (three storeys of caves, the flooded passage, the cave of the lake with the hidden bridge, the
# dry stairs; at the surface only the two doors)
tools/build/black_water_step.sh
# T-045: the Rotting Harbor (the town, the quay, the anchor, the lighthouse, the grotto, the colossus)
tools/build/harbor_step.sh
# T-046: the Chalice of Two Waters (Altar II: the platform in the mountain, the two channels, the stair in the rock)
tools/build/chalice_step.sh
# T-046: the Northern Gate of the Watch (the gate to Р3, the square with the bonfire 22)
tools/build/watch_step.sh
# T-047: the Isle of Mists and the Sunken Temple (the dock, the trail, the chapel, the well, the passage, the temple under the sea)
tools/build/isle_step.sh
# T-048: the Secret Tunnel (the way under the mountain from the bonfire 16 to the shortcut door, the river, the dry bed)
tools/build/tunnel_step.sh
# T-048: the Dangerous Climb (the ledges and ladders on the west, the bonfire 19, the way down into the vale)
tools/build/climb_step.sh
# T-048: the Ice Grotto of the Witch (the trail of the ridge, the hall in the peak, the treasury r2_ice)
tools/build/ice_step.sh
# T-049: the band of the Ebb (three camps in two states, five traces, the footpath, the steps to camp 2)
tools/build/ebb_step.sh
# T-049: the Sea Cave of the Ebb (the channel, the hall with the low floor, the gallery, the stone hook on the cliff)
tools/build/tide_step.sh
# T-049: the Black Carrack on the bottom of the sea
tools/build/carrack_step.sh
# T-051: the Tower of Thorns (the trail over the ridge from the bonfire 19, the plinth, the tower of six tiers)
tools/build/thorns_step.sh
# T-052: the traps and the lairs on the roads (two lairs, the niche in the gorge, the wolf pit, the deserted camp)
tools/build/wayside_step.sh
tools/biomepaint.sh | grep -v JAVA_TOOL | sed -n 1p
tools/borders.sh apply | grep -v JAVA_TOOL | tail -3
tools/server.sh sync
