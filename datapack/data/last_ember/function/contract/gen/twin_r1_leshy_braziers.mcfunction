# generated: the twin braziers of r1_leshy (every 5 ticks while a player is near)
execute in minecraft:overworld if score #r1_leshy_braziers_ta le.ct matches 0 if block -302 90 -25 minecraft:campfire[lit=true] run scoreboard players operation #r1_leshy_braziers_ta le.ct = #gt le.ct
execute in minecraft:overworld if score #r1_leshy_braziers_tb le.ct matches 0 if block -303 90 -8 minecraft:campfire[lit=true] run scoreboard players operation #r1_leshy_braziers_tb le.ct = #gt le.ct
execute if score #r1_leshy_braziers_ta le.ct matches 1.. if score #r1_leshy_braziers_tb le.ct matches 1.. run return run function last_ember:contract/gen/twin_ok_r1_leshy_braziers
scoreboard players operation #dt le.ct = #gt le.ct
scoreboard players operation #dt le.ct -= #r1_leshy_braziers_ta le.ct
execute if score #r1_leshy_braziers_ta le.ct matches 1.. if score #dt le.ct matches 21.. run function last_ember:contract/gen/twin_off_r1_leshy_braziers_a
scoreboard players operation #dt le.ct = #gt le.ct
scoreboard players operation #dt le.ct -= #r1_leshy_braziers_tb le.ct
execute if score #r1_leshy_braziers_tb le.ct matches 1.. if score #dt le.ct matches 21.. run function last_ember:contract/gen/twin_off_r1_leshy_braziers_b
