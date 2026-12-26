# Every tick. Players: the full check every 5 ticks (zones/fifth); between them only while an ender pearl is in flight (everybody) or for those
# who glide / fall fast. #pearl le.z = a pearl flies (gate/loop reads it too).
# T-053: what stands here is paid for every tick of the game: one line = one command, no counters (what is due every 5 ticks has a schedule of its own); a look for
# a kind of entity asks every entity of the world, so pearls and crystals are looked for only while there are some (#fly le.z: somebody threw a
# pearl (his statistic), put a crystal (advancement zones/crystal), or zones/fifth saw one: a new world, a chunk that came back)
schedule function last_ember:zones/loop 1t replace
execute if entity @a[scores={le.prl=1..}] run function last_ember:zones/thrown
execute if score #fly le.z matches 1 run function last_ember:zones/fly
execute if score #pearl le.z matches 1 run return run execute as @a[gamemode=!creative,gamemode=!spectator] at @s run function last_ember:zones/player
execute as @a[gamemode=!creative,gamemode=!spectator,predicate=last_ember:zone_fast] at @s run function last_ember:zones/player
