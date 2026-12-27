# T-016: called from last_ember:load
scoreboard objectives add le.st dummy
scoreboard objectives add le.sid dummy
scoreboard players set #20 le.st 20
scoreboard players set #5 le.st 5
function last_ember:statue/gen/init
schedule clear last_ember:statue/tick
execute if score #n le.st matches 1.. run schedule function last_ember:statue/tick 1t replace
