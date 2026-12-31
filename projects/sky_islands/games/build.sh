#!/bin/bash
# Test map of one game: generate, simulate, compile, check.   bash projects/sky_islands/games/build.sh colors [good|fast|nolight]
# The map must be closed in Hammer (without saving) and not loaded in the game. No vis, no nav.
set -o pipefail; cd "$(dirname "$0")/../../.."; G=$1; [ -f "projects/sky_islands/games/$G/build_$G.py" ] || { echo "which game?"; exit 1; }
U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_games; L=$(mktemp -d); C="$U/content/csgo_addons/$A"
tasklist | grep -qi "^cs2.exe" && { echo "CS2 IS OPEN, not built"; exit 1; }
python projects/sky_islands/games/$G/build_$G.py || exit 1
node projects/sky_islands/games/$G/$G.sim.mjs > $L/sim 2>&1 & SIM=$!
n=0; P=(); for f in "materials/sky_games/*.vmat" "panorama/styles/custom_game/$G.css" "panorama/layout/custom_game/$G.xml" "soundevents/*.vsndevts" "postprocess/*.vpost" "sounds/$G/*.wav" "sounds/$G/song/*.mp3" $([ $G = under_feathers ] && echo "maps/scripts/uf_*.js"; [ $G = district2 ] && echo "maps/scripts/d2_*.js panorama/styles/custom_game/d2_*.css panorama/layout/custom_game/d2_*.xml models/sky/ink*.vmdl"; [ $G = district1 ] && echo "maps/scripts/d1_*.js panorama/styles/custom_game/d1_*.css panorama/layout/custom_game/d1_*.xml"; [ $G = hub ] && echo "maps/scripts/world_*.js materials/chess/w_*.vmat materials/chess/sky.vmat panorama/styles/custom_game/chess.css panorama/layout/custom_game/chess.xml"); do compgen -G "$C/$f" > /dev/null || continue; "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/$f" > $L/a$n 2>&1 < /dev/null & P+=($!); n=$((n+1)); done
bad=0; for i in "${!P[@]}"; do wait ${P[$i]} || { bad=1; echo "== files $i"; tail -15 $L/a$i; }; grep -hE "compiled,|ERROR|rror:" $L/a$i; done
[ $G = jails ] && { "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/models/monsters/*.vmdl" "$C/models/dragon/head.vmdl" > $L/monsters 2>&1 < /dev/null || { bad=1; tail -15 $L/monsters; }; grep -hE "compiled,|ERROR|rror:" $L/monsters; }          # they are made by monsters/models.sh
if compgen -G "$C/models/$G/*.vmdl" > /dev/null; then "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/models/$G/*.vmdl" > $L/models 2>&1 < /dev/null || { bad=1; echo "== models"; tail -15 $L/models; }; grep -hE "compiled,|ERROR|rror:" $L/models; fi        # after the materials: a model compiles its materials too
[ $G = district1 ] && { "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/models/stadium/*.vmdl" > $L/stadium 2>&1 < /dev/null || { bad=1; tail -15 $L/stadium; }; grep -hE "compiled,|ERROR|rror:" $L/stadium; }          # the ball of the stadium
wait $SIM || { cat $L/sim; exit 1; }; echo "simulator: $(tail -1 $L/sim)"; [ $bad = 0 ] || exit 1
s=$SECONDS; cmd //c "templates\\BUILD_MAP.bat $A $G ${2:-good}" < /dev/null > $L/build 2>&1 || { grep -iE "error|fail" $L/build | head; tail -15 $L/build; exit 1; }
echo "map seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled,|failed" $L/build | tail -4; grep -iE "warning|error" $L/build | sort | uniq -c | sort -rn | head -12
grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { grep -B2 -A2 -E "Failed to create physics|ExtrudeReplaceHull failed" $L/build | head -20; echo "SHAPES WITHOUT COLLISION, do not play this"; exit 1; }
python tools/vmap.py check "$C/maps/$G.vmap" > $L/c1 2>&1 & C1=$!; python tools/check_files.py $A $G > $L/c2 2>&1 & C2=$!; C3=; [ "$2" = nolight ] || { python -P tools/check_light.py $A > $L/c3 2>&1 & C3=$!; }
R=0; for c in $C1 $C2 $C3; do wait $c || R=1; done; for f in $L/c1 $L/c2 $L/c3; do [ -f $f ] && tail -5 $f; done; python tools/check_flicker.py "$C/maps/$G.vmap" | cut -c1-200        # only a warning: many of them are hidden
ls -la "$U/game/csgo_addons/$A/maps/$G.vpk" || R=1; echo "result $R"; exit $R
