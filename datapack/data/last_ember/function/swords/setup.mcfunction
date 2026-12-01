# T-035: the swords of the fallen Bearers of R1 and the Burnt Watchtower (notes, the echo of voices), called from last_ember:load.
# Blocks: tools/build/r1_landmarks.py (offline); the generated part: function/swords/gen/*, dialog/swords/* (tools/build/landmarks_dp.py,
# the scores explained there). A start (or a reload) stops every echo: no listeners, no silhouettes (they are particles only).
scoreboard objectives add le.sw dummy
scoreboard objectives add le.swin dummy
scoreboard objectives add le.ssn dummy
scoreboard players set #4 le.sw 4
schedule clear last_ember:swords/tick
scoreboard players set #tk le.sw 0
scoreboard players set #run le.sw 0
function last_ember:swords/gen/stop_all
scoreboard players set @a le.ssn 0
schedule function last_ember:swords/loop 10t replace
