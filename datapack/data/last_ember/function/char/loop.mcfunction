# every tick (T-009): arrows, ashborn, second wind, the ring that is worn. With schedules of their own (T-053):
# char/four (the cauldrons; every 20 ticks the slow things) and ring/tick (every 5: who puts a ring on)
schedule function last_ember:char/loop 1t replace
execute store result score #gt le.e run time query gametime
# fresh arrows of players get their class/people tuning (mobs' and dispensers' arrows are not touched); potions: only a healer throws further
execute as @e[type=minecraft:arrow,tag=!le.ar] run function last_ember:char/arrow_new
execute as @e[type=minecraft:spectral_arrow,tag=!le.ar] run function last_ember:char/arrow_new
execute if entity @a[tag=le.class.healer,limit=1] run function last_ember:char/potions
execute as @a[tag=le.race.ashborn] run function last_ember:char/ash_tick
execute as @a[tag=le.race.human,gamemode=!spectator] run function last_ember:char/second_wind
execute as @a[tag=le.immune] run function last_ember:potion/immune_tick
execute as @a[scores={le.suse=1..}] at @s run function last_ember:seer/released_check
execute if score #wact le.e matches 1 unless entity @a[scores={le.wchg=0..}] run function last_ember:seer/weather_restore
execute as @a[tag=le.class.seer,gamemode=!spectator] run function last_ember:seer/xp_tick
execute as @a[tag=le.grchk] run function last_ember:seer/grimoire_fix
execute as @a[tag=le.ringon] at @s run function last_ember:ring/on_tick
