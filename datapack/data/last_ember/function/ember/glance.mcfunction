# every 10 ticks: how many Embers the players have (`clear ... 0` counts bag, hands, cursor and crafting grid of all of them at once, T-053). The carrier
# always has his (ember/loop): one more, or one and no carrier, is what should not be: the audit
execute store result score #n le.e run clear @a minecraft:trial_key[minecraft:custom_data~{le_ember:1b}] 0
execute if score #n le.e matches 0 run return 0
execute if score #n le.e matches 1 if entity @a[tag=le.carrier] run return 0
function last_ember:ember/audit
