# generated (tools/build/hunt_dp.py): as a monster hurt this tick (#d = the loss x10): p % more of it
$scoreboard players set #p le.hun $(p)
scoreboard players operation #x le.hun = #d le.ct
scoreboard players operation #x le.hun *= #p le.hun
scoreboard players operation #x le.hun /= #100 le.hun
scoreboard players operation #h le.ct -= #x le.hun
execute if score #h le.ct matches ..9 run scoreboard players set #h le.ct 10
execute store result entity @s Health float 0.1 run scoreboard players get #h le.ct
scoreboard players operation @s le.chp = #h le.ct
