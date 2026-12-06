# generated
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 if score #r1_leshy_s le.ct matches 1..4 run function last_ember:contract/gen/show_r1_leshy
execute if score #r1_leshy_s le.ct matches 1..4 run scoreboard players set #shown le.ct 1
execute if score #shown le.ct matches 0 run title @s actionbar {"text": "Здесь пока ничего нет", "color": "gray"}
