# T-051, T-057: every 5 ticks as a player whose feet are in powder snow (the ridge of the Tower of Thorns, Р3): vanilla lets nobody out of a pit 2 deep without
# leather boots, so after 2 s of floundering he steps over its edge by himself
tag @s add le.thsnow
scoreboard players add @s le.thsn 1
execute if score @s le.thsn matches 8 run attribute @s minecraft:step_height modifier add last_ember:deep_snow 1.5 add_value
schedule function last_ember:snow/watch 5t replace
