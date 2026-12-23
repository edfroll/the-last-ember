# T-045: advancement reward: a player right-clicked the net beside the Fisher: his window (the gift instead, once, while the lighthouse burns)
advancement revoke @s only last_ember:harbor/talk
execute if function last_ember:harbor/gift run return 0
scoreboard players enable @s le.hbtrig
scoreboard players set @s le.hbwin 1
dialog show @s last_ember:harbor/menu
