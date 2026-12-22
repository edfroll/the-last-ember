# T-042: as a player: the Keeper's menu, or his window after the fade
execute if score #faded le.vl matches 1 run scoreboard players set @s le.kwin 4
execute if score #faded le.vl matches 1 run return run dialog show @s last_ember:valley/faded
scoreboard players set @s le.kwin 3
dialog show @s last_ember:valley/menu
