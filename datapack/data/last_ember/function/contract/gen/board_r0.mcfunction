# generated: the texts of the board r0
execute unless score #b_r0_bl le.ct matches 1 run return 0
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 if score #r1_wolf_s le.ct matches 1 run execute in minecraft:overworld run data merge block -60 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Вой у мельницы", "color": "black"}, {"text": "", "color": "black"}, {"text": "на двоих", "color": "dark_gray"}]}}
execute if score #shown le.ct matches 0 if score #r1_wolf_s le.ct matches 2 run execute in minecraft:overworld run data merge block -60 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Вой у мельницы", "color": "black"}, {"text": "", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #shown le.ct matches 0 if score #r1_wolf_s le.ct matches 3 run execute in minecraft:overworld run data merge block -60 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Вой у мельницы", "color": "black"}, {"text": "", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #shown le.ct matches 0 if score #r1_wolf_s le.ct matches 4 run execute in minecraft:overworld run data merge block -60 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Вой у мельницы", "color": "black"}, {"text": "", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #r1_wolf_s le.ct matches 1..4 run scoreboard players set #shown le.ct 1
execute if score #shown le.ct matches 0 run execute in minecraft:overworld run data merge block -60 103 22 {is_waxed:1b,front_text:{messages:['""','""','""','""']}}
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 if score #r1_leshy_s le.ct matches 1 run execute in minecraft:overworld run data merge block -58 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Дерево, что", "color": "black"}, {"text": "ходит", "color": "black"}, {"text": "на двоих", "color": "dark_gray"}]}}
execute if score #shown le.ct matches 0 if score #r1_leshy_s le.ct matches 2 run execute in minecraft:overworld run data merge block -58 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Дерево, что", "color": "black"}, {"text": "ходит", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #shown le.ct matches 0 if score #r1_leshy_s le.ct matches 3 run execute in minecraft:overworld run data merge block -58 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Дерево, что", "color": "black"}, {"text": "ходит", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #shown le.ct matches 0 if score #r1_leshy_s le.ct matches 4 run execute in minecraft:overworld run data merge block -58 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Дерево, что", "color": "black"}, {"text": "ходит", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #r1_leshy_s le.ct matches 1..4 run scoreboard players set #shown le.ct 1
execute if score #shown le.ct matches 0 run execute in minecraft:overworld run data merge block -58 103 22 {is_waxed:1b,front_text:{messages:['""','""','""','""']}}
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 if score #r1_womb_s le.ct matches 1 run execute in minecraft:overworld run data merge block -56 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Тварь из", "color": "black"}, {"text": "протоки", "color": "black"}, {"text": "на двоих", "color": "dark_gray"}]}}
execute if score #shown le.ct matches 0 if score #r1_womb_s le.ct matches 2 run execute in minecraft:overworld run data merge block -56 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Тварь из", "color": "black"}, {"text": "протоки", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #shown le.ct matches 0 if score #r1_womb_s le.ct matches 3 run execute in minecraft:overworld run data merge block -56 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Тварь из", "color": "black"}, {"text": "протоки", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #shown le.ct matches 0 if score #r1_womb_s le.ct matches 4 run execute in minecraft:overworld run data merge block -56 103 22 {is_waxed:1b,front_text:{messages:[{"text": "Сумеречный Дол", "color": "dark_gray"}, {"text": "Тварь из", "color": "black"}, {"text": "протоки", "color": "black"}, {"text": "взят", "color": "dark_red"}]}}
execute if score #r1_womb_s le.ct matches 1..4 run scoreboard players set #shown le.ct 1
execute if score #shown le.ct matches 0 run execute in minecraft:overworld run data merge block -56 103 22 {is_waxed:1b,front_text:{messages:['""','""','""','""']}}
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 run execute in minecraft:overworld run data merge block -60 102 22 {is_waxed:1b,front_text:{messages:['""','""','""','""']}}
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 run execute in minecraft:overworld run data merge block -58 102 22 {is_waxed:1b,front_text:{messages:['""','""','""','""']}}
scoreboard players set #shown le.ct 0
execute if score #shown le.ct matches 0 run execute in minecraft:overworld run data merge block -56 102 22 {is_waxed:1b,front_text:{messages:['""','""','""','""']}}
