# every 20 ticks: one carrier only; no Ember lies on the ground (a stale copy that somebody threw away); stale copies leave the bags; the glance
scoreboard players set #et le.e 0
execute as @a[tag=le.carrier] run function last_ember:ember/one_carrier
execute as @e[type=minecraft:item] if items entity @s contents minecraft:trial_key[minecraft:custom_data~{le_ember:1b}] run kill @s
function last_ember:ember/purge_stale with storage last_ember:ember
function last_ember:ember/glance
