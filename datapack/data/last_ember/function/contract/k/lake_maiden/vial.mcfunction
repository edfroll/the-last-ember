# generated (tools/build/hunt_dp.py): black_water/vial: a holy vial fell into the lake: for 20 s she is seen without light, does not dive, is hurt 1.5 times
execute unless score #r2_maiden_m le.ct matches 1 run return 0
execute store result score #m_vial le.hun run time query gametime
scoreboard players add #m_vial le.hun 400
