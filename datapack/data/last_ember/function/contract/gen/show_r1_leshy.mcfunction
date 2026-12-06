# generated: as the player who clicked the slot of r1_leshy
execute if score #r1_leshy_s le.ct matches 1 run scoreboard players enable @s le.ctake
execute if score #r1_leshy_s le.ct matches 1 run return run dialog show @s last_ember:contract/r1_leshy
dialog show @s last_ember:contract/r1_leshy_taken
