# macro t: the font refuses: a line over the hotbar and a dull drop, for him only
scoreboard players set @s le.line 3
$title @s actionbar {"text":"$(t)","color":"gray"}
playsound minecraft:block.pointed_dripstone.drip_water block @s ~ ~ ~ 1 0.6
