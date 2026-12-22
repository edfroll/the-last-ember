# MODULE (as a player): 1 when he carries a vial of the holy water in the bag or in the hands, else 0
execute if items entity @s container.* minecraft:potion[minecraft:custom_data~{le_holy:1b}] run return 1
execute if items entity @s weapon.* minecraft:potion[minecraft:custom_data~{le_holy:1b}] run return 1
return 0
