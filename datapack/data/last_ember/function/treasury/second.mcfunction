# T-034: every second: the difficulty (peaceful: the owners count as defeated), each lair loaded -> its second (the owner present, the
# empty lair, the decor, the window of the tower), the trophies of the absent players of a won fight when they are back
schedule function last_ember:treasury/second 20t replace
execute store result score #df le.tr run difficulty
# T-053: #r1t = somebody is in Р1 (cells of 64, coordinate + 8192: x -704..767, z -704..767) outside the calm zone of the Refuge, or in lair a, which
# lies UNDER that zone (`calm` is a flag of a zone, it does not say that nothing is there): the box of the zones lair_a, lair_a_pit, lair_a_exit + 8.
# The second line only adds, it never clears what the first has found -> treasury/loop_r1
execute store success score #r1t le.tr if entity @a[tag=!le.zf.calm,scores={le.pcx=117..139,le.pcz=117..139}]
execute if score #r1t le.tr matches 0 in minecraft:overworld store success score #r1t le.tr if entity @a[x=-186,y=61,z=-210,dx=53,dy=30,dz=49]
execute if score #tlr le.tr matches 0 if score #r1t le.tr matches 1 run function last_ember:treasury/loop
execute if score #tlr le.tr matches 0 if score #r2 le.reg matches 1 run function last_ember:treasury/loop
function last_ember:treasury/gen/ogre/sec
function last_ember:treasury/gen/grotto/sec
function last_ember:treasury/gen/tower/sec
function last_ember:treasury/gen/mill/sec
function last_ember:treasury/gen/lair_a/sec
function last_ember:treasury/gen/lair_b/sec
function last_ember:treasury/gen/ice/sec
# T-049
function last_ember:treasury/gen/tide/sec
function last_ember:treasury/gen/carrack/sec
# T-051
function last_ember:treasury/gen/thorns/sec
# T-052
function last_ember:treasury/gen/lair_f/sec
function last_ember:treasury/gen/lair_h/sec
# a touch cooldown left by a fight that ended (its tick stopped): cleared
execute unless score #g.st le.tr matches 1 unless score #t.st le.tr matches 1 run tag @e[type=minecraft:player,tag=le.trcool] remove le.trcool
