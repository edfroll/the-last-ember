# generated: the altars of the chapter 2 back to the start (test): pedestals emptied, keys invalid and free, the event can run again;
# T-023: a chapter that was done is taken back (#chapters - 1, tiers, the lore of the Ember) and its hook altar/hook/reset_2 undoes the world
execute if data storage last_ember:altars a.chalice{done:1b} run scoreboard players remove #chapters le.alt 1
data modify storage last_ember:altars a.chalice.done set value 0b
data modify storage last_ember:altars a.chalice.ev set value -1
scoreboard players set #fill_chalice le.alt 0
data modify storage last_ember:altars p.p5.filled set value 0b
kill @e[type=minecraft:item_display,tag=le.ped_item5]
data modify entity @e[type=minecraft:text_display,tag=le.ped_lbl5,limit=1] text.color set value "dark_gray"
data modify storage last_ember:keys k.drop_source.st set value 0
data modify storage last_ember:keys k.drop_source.got set value 0b
data modify storage last_ember:keys k.drop_source.it set value 0b
data modify storage last_ember:keys k.drop_source.pend set value 0b
function last_ember:altar/gen_bump {key:"drop_source"}
data modify storage last_ember:altars p.p6.filled set value 0b
kill @e[type=minecraft:item_display,tag=le.ped_item6]
data modify entity @e[type=minecraft:text_display,tag=le.ped_lbl6,limit=1] text.color set value "dark_gray"
data modify storage last_ember:keys k.shell_sea_gods.st set value 0
data modify storage last_ember:keys k.shell_sea_gods.got set value 0b
data modify storage last_ember:keys k.shell_sea_gods.it set value 0b
data modify storage last_ember:keys k.shell_sea_gods.pend set value 0b
function last_ember:altar/gen_bump {key:"shell_sea_gods"}
data modify storage last_ember:altars p.p7.filled set value 0b
kill @e[type=minecraft:item_display,tag=le.ped_item7]
data modify entity @e[type=minecraft:text_display,tag=le.ped_lbl7,limit=1] text.color set value "dark_gray"
data modify storage last_ember:keys k.stone_black_water.st set value 0
data modify storage last_ember:keys k.stone_black_water.got set value 0b
data modify storage last_ember:keys k.stone_black_water.it set value 0b
data modify storage last_ember:keys k.stone_black_water.pend set value 0b
function last_ember:altar/gen_bump {key:"stone_black_water"}
data modify storage last_ember:altars p.p8.filled set value 0b
kill @e[type=minecraft:item_display,tag=le.ped_item8]
data modify entity @e[type=minecraft:text_display,tag=le.ped_lbl8,limit=1] text.color set value "dark_gray"
data modify storage last_ember:keys k.anchor_drowned.st set value 0
data modify storage last_ember:keys k.anchor_drowned.got set value 0b
data modify storage last_ember:keys k.anchor_drowned.it set value 0b
data modify storage last_ember:keys k.anchor_drowned.pend set value 0b
function last_ember:altar/gen_bump {key:"anchor_drowned"}
function last_ember:altar/chapters_changed
function last_ember:altar/hook/reset_2
