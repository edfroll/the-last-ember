# generated: the event of chalice ends: the chapter 2 is done
data modify storage last_ember:altars a.chalice.ev set value -1
data modify storage last_ember:altars a.chalice.done set value 1b
scoreboard players add #chapters le.alt 1
execute in minecraft:overworld as @a at @s if dimension minecraft:overworld run title @s title {"text":"Глава II завершена","color":"gold"}
execute in minecraft:overworld as @a at @s if dimension minecraft:overworld run title @s subtitle {"text":"Уголь получил свойство: Тепло","color":"yellow"}
execute in minecraft:overworld as @a at @s if dimension minecraft:overworld run playsound minecraft:ui.toast.challenge_complete player @s ~ ~ ~ 1 1
function last_ember:altar/key_done {key:"drop_source"}
function last_ember:altar/key_done {key:"shell_sea_gods"}
function last_ember:altar/key_done {key:"stone_black_water"}
function last_ember:altar/key_done {key:"anchor_drowned"}
function last_ember:altar/chapters_changed
function last_ember:altar/hook/chapter_2
