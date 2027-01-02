# generated: the shortcut r2 is open from inside the region: both sides, forever
execute if score #sc_r2 le.gate matches 1 run return 0
scoreboard players set #sc_r2 le.gate 1
data modify storage last_ember:gates s.r2 set value {open:1b}
execute in minecraft:overworld positioned -918 84 20 as @a[distance=..32] at @s run playsound minecraft:block.chain.break block @s -918 84 20 1.5 0.7
execute in minecraft:overworld positioned -918 84 20 run title @a[distance=..32] actionbar {"text": "Путь в Приют открыт.", "color": "gold"}
execute in minecraft:overworld positioned -918 84 20 run scoreboard players set @a[distance=..32] le.line 3
