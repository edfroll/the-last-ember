# every 10 ticks (T-053)
schedule function last_ember:ember/ten 10t replace
scoreboard players add #et le.e 1
execute if score #et le.e matches 2.. run return run function last_ember:ember/audit_ground
function last_ember:ember/glance
