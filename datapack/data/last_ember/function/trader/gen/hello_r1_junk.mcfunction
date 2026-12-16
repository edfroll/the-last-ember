execute if entity @a[tag=le.clicker,tag=le.hi_r1_junk] run return 0
tellraw @a[tag=le.clicker] [{"text":"<Старьёвщица Варвара> ","color":"gold"},{"text":"Заходи, заходи. Всё, что лес забрал у мёртвых, рано или поздно приходит ко мне. Бери — им уже не нужно."}]
tag @a[tag=le.clicker] add le.hi_r1_junk
