# as/at the carrier who lost the Ember (still a carrier: only a stela can take that role away)
# T-053: a second carrier (offline while the Ember was given away) only loses the tag; what he has thrown is taken off the ground here, in the same tick
function last_ember:ember/one_carrier
execute unless entity @s[tag=le.carrier] run return 0
execute as @e[type=minecraft:item] if items entity @s contents minecraft:trial_key[minecraft:custom_data~{le_ember:1b}] run kill @s
function last_ember:ember/bump_gen
execute as @e[type=#last_ember:item_holders,distance=..10] run function last_ember:ember/strip_entity
scoreboard players set #rn le.e 0
execute anchored eyes positioned ^ ^ ^ run function last_ember:ember/ray
function last_ember:ember/strip_enderchest
function last_ember:ember/give
scoreboard players set @s le.line 3
title @s actionbar {"text":"Уголь не покидает Несущего. Передать его можно только у костра.","color":"gold"}
playsound minecraft:block.fire.extinguish player @s ~ ~ ~ 0.6 1.6
