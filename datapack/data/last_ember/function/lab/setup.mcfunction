# T-018: called from last_ember:load. The monster lab: five samples (lab/<kind>/spawn), the row for Edward (lab/row), wounds (wound/*).
scoreboard objectives add le.l dummy
scoreboard objectives add le.ls dummy
scoreboard objectives add le.lt dummy
scoreboard objectives add le.lhp dummy
scoreboard objectives add le.lx dummy
scoreboard objectives add le.lz dummy
scoreboard objectives add le.lsp dummy
scoreboard objectives add le.lst dummy
scoreboard objectives add le.lid dummy
scoreboard objectives add le.lcd dummy
scoreboard objectives add le.lpc dummy
scoreboard objectives add le.lfd dummy
scoreboard objectives add le.lfr dummy
scoreboard objectives add le.lan dummy
scoreboard objectives add le.llook dummy
scoreboard objectives add le.lair dummy
scoreboard objectives add le.lsq dummy
scoreboard objectives add le.lfl dummy
scoreboard objectives add le.lnk dummy
scoreboard objectives add le.wrot dummy
scoreboard objectives add le.wbl dummy
scoreboard objectives add le.wbs dummy
scoreboard objectives add le.wmu dummy
scoreboard objectives add le.wrt dummy
scoreboard objectives add le.wqk dummy
scoreboard objectives add le.wven dummy
scoreboard objectives add le.wfr dummy
scoreboard objectives add le.wbu dummy
scoreboard players set #-1 le.l -1
scoreboard players set #20 le.l 20
scoreboard players set #50 le.l 50
scoreboard players set #100 le.l 100
scoreboard players set #250 le.l 250
scoreboard players set #10000 le.l 10000
scoreboard objectives add le.lcbt dummy
scoreboard players set #60 le.l 60
scoreboard players set #80 le.l 80
scoreboard players set #360 le.l 360
scoreboard players set #10 le.l 10
scoreboard players set #2 le.l 2
scoreboard players set #5 le.l 5
scoreboard players set #6 le.l 6
scoreboard players set #3 le.l 3
scoreboard players set #4 le.l 4
scoreboard players set #8 le.l 8
scoreboard players set #dormant le.l 0
# the shapes of the womb blob (scale of the display): big = size 4 (2.13), small = size 2 (1.05)
data modify storage last_ember:lab womb set value {big:{stretch:[1.81f,2.77f,1.81f],squash:[2.77f,1.28f,2.77f],neutral:[2.13f,2.13f,2.13f],surge:[1.8f,1.47f,2.87f],charge:[2.35f,1.81f,2.35f],splat:[4.27f,0.32f,4.27f],gone:[0.0f,0.0f,0.0f]},small:{stretch:[0.89f,1.37f,0.89f],squash:[1.37f,0.63f,1.37f],neutral:[1.05f,1.05f,1.05f],surge:[0.89f,0.72f,1.41f],charge:[1.16f,0.89f,1.16f],splat:[2.1f,0.16f,2.1f],gone:[0f,0f,0f]}}
function last_ember:lab/gen/leshy_parts
function last_ember:lab/gen/warg_parts
# T-020: the contract monsters on the same rigs
function last_ember:lab/gen/heath_parts
function last_ember:lab/gen/grove_parts
schedule function last_ember:lab/tick 1t replace
schedule function last_ember:lab/second 5t replace
