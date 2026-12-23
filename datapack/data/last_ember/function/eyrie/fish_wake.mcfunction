# T-044: at the block of the silverfish that was hit: up to 3 random infested blocks within 5 (2 up or down) that touch air become plain and
# let out a silverfish each (vanilla does not wake them with mob_griefing false)
scoreboard players operation #fc le.ey = #gt le.e
scoreboard players add #fc le.ey 40
scoreboard players set #left le.ey 3
scoreboard players set #tries le.ey 90
function last_ember:eyrie/fish_roll
