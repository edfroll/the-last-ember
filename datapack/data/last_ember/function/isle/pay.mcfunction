# T-047: as/at a player of the fight that killed him: 2 trophies of the Ring Mountains (no free slot: at the feet)
tag @s remove le.isp
scoreboard players set @s le.isf -1
scoreboard players add #paid le.is 1
function last_ember:give/loot {table:"last_ember:contract/trophy_r2",need:1}
function last_ember:give/loot {table:"last_ember:contract/trophy_r2",need:1}
