# generated (tools/build/contracts_dp.py): every second from contract/second
execute positioned 117 75 -483 if entity @a[distance=..48] if loaded 118 75 -483 run function last_ember:contract/r1/gen/deco_w
execute positioned -296 89 -16 if entity @a[distance=..48] if loaded -320 89 -16 run function last_ember:contract/r1/gen/deco_l
execute positioned -346 131 315 if entity @a[distance=..48] if loaded -340 135 300 run function last_ember:contract/r1/gen/deco_b
execute if score #ivar le.ct matches 1.. run function last_ember:contract/r1/gen/ivar_sec
