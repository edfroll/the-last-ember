# T-038: the Hollow Oak of the junk dealer (R1), called from last_ember:load. Blocks: tools/build/r1_hollow_oak.py (offline); the
# generated part: function/junk/gen/* (tools/build/hollow_oak_dp.py, the scores explained there); the trade: the invisible villager
# r1_junk (traders/r1_junk.gen.txt, gen_traders.py); the zone hollow_oak (adventure), no_spawn 16 round the trader.
scoreboard objectives add le.jnk dummy
scoreboard objectives add le.jgen dummy
scoreboard objectives add le.jch dummy
execute unless score #jgen le.jnk = #jgen le.jnk run scoreboard players set #jgen le.jnk 0
scoreboard players set #miss le.jnk 0
scoreboard players set #kc le.jnk -1
scoreboard players set #run le.jnk 0
function last_ember:junk/gen/init
schedule clear last_ember:junk/loop
function last_ember:junk/loop
