# generated: as a participant of r2_ghoul at a board: his own full reward, the trophy to the last hitter
tag @s add le.cr_r2_ghoul
execute if score #r2_ghoul_cu le.ct matches 0 at @s run function last_ember:give/loot {table:"last_ember:contract/reward_r2",need:2}
xp add @s 7 levels
data modify storage last_ember:contracts cmp set from storage last_ember:contracts c.r2_ghoul.last
execute if score #r2_ghoul_cu le.ct matches 0 store success score #diff le.ct run data modify storage last_ember:contracts cmp set from entity @s UUID
execute if score #r2_ghoul_cu le.ct matches 0 if score #diff le.ct matches 0 at @s run function last_ember:give/loot {table:"last_ember:contract/trophy_r2",need:1}
tellraw @s [{"text": "Ида, вязальщица сетей", "color": "gray"}, {"text": ": «Спасибо. Это ваше — по праву».", "color": "white"}]
playsound minecraft:entity.player.levelup player @s ~ ~ ~ 0.6 1
execute store result score #got le.ct run data get storage last_ember:contracts c.r2_ghoul.got
scoreboard players add #got le.ct 1
execute store result storage last_ember:contracts c.r2_ghoul.got int 1 run scoreboard players get #got le.ct
execute store result score #pn le.ct run data get storage last_ember:contracts c.r2_ghoul.n
execute if score #got le.ct >= #pn le.ct run scoreboard players set #r2_ghoul_s le.ct 6
execute if score #r2_ghoul_s le.ct matches 6 run function last_ember:contract/gen/set_r2_ghoul
