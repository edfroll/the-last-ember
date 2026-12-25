# generated (tools/build/hunt_dp.py): the holy vial works: hurt 1.5 times (never below the floor of the ritual)
function last_ember:contract/m/more {p:50}
execute if score #r2_maiden_rs le.ct matches 1.. if score #h le.ct matches ..5160 run scoreboard players set #h le.ct 5160
execute store result entity @s Health float 0.1 run scoreboard players get #h le.ct
scoreboard players operation @s le.chp = #h le.ct
