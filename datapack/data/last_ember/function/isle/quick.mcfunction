# T-047: every 5 ticks while a living player is in Р2 (tag r2/quick)
execute if score #fog le.is matches 0 run function last_ember:isle/gen/fog
execute if score #temple le.is matches 1 if score #st le.is matches 0 run function last_ember:isle/asleep
