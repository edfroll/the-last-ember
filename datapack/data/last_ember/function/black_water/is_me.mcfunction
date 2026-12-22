# as a click box: 1 when the last player who used it is the one with le.bwme; the mark of the click is wiped
execute store success score #me le.bw on target if entity @s[tag=le.bwme]
data remove entity @s interaction
return run execute if score #me le.bw matches 1
