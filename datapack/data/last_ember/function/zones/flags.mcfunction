# macro k, as/at a player whose set of zones changed: the tags le.zf.<flag> anew
tag @s remove le.zf.no_spawn
tag @s remove le.zf.no_blink
tag @s remove le.zf.no_fire
tag @s remove le.zf.calm
tag @s remove le.zf.dungeon
tag @s remove le.zf.border
tag @s remove le.zf.no_chorus
$function last_ember:zones/gen/f/$(k)
scoreboard players operation @s le.zsig = #sig le.z
