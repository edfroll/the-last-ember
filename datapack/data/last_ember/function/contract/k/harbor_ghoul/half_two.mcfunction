# generated (tools/build/hunt_dp.py): at the nearest player: beside him on the boards, or in the water of its lair
scoreboard players set #near le.hun 0
scoreboard players set #wet le.ct 0
$execute as @p run function last_ember:contract/m/near {id:"$(id)",kind:"harbor_ghoul_w"}
$execute if score #near le.hun matches 0 positioned -1275.5 61 152.5 run function last_ember:contract/k/harbor_ghoul_w/brood {id:"$(id)"}
scoreboard players set #near le.hun 0
scoreboard players set #wet le.ct 0
$execute as @p run function last_ember:contract/m/near {id:"$(id)",kind:"harbor_ghoul_w"}
$execute if score #near le.hun matches 0 positioned -1266.5 61 152.5 run function last_ember:contract/k/harbor_ghoul_w/brood {id:"$(id)"}
