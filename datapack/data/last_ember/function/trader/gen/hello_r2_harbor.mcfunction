execute if entity @a[tag=le.clicker,tag=le.hi_r2_harbor] run return 0
tellraw @a[tag=le.clicker] [{"text":"<Рыбак> ","color":"gold"},{"text":"Раз донырнул, значит, не стражник. Обсохни."}]
tag @a[tag=le.clicker] add le.hi_r2_harbor
