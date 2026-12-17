# generated: every tick: the traps that are running
execute if score #fens_ambush_st le.tr matches 1 run function last_ember:trap/gen/tk_fens_ambush
execute if score #cem_pit_15_st le.tr matches 1..3 run function last_ember:trap/gen/tk_cem_pit_15
execute if score #cem_pit_16_st le.tr matches 1..3 run function last_ember:trap/gen/tk_cem_pit_16
execute if score #cem_arrows_st le.tr matches 1 run function last_ember:trap/gen/tk_cem_arrows
execute if score #cem_plate_1_st le.tr matches 1 run function last_ember:trap/gen/tk_cem_plate_1
execute if score #cem_plate_2_st le.tr matches 1 run function last_ember:trap/gen/tk_cem_plate_2
execute if score #cem_plate_3_st le.tr matches 1 run function last_ember:trap/gen/tk_cem_plate_3
execute if score #cem_plate_4_st le.tr matches 1 run function last_ember:trap/gen/tk_cem_plate_4
execute if score #castle_arrows_st le.tr matches 1 run function last_ember:trap/gen/tk_castle_arrows
execute if score #castle_plate_st le.tr matches 1 run function last_ember:trap/gen/tk_castle_plate
