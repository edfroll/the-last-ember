# T-047: ADMIN: the temple as new: the keeper asleep, the doors shut, the shell on the throne (the key free again only through altar/reset
# {chapter:2}), the guardians, the chest and the barrels. The mist and the gods stay as they are (isle/fog_close, isle/fade, isle/unfade)
data modify storage last_ember:keys k.shell_sea_gods.got set value 0b
execute as @e[type=minecraft:guardian,tag=le.is_g] run function last_ember:isle/vanish
execute as @e[type=minecraft:guardian,tag=le.is_x] run function last_ember:isle/vanish
function last_ember:isle/new
function last_ember:isle/boss_calm
scoreboard players set #resets le.is 0
tag @a remove le.isp
execute in minecraft:overworld if function last_ember:isle/gen/hall_loaded run function last_ember:isle/reset_hall
