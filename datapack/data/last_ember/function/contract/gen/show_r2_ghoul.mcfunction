# generated: as the player who clicked the slot of r2_ghoul
execute if score #r2_ghoul_s le.ct matches 1 run scoreboard players enable @s le.ctake
execute if score #r2_ghoul_s le.ct matches 1 run return run dialog show @s last_ember:contract/r2_ghoul
dialog show @s last_ember:contract/r2_ghoul_taken
