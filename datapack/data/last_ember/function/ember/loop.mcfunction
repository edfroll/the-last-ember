# every tick: the carrier no longer has the Ember (thrown, put into a chest / frame / stand / hopper / mob): ember/lost takes the thing off the ground
# in the same tick and gives it back (Q, full inventory, death drops are T-006). Every 10 ticks a glance at the bags, every 20 at the ground: ember/ten
schedule function last_ember:ember/loop 1t replace
execute as @a[tag=le.carrier] unless function last_ember:ember/has at @s run function last_ember:ember/lost
