# generated: every second: r2_ribbon in play
data modify storage last_ember:contracts tmp set value {key:"r2_ribbon"}
data modify storage last_ember:contracts tmp.gen set from storage last_ember:contracts gen.r2_ribbon
execute if score #i_r2_ribbon le.ct matches 1..2 run function last_ember:fens/invalid with storage last_ember:contracts tmp
execute if score #i_r2_ribbon le.ct matches 1 run function last_ember:fens/count with storage last_ember:contracts tmp
execute if score #i_r2_ribbon le.ct matches 1 if score #c le.fn matches 0 run function last_ember:contract/gen/ilost_r2_ribbon
execute positioned -942 54 -193 if entity @a[distance=..48] if loaded -942 54 -193 run function last_ember:contract/gen/ihome_r2_ribbon
