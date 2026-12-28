# T-056: four times a second while #in
execute if score #in le.pst matches 0 run return 0
scoreboard players remove #qn le.pst 1
execute if score #qn le.pst matches 1.. run schedule function last_ember:post/quick 5t replace
function last_ember:wall/quick
function last_ember:post/gen/unlock
scoreboard players add #hd le.pst 1
execute if score #hd le.pst matches 2.. run function last_ember:post/heads
