# MODULE (as a player): one vial of the holy water is taken from the bag or the hands, he gets the empty bottle; 1, or 0 when he has none
execute unless function last_ember:holy/has run return 0
clear @s minecraft:potion[minecraft:custom_data~{le_holy:1b}] 1
execute at @s run function last_ember:give/loot {table:"last_ember:holy/bottle",need:1}
return 1
