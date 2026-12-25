# generated: every second, every contract
scoreboard players set #active le.ct 0
execute if score #r1_wolf_s le.ct matches 0 if score #open_r1 le.gate matches 1 run function last_ember:contract/gen/reveal_r1_wolf
execute if score #r1_wolf_s le.ct matches 2..4 run scoreboard players add #active le.ct 1
execute if score #r1_wolf_s le.ct matches 2..4 run function last_ember:contract/gen/sec_r1_wolf
execute if score #r1_leshy_s le.ct matches 0 if score #open_r1 le.gate matches 1 run function last_ember:contract/gen/reveal_r1_leshy
execute if score #r1_leshy_s le.ct matches 2..4 run scoreboard players add #active le.ct 1
execute if score #r1_leshy_s le.ct matches 2..4 run function last_ember:contract/gen/sec_r1_leshy
execute if score #r1_womb_s le.ct matches 0 if score #open_r1 le.gate matches 1 run function last_ember:contract/gen/reveal_r1_womb
execute if score #r1_womb_s le.ct matches 2..4 run scoreboard players add #active le.ct 1
execute if score #r1_womb_s le.ct matches 2..4 run function last_ember:contract/gen/sec_r1_womb
execute if score #r2_ghoul_s le.ct matches 0 if score #open_r2 le.gate matches 1 run function last_ember:contract/gen/reveal_r2_ghoul
execute if score #r2_ghoul_s le.ct matches 2..4 run scoreboard players add #active le.ct 1
execute if score #r2_ghoul_s le.ct matches 2..4 run function last_ember:contract/gen/sec_r2_ghoul
execute if score #r2_centipede_s le.ct matches 0 if score #open_r2 le.gate matches 1 run function last_ember:contract/gen/reveal_r2_centipede
execute if score #r2_centipede_s le.ct matches 2..4 run scoreboard players add #active le.ct 1
execute if score #r2_centipede_s le.ct matches 2..4 run function last_ember:contract/gen/sec_r2_centipede
execute if score #r2_maiden_s le.ct matches 0 if score #open_r2 le.gate matches 1 run function last_ember:contract/gen/reveal_r2_maiden
execute if score #r2_maiden_s le.ct matches 2..4 run scoreboard players add #active le.ct 1
execute if score #r2_maiden_s le.ct matches 2..4 run function last_ember:contract/gen/sec_r2_maiden
function last_ember:contract/gen/ichk_r1_ring
function last_ember:contract/gen/ichk_r1_remains
function last_ember:contract/gen/ichk_r2_ribbon
