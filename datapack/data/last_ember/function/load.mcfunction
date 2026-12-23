# Runs on world load / reload.
scoreboard objectives add le.init dummy
scoreboard players set #loaded le.init 1
# T-001b: no wandering traders
gamerule spawn_wandering_traders false
# T-036: no vanilla patrols and raids (the band of One-Hand is ours)
gamerule spawn_patrols false
gamerule raids false
# T-001b: metal-gear drop control for natural mobs
schedule function last_ember:mob_eq/scan 10t replace
# T-004: global protection rules (see docs/reports/T-004-report.md for side effects)
gamerule mob_griefing false
gamerule fire_spread_radius_around_player 0
gamerule projectiles_can_break_blocks false
# T-004: adventure zones
scoreboard objectives add le.z dummy
scoreboard players set #5 le.z 5
scoreboard players set #20 le.z 20
function last_ember:zones/setup
# T-005: bonfires and the Ember
function last_ember:bonfire/setup
# T-006: safe biomes sweep (T-023: + the faded versions of the chapters)
function last_ember:biomes/setup
schedule function last_ember:biomes/safe_sweep 20t replace
# T-007: death, ash trails, urns
function last_ember:death/setup
function last_ember:refuge/gen/markers
# T-009: races, classes, Hall of Awakening
function last_ember:char/setup
# T-013: altars of the chapters, keys, properties of the Ember
function last_ember:altar/setup
# T-014: elite mobs
function last_ember:elite/setup
# T-015: insomnia, hallucinations, sleep
function last_ember:halluc/setup
# T-016: traps
function last_ember:trap/setup
# T-016: statues
function last_ember:statue/setup
# T-017: traders
function last_ember:trader/setup
# T-018: the monster lab, wounds
function last_ember:lab/setup
# T-019: treasuries (the layout of the main items at the first start)
function last_ember:vault/setup
# T-020: contracts on monsters
function last_ember:contract/setup
# T-021: region borders, chapter gates, shortcuts
function last_ember:gate/setup
# T-023: the Circle of the Weepers (Altar I)
function last_ember:weepers/setup
# T-024: the Enchanted Maze
function last_ember:maze/setup
# T-025: the Garden of Silence, the Creaking armour
function last_ember:garden/setup
function last_ember:fens/setup
# T-027: the Cemetery of the Fallen Knights and the Keeper's Lodge
function last_ember:cemetery/setup
# T-028: the approaches to the Enchanted Castle (the colossi, the stair, the bridge)
function last_ember:give/setup
function last_ember:castle/setup
# T-030: the Mushroom Grove of the Advisor
function last_ember:grove/setup
function last_ember:heather/setup
# T-032: the Spider Thicket
function last_ember:spiders/setup
function last_ember:mines/setup
# T-034: the owners of the treasuries of R1
function last_ember:treasury/setup
function last_ember:path_traps/setup
# T-035: the swords of the fallen Bearers of R1, the Burnt Watchtower (notes, the echo of voices)
function last_ember:swords/setup
# T-036: the roving band of One-Hand, the Mill
function last_ember:bands/setup
# T-038: the Hollow Oak of the junk dealer
function last_ember:junk/setup
# T-042: "a living player is in Р2" (#r2 le.reg), the holy water, the Pass and the Healing Vale
function last_ember:region/r2_setup
function last_ember:holy/setup
function last_ember:valley/setup
# T-044: the Eagle's Eyrie and the silverfish mine
function last_ember:eyrie/setup
# T-043: the Poison Caves and the Black Lake
function last_ember:black_water/setup
# T-045: the Rotting Harbor
function last_ember:harbor/setup
# T-046: the Chalice of Two Waters (Altar II)
function last_ember:chalice/setup
