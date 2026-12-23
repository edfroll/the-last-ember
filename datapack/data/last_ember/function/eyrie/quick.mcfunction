# T-044: every 5 ticks while a living player is in Р2 (tag r2/quick): the Falconer's buttons, the wind, the phantoms of the spring
execute as @a[scores={le.eytrig=1..}] at @s run function last_ember:eyrie/trig
execute if score #wind_off le.ey matches 0 run function last_ember:eyrie/gen/wind
execute if score #phn le.ey matches 1.. run function last_ember:eyrie/gen/ph_anchor
