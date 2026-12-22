# T-042: advancement reward: a player right-clicked the Keeper of the font: the first talk of this player, then the menu
advancement revoke @s only last_ember:valley/talk
scoreboard players enable @s le.ktrig
execute if score @s le.kmet = #met le.vl run return run function last_ember:valley/menu
scoreboard players operation @s le.kmet = #met le.vl
execute if score #faded le.vl matches 1 run return run function last_ember:valley/menu
execute if entity @s[tag=le.race.ashborn] run scoreboard players set @s le.kwin 2
execute if entity @s[tag=le.race.ashborn] run return run dialog show @s last_ember:valley/first_ash
scoreboard players set @s le.kwin 1
dialog show @s last_ember:valley/first
