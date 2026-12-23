# T-046: once a second while a living player is in Р2 (tag r2/second), in the overworld: the Watch gate stands as its flag says. `place template`
# into an area of which one chunk is not loaded yet lays nothing or a part, but gate/gen/sec counts the template as set (T-042). When all
# four chunks are here and the blocks differ, the template is due again (#gatev -1): gate/gen/sec lays it within a second.
execute unless entity @a[x=-960,y=60,z=-720,dx=160,dy=260,dz=220] run return 0
execute unless function last_ember:watch/gen/loaded run return 0
execute if score #gate_watch_gates le.gate matches 1 unless function last_ember:watch/gen/is_open run return run scoreboard players set #gatev_watch_gates le.gate -1
execute if score #gate_watch_gates le.gate matches 0 unless function last_ember:watch/gen/is_closed run scoreboard players set #gatev_watch_gates le.gate -1
