# every 10 ticks while a player is in Р2 (mob_eq/scan), in the overworld
# T-044: at most 12 silverfish in the mine under the gorge
function last_ember:eyrie/gen/scan
# T-043: at most 12 monsters in the Poison Caves (new ones beyond are removed)
function last_ember:black_water/gen/cap
# T-045: at most 15 drowned in the Rotting Harbor, no new ones while the lighthouse burns
function last_ember:harbor/gen/scan
# T-051: at most 8 monsters in the Tower of Thorns
function last_ember:thorns/gen/scan
