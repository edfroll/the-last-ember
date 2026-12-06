# generated: a player crouches at the fork of r1_womb: if he follows no branch, he takes the first free one
execute if score #r1_womb_oa le.ct = @s le.cpn run return 0
execute if score #r1_womb_ob le.ct = @s le.cpn run return 0
execute if score #r1_womb_da le.ct matches 0 if score #r1_womb_oa le.ct matches 0 run return run function last_ember:contract/gen/own_r1_womb_a
execute if score #r1_womb_db le.ct matches 0 if score #r1_womb_ob le.ct matches 0 run return run function last_ember:contract/gen/own_r1_womb_b
