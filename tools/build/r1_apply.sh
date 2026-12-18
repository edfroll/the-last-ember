#!/usr/bin/env bash
# T-022: the R1 frame onto the world (server STOPPED). Needs server/build/r1/nat.bin and base.bin (tools/build/rebuild.sh makes them
# on a fresh world and they are kept: a re-run gives the same result). Writes only the frame's own columns and blocks: the places of
# locations (tools/build/r1_plots.txt) are never touched, so locations built later stay.
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 tools/build/r1.py
python3 tools/gen_bonfires.py >/dev/null && python3 tools/gen_gates.py >/dev/null && python3 tools/gen_zones.py >/dev/null
tools/terrain.sh apply server/build/r1/terrain.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/r1.txt | tail -1
tools/blockwriter.sh apply server/build/r1/r1.txt | grep -v JAVA_TOOL | tail -1
# T-023: the Circle of the Weepers on its place (only inside it; the statues and the core of the tree are placed by the datapack)
WB="-476 -236 -364 -124"
tools/terrain.sh scan $WB server/build/r1/weepers_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_weepers.py && python3 tools/gen_altars.py >/dev/null && python3 tools/gen_zones.py >/dev/null
tools/terrain.sh apply server/build/r1/weepers_terrain.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/weepers.txt | tail -1
tools/blockwriter.sh apply server/build/r1/weepers.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $WB server/build/r1/weepers_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places weepers
# T-024: the Enchanted Maze with its terrace (only inside its place; movable cells, exit and guard statues are templates of the datapack)
MB="-236 -516 -64 -344"   # the place with its seam margin + 10 around (checked by `places`)
tools/terrain.sh scan $MB server/build/r1/maze_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_maze.py && python3 tools/gen_altars.py >/dev/null && python3 tools/gen_zones.py >/dev/null && python3 tools/gen_biomes.py >/dev/null
tools/terrain.sh apply server/build/r1/maze_terrain.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/maze.txt | tail -1
tools/blockwriter.sh apply server/build/r1/maze.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $MB server/build/r1/maze_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places maze
# T-025: the Garden of Silence (only inside its place: relief, pale oaks, faces, hearts, the orangery, the house, the path, the sensors)
GB="204 -476 456 -224"   # the place with its seam margin + 10 around (checked by `places`)
tools/terrain.sh scan $GB server/build/r1/garden_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_garden.py && python3 tools/gen_altars.py >/dev/null && python3 tools/gen_zones.py >/dev/null
tools/terrain.sh apply server/build/r1/garden_terrain.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/garden.txt | tail -1
tools/blockwriter.sh apply server/build/r1/garden.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $GB server/build/r1/garden_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places garden
# T-026: the Crooked Fens and the Hut of the Three Witches (only inside its place: the bog in the bowl of the plateau, channels, the
# boardwalk, the climb from bonfire 5, the ruins, the hut; witches, heads, the Master of the Causeway and the boats are the datapack's)
FB="-522 208 -238 452"   # the place with its seam margin + 16 around (checked by `places`)
tools/terrain.sh scan $FB server/build/r1/fens_pre.bin | grep -v JAVA_TOOL
python3 tools/build/r1_fens.py && python3 tools/gen_altars.py >/dev/null && python3 tools/gen_zones.py >/dev/null && python3 tools/gen_traps.py >/dev/null && python3 tools/gen_contracts.py >/dev/null
tools/terrain.sh apply server/build/r1/fens_terrain.bin | grep -v JAVA_TOOL
python3 tools/build/validate.py server/build/r1/fens.txt | tail -1
tools/blockwriter.sh apply server/build/r1/fens.txt | grep -v JAVA_TOOL | tail -1
tools/terrain.sh scan $FB server/build/r1/fens_post.bin | grep -v JAVA_TOOL
python3 tools/build/r1_check.py places fens
# T-034: the Grotto of the Jelly (under the north cliff of the bowl of the fens: the grotto with the ledge, the channel from the water of
# the bowl: an open cut into the hill, then the tunnel under the roots; the box of the grotto + 6 filled with rock; scans grotto_pre.bin)
tools/build/grotto_step.sh
# T-027: the Cemetery of the Fallen Knights and the Keeper's Lodge (only inside their places: the floor, the descent from bonfire 2, the
# hill with the three swords, the graves, the barrows, the crypt, the chapel, the trails; the lodge on its terrace with the stream)
tools/build/cemetery_step.sh
# T-028: the approaches to the Enchanted Castle (only inside its place, r 100 + 16: the gorge with the lake, the descent from bonfire 7,
# the causeway, the pier and the colossi, the stair in the rock, the bridgehead, the rift and the bridge, the barbican, the table; scans
# server/build/r1/castle_pre.bin)
tools/build/castle_step.sh
# T-030: the Mushroom Grove of the Advisor (only inside its place, r 45 + 16: the house terrace, the garden by bonfire 10, the path, the
# giant mushrooms, the poplars, the faces; scans server/build/r1/grove_pre.bin)
tools/build/grove_step.sh
# T-031: the Village of Heather and the Dragon Ridge (only inside their places + seams: the bridge from bonfire 9, the street, the
# houses, the church, the mill, the gardens; the spine, the head with the sword, the trail to the mouth; scans heather_pre.bin)
tools/build/heather_step.sh
# T-032: the Spider Thicket (only inside its place + seam: the forest, the canopy, the web, the cocoons, the fallen giant, the nest with
# the drop and the burrow of roots, the trail of the victims, the animal trail from the trail Heather -> Garden; scans spiders_pre.bin)
tools/build/spiders_step.sh
# T-033: the Iron Ore Mines (only inside its place + seam: the yard terrace, the headframe, the office, the approach from the trail refuge
# -> causeway; under the place the adit, the shaft, three horizons, the inclines, the ore, the cave-ins, the big collapse and Bran's
# pocket; the box of the place filled with rock round them; scans mines_pre.bin)
tools/build/mines_step.sh
# T-034: the Ogre's Den (only inside its place + seam: the old oak, the fallen trunk, the mouth of the stair; under the hill north of it
# the stair and the cave with the lair, the box of the cave + 6 filled with rock; on the ground to the trail refuge -> bonfire 2 the chain
# of bones; scans ogre_pre.bin)
tools/build/ogre_step.sh
# T-035: the Sword in the Poplars and the Burnt Watchtower (only inside their places + seams: the glade, the sword with the red poplar
# through its guard, the poplars; the hill on the lake, the serpentine, the burnt tower; the notes and echo points of all four swords are
# datapack entities; scans poplar_sword_pre.bin and watchtower_pre.bin)
tools/build/landmarks_step.sh
# T-036: the band of One-Hand (the camps 1..3, the traces 1..5, the Mill of One-Hand with its ravine, stream, cellar and secret room;
# only inside their places + seams: the search of HQ T-036, 1 may move a camp or a trace off its card's point, bands_plan; scans
# <site>_pre.bin, one per box)
tools/build/bands_step.sh
# T-037: the lairs of the R1 contracts (only inside their places + seams: the wolf's burrow under the oak east of the mill of Heather and
# the hiding place in the miller's house; the glade of the Leshy east of the Grove and its trail of clues; the pool of the womb in the
# Fens with its bank and reeds; scans wolf_pre.bin, leshy_pre.bin, womb_pre.bin)
tools/build/contracts_step.sh
# T-038: the Hollow Oak of the junk dealer (only inside its place + seam: the hollow trunk with the shop and the nest, the roots, the
# boughs, the way in; outside only the pendants on the way from the trail R -> 6, hollow_oak_deco.json; scans hollow_oak_pre.bin)
tools/build/hollow_oak_step.sh
# T-039: the traps and the lairs on the main path of R1 (only inside their six parts: the pits with the cavities under the trails, the
# ways out and the rock round them, the tripwire, the scree, the spore stumps, the wayfarer's chest; scans path_traps_<k>_pre.bin)
tools/build/path_traps_step.sh
tools/biomepaint.sh | grep -v JAVA_TOOL | sed -n 1p      # not head -1: it closed the pipe, SIGPIPE + pipefail stopped the step (exit 141)
tools/borders.sh apply | grep -v JAVA_TOOL | tail -3
tools/server.sh sync
