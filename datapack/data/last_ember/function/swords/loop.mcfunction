# T-035: every 10 ticks: the points with a player near (notes and decoration put up, the echo points: the first visit, the repeat)
schedule function last_ember:swords/loop 10t replace
scoreboard players set @a[predicate=!last_ember:sneaking] le.ssn 0
# (T-053: the points are in Р1 and Р2: nobody outside the calm zone of the Refuge = nobody at a point)
execute if entity @a[tag=!le.zf.calm] run function last_ember:swords/gen/near
# nobody keeps a listener tag while no echo runs (a player who was offline at a restart)
execute if score #run le.sw matches 0 run tag @a[tag=le.el1] remove le.el1
execute if score #run le.sw matches 0 run tag @a[tag=le.el2] remove le.el2
execute if score #run le.sw matches 0 run tag @a[tag=le.el3] remove le.el3
execute if score #run le.sw matches 0 run tag @a[tag=le.el4] remove le.el4
execute if score #run le.sw matches 0 run tag @a[tag=le.el6] remove le.el6
