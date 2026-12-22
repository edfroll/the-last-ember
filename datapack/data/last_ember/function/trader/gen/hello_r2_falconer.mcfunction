execute if entity @a[tag=le.clicker,tag=le.hi_r2_falconer] run return 0
tellraw @a[tag=le.clicker] [{"text":"<Сокольничий> ","color":"gold"},{"text":"Мост тебя пропустил. Значит, стоять умеешь. Садись, птиц всё равно нет."}]
tag @a[tag=le.clicker] add le.hi_r2_falconer
