# generated: as a participant of r1_wolf at a board: his own full reward, the trophy to the last hitter
tag @s add le.cr_r1_wolf
execute if score #r1_wolf_cu le.ct matches 0 at @s run function last_ember:give/loot {table:"last_ember:contract/reward_r1",need:2}
xp add @s 5 levels
data modify storage last_ember:contracts cmp set from storage last_ember:contracts c.r1_wolf.last
execute if score #r1_wolf_cu le.ct matches 0 store success score #diff le.ct run data modify storage last_ember:contracts cmp set from entity @s UUID
execute if score #r1_wolf_cu le.ct matches 0 if score #diff le.ct matches 0 at @s run function last_ember:give/loot {table:"last_ember:contract/trophy_r1",need:1}
tellraw @s [{"text": "Марта, вдова мельника", "color": "gray"}, {"text": ": «Спасибо. Это ваше — по праву».", "color": "white"}]
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1
execute store result score #got le.ct run data get storage last_ember:contracts c.r1_wolf.got
scoreboard players add #got le.ct 1
execute store result storage last_ember:contracts c.r1_wolf.got int 1 run scoreboard players get #got le.ct
execute store result score #pn le.ct run data get storage last_ember:contracts c.r1_wolf.n
execute if score #got le.ct >= #pn le.ct run scoreboard players set #r1_wolf_s le.ct 6
execute if score #r1_wolf_s le.ct matches 6 run function last_ember:contract/gen/set_r1_wolf
