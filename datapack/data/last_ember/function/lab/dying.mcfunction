scoreboard players add @s le.lt 1
execute if entity @s[tag=le.lab_drowner] run return run function last_ember:lab/drowner/dying
execute if entity @s[tag=le.lab_warg] run return run function last_ember:lab/warg/dying
execute if entity @s[tag=le.lab_womb] run return run function last_ember:lab/womb/dying
execute if entity @s[tag=le.lab_leshy] run return run function last_ember:lab/leshy/dying
execute if entity @s[tag=le.lab_fish] run return run function last_ember:lab/fish/dying
# T-050
execute if entity @s[tag=le.hghoul] run return run function last_ember:contract/k/harbor_ghoul/dying
execute if entity @s[tag=le.hcent] run return run function last_ember:contract/k/cave_centipede/dying
execute if entity @s[tag=le.hmaid] run return run function last_ember:contract/k/lake_maiden/dying
