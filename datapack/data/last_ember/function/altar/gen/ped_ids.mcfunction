# generated: every second: the click boxes of the built altars know their pedestal (only an altar whose centre is loaded)
execute if data storage last_ember:altars a.weepers{built:1b} in minecraft:overworld if loaded -420 111 -180 run function last_ember:altar/gen/ped_ids_weepers
execute if data storage last_ember:altars a.chalice{built:1b} in minecraft:overworld if loaded -958 109 -191 run function last_ember:altar/gen/ped_ids_chalice
