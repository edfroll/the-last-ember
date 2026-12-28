# T-056: as/at a living player near the Wall, every second of the night: beside a frozen one a whisper for him alone, every 25…45 s
execute if score @s le.wlw matches 1.. run return run scoreboard players remove @s le.wlw 1
execute unless function last_ember:wall/gen/by_ice run return 0
execute store result score @s le.wlw run random value 25..45
function last_ember:halluc/whisper
