# generated: at bonfire 16, its chunk loaded: registered but not yet built -> built
execute if data storage last_ember:bonfires by.b16{built:0b} run function last_ember:bonfire/build_now {i:16}
execute if data storage last_ember:bonfires by.b16{built:1b,state:0,lv:1b} run function last_ember:bonfire/unlit with storage last_ember:bonfires by.b16
execute if data storage last_ember:bonfires by.b16{built:1b,state:1,lv:0b} run function last_ember:bonfire/set_lit with storage last_ember:bonfires by.b16
