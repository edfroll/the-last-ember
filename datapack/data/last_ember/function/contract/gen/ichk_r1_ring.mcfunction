# generated: every second: r1_ring in play
data modify storage last_ember:contracts tmp set value {key:"r1_ring"}
data modify storage last_ember:contracts tmp.gen set from storage last_ember:contracts gen.r1_ring
execute if score #i_r1_ring le.ct matches 1..2 run function last_ember:fens/invalid with storage last_ember:contracts tmp
execute if score #i_r1_ring le.ct matches 1 run function last_ember:fens/count with storage last_ember:contracts tmp
execute if score #i_r1_ring le.ct matches 1 if score #c le.fn matches 0 run function last_ember:contract/gen/ilost_r1_ring
execute positioned 117 76 -482 if entity @a[distance=..48] if loaded 117 76 -482 run function last_ember:contract/gen/ihome_r1_ring
