#!/usr/bin/env bash
# T-035b: the generators of the R1 frame and of every place (only their python part: nothing is written into the world), in the order of
# tools/build/r1_apply.sh, then the whole chain of tools/check_gen.sh. They read the scans and caches of the built world
# (server/build/r1/*.bin, *.npz, *.json) and the saved world.
#   tools/build/places_gen.sh --check      fail when the output in git differs from the committed one (tools/world_cache.py push runs it:
#                                          the output of the generators that depends on the world is committed only with its archive)
#   tools/build/places_gen.sh --probe zero|shift   the same with another tree layer in every scan (tools/build/trees_probe.py), for the
#                                          audit of T-035b; restore with a normal run afterwards (server/build/r1 is backed up and put back)
# Log: server/debug/places_gen.log
set -uo pipefail
[ -n "${LE_PG_COPY:-}" ] || cd "$(dirname "$0")/../.."
# bash reads a script as it runs: run a copy, so that editing this file meanwhile cannot change the run (T-035)
if [ -z "${LE_PG_COPY:-}" ]; then c=$(mktemp); cp "$0" "$c"; LE_PG_COPY=1 bash "$c" "$@"; r=$?; rm -f "$c"; exit $r; fi
MODE=run; PROBE=""
case "${1:-}" in --check) MODE=check ;; --probe) MODE=probe; PROBE="${2:?zero|shift}" ;; "") ;; *) echo "usage: $0 [--check | --probe zero|shift]"; exit 2 ;; esac
mkdir -p server/debug; LOG=server/debug/places_gen.log; : > $LOG
[ -f server/build/r1/base.bin ] || { echo "no server/build/r1/base.bin: build or restore the world first"; exit 2; }
[ $MODE = check ] && [ -n "$(git status --porcelain --untracked-files=all)" ] && { echo "the working tree is not clean (git status): the check compares with the commit"; exit 2; }
state() { git status --porcelain; git diff | sha1sum; git ls-files -o --exclude-standard | xargs -r cat 2>/dev/null | sha1sum; }
before=$(state)
BK=""
if [ $MODE = probe ]; then BK=$(mktemp -d); cp -a server/build/r1 "$BK/r1"; fi
fail=0
py() {   # a place generator (under the probe: with the other tree layer)
  echo "== $*" >> $LOG
  if [ $MODE = probe ]; then python3 tools/build/trees_probe.py "$PROBE" "$@" >> $LOG 2>&1; else python3 "$@" >> $LOG 2>&1; fi || { echo "FAILED: $*"; tail -5 $LOG; fail=1; }
}
gen() { for g in "$@"; do echo "== $g" >> $LOG; python3 tools/$g.py >> $LOG 2>&1 || { echo "FAILED: $g"; fail=1; }; done; }
py tools/build/r1.py;            gen gen_bonfires gen_gates gen_zones
py tools/build/r1_weepers.py;    gen gen_altars gen_zones
py tools/build/r1_maze.py;       gen gen_altars gen_zones gen_biomes
py tools/build/r1_garden.py;     gen gen_altars gen_zones
py tools/build/r1_fens.py;       gen gen_altars gen_zones gen_traps gen_contracts
py tools/build/r1_grotto.py;     gen gen_zones gen_seer gen_loot
py tools/build/r1_cemetery.py;   gen gen_zones gen_traps
py tools/build/r1_castle.py;     gen gen_bonfires gen_regions gen_traps gen_altars gen_zones gen_loot gen_biomes
py tools/build/r1_grove.py;      gen gen_zones gen_seer
py tools/build/r1_heather.py;    gen gen_zones gen_seer
py tools/build/r1_spiders.py;    gen gen_zones gen_seer
py tools/build/r1_mines.py;      gen gen_zones gen_loot gen_traders
py tools/build/r1_ogre.py;       gen gen_zones gen_seer gen_loot
py tools/build/r1_landmarks.py;  gen gen_zones gen_seer
py tools/build/r1_bands.py;      gen gen_zones gen_seer gen_loot
py tools/build/r1_contracts.py;  gen gen_contracts gen_zones gen_seer
py tools/build/r1_hollow_oak.py; gen gen_traders gen_zones gen_seer
py tools/build/r1_path_traps.py; gen gen_traps gen_loot gen_zones gen_seer
py tools/build/r2.py;            gen gen_bonfires gen_death gen_gates gen_zones gen_seer gen_elites gen_biomes
py tools/build/r2_valley.py;     gen gen_zones gen_seer
py tools/build/eyrie_build.py;   gen gen_altars gen_traders gen_zones gen_seer
py tools/build/black_water_build.py; gen gen_bonfires gen_death gen_altars gen_loot gen_zones gen_seer gen_elites gen_biomes gen_regions
py tools/build/harbor_build.py;  gen gen_bonfires gen_altars gen_traders gen_zones gen_seer gen_biomes gen_regions
py tools/build/chalice_build.py; gen gen_altars gen_zones gen_seer gen_biomes gen_regions
py tools/build/watch_build.py;   gen gen_bonfires gen_gates gen_zones gen_seer gen_regions
py tools/build/isle_build.py;    gen gen_bonfires gen_altars gen_loot gen_zones gen_seer gen_regions
py tools/build/tunnel_build.py;  gen gen_zones gen_seer
py tools/build/climb_build.py;   gen gen_bonfires gen_traps gen_zones gen_seer gen_regions
py tools/build/ice_build.py;     gen gen_loot gen_zones gen_seer
py tools/build/ebb_build.py
py tools/build/tide_build.py;    gen gen_loot gen_zones gen_seer
py tools/build/carrack_build.py; gen gen_loot gen_zones gen_seer
py tools/build/thorns_build.py;  gen gen_traps gen_loot gen_zones gen_seer
py tools/build/wayside_build.py; gen gen_traps gen_loot gen_zones gen_seer
py tools/build/r3.py;            gen gen_bonfires gen_death gen_gates gen_zones gen_seer gen_elites gen_biomes      # T-054
py tools/build/post_build.py;    gen gen_bonfires gen_loot gen_traders gen_zones gen_seer gen_regions      # T-056
py tools/build/wall_build.py;    gen gen_gates gen_zones gen_seer
py tools/build/silence_build.py; gen gen_death gen_loot gen_zones gen_seer gen_biomes      # T-057
echo "== check_gen" >> $LOG; tools/check_gen.sh >> $LOG 2>&1 || true    # the rest of the chain (its own verdict is the state below)
if [ -n "$BK" ]; then rm -rf server/build/r1 && mv "$BK/r1" server/build/r1 && rmdir "$BK"; fi
after=$(state)
if [ "$before" != "$after" ]; then
  echo "the generators changed the output in git:"; git status --short | sed 's/^/  /'
  [ $MODE = check ] && { echo "CHECK FAILED: the committed output is not the one of this world (commit it with the world, or rebuild)"; exit 1; }
else echo "places_gen: the output in git is the same as before the run"; fi
[ $fail = 0 ] || exit 1
