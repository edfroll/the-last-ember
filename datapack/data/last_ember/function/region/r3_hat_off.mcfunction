# T-054: out of Р3: our hat goes, the sun burns again
tag @s remove le.r3hat
execute if items entity @s armor.head minecraft:stick[minecraft:custom_data~{le_hat:1b}] run item replace entity @s armor.head with minecraft:air
# T-057: and the helmet of rime with it (the rest of that armour stays on him)
execute if items entity @s armor.head minecraft:leather_helmet[minecraft:custom_data~{le_rime:1b}] run item replace entity @s armor.head with minecraft:air
