# generated: at bonfire 1, its chunk loaded: registered but not yet built -> built
execute if data storage last_ember:bonfires by.b1{built:0b} run function last_ember:bonfire/build_now {i:1}
