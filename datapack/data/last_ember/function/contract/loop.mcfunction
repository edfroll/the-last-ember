# every 5 ticks: the players in the cells of the contracts (clues, baits, ritual circles), twins (contract/active, only while some contract is taken:
# #active from gen/sec), the take and choice buttons; every second contract/second
schedule function last_ember:contract/loop 5t replace
execute if score #active le.ct matches 1.. run function last_ember:contract/active
execute as @a[scores={le.ctake=1..}] at @s run function last_ember:contract/take_trig
execute as @a[scores={le.choice=1..}] at @s run function last_ember:contract/choice_trig
scoreboard players add #sec le.ct 1
execute if score #sec le.ct matches 4.. run function last_ember:contract/second
