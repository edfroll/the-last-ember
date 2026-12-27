# macro: the cell d x z of the indexes that know it -> the names of the slot s: k the zones, t the traps, c the contracts
$execute if data storage last_ember:zones cells.$(d)$(x)_$(z) run data modify storage last_ember:zt s$(s).k set value "$(d)$(x)_$(z)"
$execute if data storage last_ember:traps cells.$(d)$(x)_$(z) run data modify storage last_ember:zt s$(s).t set value "$(d)$(x)_$(z)"
$execute if data storage last_ember:contracts cells.$(d)$(x)_$(z) run data modify storage last_ember:zt s$(s).c set value "$(d)$(x)_$(z)"
