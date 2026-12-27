# T-034: the owners of the treasuries of R1 (the Ogre's Den, the Grotto of the Jelly, the Locked Tower), called from last_ember:load.
# Blocks: tools/build/r1_ogre.py, r1_grotto.py, castle_tower.py (offline); the generated part: function/treasury/gen/<ogre|grotto|tower>/*
# and advancement/treasury/* (tools/build/treasury_dp.py, the scores explained there). The chests are vaults of T-019 (r1_ogre, r1_grotto,
# r1_tower, build=0), locked by a block over them while the owner lives.
scoreboard objectives add le.tr dummy
scoreboard objectives add le.trg dummy
scoreboard objectives add le.trt dummy
scoreboard objectives add le.trs dummy
scoreboard objectives add le.tri dummy
scoreboard objectives add le.trv dummy
scoreboard objectives add le.trw dummy
scoreboard objectives add le.trp dummy
scoreboard objectives add le.trd dummy
scoreboard objectives add le.trb dummy
scoreboard objectives add le.trcd dummy
scoreboard objectives add le.trh dummy
scoreboard objectives add le.trf_o dummy
scoreboard objectives add le.trf_g dummy
scoreboard objectives add le.trf_t dummy
scoreboard objectives add le.trf_m dummy
scoreboard objectives add le.trf_a dummy
scoreboard objectives add le.trf_b dummy
execute unless data storage last_ember:treasury ogre.state run data modify storage last_ember:treasury ogre.state set value 0
execute unless data storage last_ember:treasury grotto.state run data modify storage last_ember:treasury grotto.state set value 0
execute unless data storage last_ember:treasury tower.state run data modify storage last_ember:treasury tower.state set value 0
# T-036: One-Hand in the cellar of the Mill (owner m)
execute unless data storage last_ember:treasury mill.state run data modify storage last_ember:treasury mill.state set value 0
execute store result score #o.st le.tr run data get storage last_ember:treasury ogre.state
execute store result score #g.st le.tr run data get storage last_ember:treasury grotto.state
execute store result score #t.st le.tr run data get storage last_ember:treasury tower.state
execute store result score #m.st le.tr run data get storage last_ember:treasury mill.state
# a restart (or a reload) during a fight: asleep again, a new generation (what the fight left vanishes when its chunks load)
execute if score #o.st le.tr matches 1 run scoreboard players add #o.g le.tr 1
execute if score #o.st le.tr matches 1 run scoreboard players set #o.st le.tr 0
execute if score #g.st le.tr matches 1 run scoreboard players add #g.g le.tr 1
execute if score #g.st le.tr matches 1 run scoreboard players set #g.st le.tr 0
execute if score #t.st le.tr matches 1 run scoreboard players add #t.g le.tr 1
execute if score #t.st le.tr matches 1 run scoreboard players set #t.st le.tr 0
execute if score #m.st le.tr matches 1 run scoreboard players add #m.g le.tr 1
execute if score #m.st le.tr matches 1 run scoreboard players set #m.st le.tr 0
# T-039: the owners of the lairs on the main path (a: the Horned One, b: the Bog Catcher)
execute unless data storage last_ember:treasury lair_a.state run data modify storage last_ember:treasury lair_a.state set value 0
execute unless data storage last_ember:treasury lair_b.state run data modify storage last_ember:treasury lair_b.state set value 0
execute store result score #a.st le.tr run data get storage last_ember:treasury lair_a.state
execute store result score #b.st le.tr run data get storage last_ember:treasury lair_b.state
execute if score #a.st le.tr matches 1 run scoreboard players add #a.g le.tr 1
execute if score #a.st le.tr matches 1 run scoreboard players set #a.st le.tr 0
execute if score #b.st le.tr matches 1 run scoreboard players add #b.g le.tr 1
execute if score #b.st le.tr matches 1 run scoreboard players set #b.st le.tr 0
scoreboard players add #a.g le.tr 0
scoreboard players add #b.g le.tr 0
scoreboard players set #a.die le.tr -1
scoreboard players set #b.die le.tr -1
scoreboard players add #a.won le.tr 0
scoreboard players add #b.won le.tr 0
scoreboard players set #a.base le.tr 90
scoreboard players set #a.per le.tr 30
scoreboard players set #b.base le.tr 50
scoreboard players set #b.per le.tr 15
execute store result storage last_ember:treasury lair_a.state int 1 run scoreboard players get #a.st le.tr
execute store result storage last_ember:treasury lair_b.state int 1 run scoreboard players get #b.st le.tr
scoreboard players add #m.g le.tr 0
scoreboard players set #m.die le.tr -1
scoreboard players add #m.won le.tr 0
scoreboard players add #o.g le.tr 0
scoreboard players add #g.g le.tr 0
scoreboard players add #t.g le.tr 0
scoreboard players set #o.die le.tr -1
scoreboard players set #g.die le.tr -1
scoreboard players set #t.die le.tr -1
scoreboard players set #t.gone le.tr -1
scoreboard players set #o.sw le.tr -1
scoreboard players add #o.won le.tr 0
scoreboard players add #g.won le.tr 0
scoreboard players add #t.won le.tr 0
execute store result storage last_ember:treasury ogre.state int 1 run scoreboard players get #o.st le.tr
execute store result storage last_ember:treasury grotto.state int 1 run scoreboard players get #g.st le.tr
execute store result storage last_ember:treasury tower.state int 1 run scoreboard players get #t.st le.tr
execute store result storage last_ember:treasury mill.state int 1 run scoreboard players get #m.st le.tr
scoreboard players set #-1 le.tr -1
scoreboard players set #2 le.tr 2
scoreboard players set #4 le.tr 4
scoreboard players set #6 le.tr 6
scoreboard players set #8 le.tr 8
scoreboard players set #10 le.tr 10
scoreboard players set #20 le.tr 20
scoreboard players set #25 le.tr 25
scoreboard players set #40 le.tr 40
scoreboard players set #90 le.tr 90
scoreboard players set #100 le.tr 100
scoreboard players set #24000 le.tr 24000
# T-048: the Ice Witch of the Ice Grotto (owner i, Р2); a restart in a fight: asleep, a player in her cage is let go by treasury/second
scoreboard objectives add le.trf_i dummy
execute unless data storage last_ember:treasury ice.state run data modify storage last_ember:treasury ice.state set value 0
execute store result score #i.st le.tr run data get storage last_ember:treasury ice.state
scoreboard players add #i.g le.tr 0
execute if score #i.st le.tr matches 1 run scoreboard players add #i.g le.tr 1
execute if score #i.st le.tr matches 1 run scoreboard players set #i.st le.tr 0
execute store result storage last_ember:treasury ice.state int 1 run scoreboard players get #i.st le.tr
scoreboard players set #i.die le.tr -1
scoreboard players set #i.cg le.tr 0
scoreboard players set #i.ht le.tr 0
scoreboard players add #i.won le.tr 0
# T-049: the owner of the Sea Cave of the Ebb (w) and the one of the wreck (c)
scoreboard objectives add le.trf_w dummy
scoreboard objectives add le.trf_c dummy
execute unless data storage last_ember:treasury tide.state run data modify storage last_ember:treasury tide.state set value 0
execute unless data storage last_ember:treasury carrack.state run data modify storage last_ember:treasury carrack.state set value 0
execute store result score #w.st le.tr run data get storage last_ember:treasury tide.state
execute store result score #c.st le.tr run data get storage last_ember:treasury carrack.state
execute if score #w.st le.tr matches 1 run scoreboard players add #w.g le.tr 1
execute if score #w.st le.tr matches 1 run scoreboard players set #w.st le.tr 0
execute if score #c.st le.tr matches 1 run scoreboard players add #c.g le.tr 1
execute if score #c.st le.tr matches 1 run scoreboard players set #c.st le.tr 0
scoreboard players add #w.g le.tr 0
scoreboard players add #c.g le.tr 0
scoreboard players set #w.die le.tr -1
scoreboard players set #c.die le.tr -1
scoreboard players add #w.won le.tr 0
scoreboard players add #c.won le.tr 0
scoreboard players add #w.wt le.tr 0
scoreboard players set #w.called le.tr 0
scoreboard players set #c.called le.tr 0
execute store result storage last_ember:treasury tide.state int 1 run scoreboard players get #w.st le.tr
execute store result storage last_ember:treasury carrack.state int 1 run scoreboard players get #c.st le.tr
# T-051: the dragon of the Tower of Thorns (owner d, Р2)
function last_ember:treasury/gen/thorns/setup
# T-052: the two lairs on the roads of R2 (owners f and h)
function last_ember:treasury/gen/lair_f/setup
function last_ember:treasury/gen/lair_h/setup
schedule function last_ember:treasury/loop 5t replace
schedule function last_ember:treasury/second 20t replace
