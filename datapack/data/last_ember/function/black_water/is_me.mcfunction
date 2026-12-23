# as a click box: 1 when the last player who used it is the one with le.bwme; the mark of the click is wiped
# (a box without a target runs no branch at all and would keep the 1 of the box before it)
scoreboard players set #me le.bw 0
execute store success score #me le.bw on target if entity @s[tag=le.bwme]
data remove entity @s interaction
return run execute if score #me le.bw matches 1
