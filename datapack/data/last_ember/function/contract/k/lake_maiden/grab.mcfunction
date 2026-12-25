# generated (tools/build/hunt_dp.py): a blow out of the dark, then back into the water for 6 s (3 from half health)
tag @a remove le.hms
tag @a[tag=le.htm] add le.hms
function last_ember:contract/k/lake_maiden/strike
scoreboard players set @s le.lcd 30
execute if score #m_vis le.hun matches 1.. run return run scoreboard players set @s le.lcd 40
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #m_ret le.hun 120
execute if score #r2_maiden_hf le.ct matches 1 run scoreboard players set #m_ret le.hun 60
