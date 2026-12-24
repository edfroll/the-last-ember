# generated: as a player reading the clues of r2_ghoul: the brood comes from behind (cooldown 20 s, at most 4 alive)
scoreboard players set #r2_ghoul_g le.ct 20
execute store result score #brood le.ct if entity @e[tag=le.brood_r2_ghoul]
execute if score #brood le.ct matches 4.. run return 0
scoreboard players set #wet le.ct 0
function last_ember:contract/m/near {id:"r2_ghoul",kind:"harbor_ghoul"}
function last_ember:contract/m/near {id:"r2_ghoul",kind:"harbor_ghoul"}
