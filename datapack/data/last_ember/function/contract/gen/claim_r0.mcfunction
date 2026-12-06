# generated: as a player at the board r0: every reward owed to him here
execute if score #r1_wolf_s le.ct matches 5 if entity @s[tag=le.cp_r1_wolf,tag=!le.cr_r1_wolf] run function last_ember:contract/gen/reward_r1_wolf
execute if score #r1_leshy_s le.ct matches 5 if entity @s[tag=le.cp_r1_leshy,tag=!le.cr_r1_leshy] run function last_ember:contract/gen/reward_r1_leshy
execute if score #r1_womb_s le.ct matches 5 if entity @s[tag=le.cp_r1_womb,tag=!le.cr_r1_womb] run function last_ember:contract/gen/reward_r1_womb
