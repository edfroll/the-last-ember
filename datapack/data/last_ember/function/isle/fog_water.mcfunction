# T-047: as a player: 1 = the holy water (T-042) or the Drop of the Source (T-044) is in the bag or in the hands
execute if function last_ember:holy/has run return 1
execute if items entity @s container.* minecraft:ominous_trial_key[minecraft:custom_data~{le_key:"drop_source"}] run return 1
execute if items entity @s weapon.* minecraft:ominous_trial_key[minecraft:custom_data~{le_key:"drop_source"}] run return 1
return 0
