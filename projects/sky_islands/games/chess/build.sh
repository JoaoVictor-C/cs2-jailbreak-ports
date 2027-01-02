#!/bin/bash
# Chess test map: generate, simulate, compile, check.   bash projects/sky_islands/games/chess/build.sh [good|fast|nolight]
# In jail_sky_games like all other games since 2027-01-01, so CS2 must be closed. No vis, no nav.
set -o pipefail; cd "$(dirname "$0")/../../../.."; H=projects/sky_islands/games/chess; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_games; L=$(mktemp -d); C="$U/content/csgo_addons/$A"; V="$U/game/csgo_addons/$A/maps/chess.vpk"
tasklist | grep -qi "^cs2.exe" && { echo "CS2 IS OPEN, not built"; exit 1; }
python $H/build_chess.py || exit 1; node $H/chess.sim.mjs > $L/sim 2>&1 & SIM=$!
run() { "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/$1" > "$L/$2" 2>&1 < /dev/null; }
run "materials/chess/*.vmat" a0 & P0=$!; run "materials/sky_games/*.vmat" a1 & P1=$!; run "panorama/styles/custom_game/chess.css" a2 & P2=$!; run "panorama/layout/custom_game/chess.xml" a3 & P3=$!; run "sounds/chess/*.wav" a4 & P4=$!; run "soundevents/*.vsndevts" a5 & P5=$!; run "postprocess/*.vpost" a6 & P6=$!
bad=0; for i in 0 1 2 3 4 5 6; do p=P$i; wait ${!p} || { bad=1; echo "== files $i"; tail -12 $L/a$i; }; done; run "materials/sky_models/*.vmat" a9 && run "models/sky/*.vmdl" a8 || { bad=1; echo "== own models"; tail -12 $L/a8 $L/a9; }; run "models/chess/*.vmdl" a7 || { bad=1; echo "== models"; tail -12 $L/a7; }; grep -hE "compiled,|ERROR|rror:" $L/a? | sort | uniq -c | head -20
wait $SIM || { cat $L/sim; exit 1; }; echo "simulator: $(tail -1 $L/sim)"; [ $bad = 0 ] || exit 1
s=$SECONDS; cmd //c "templates\\BUILD_MAP.bat $A chess ${1:-good}" < /dev/null > $L/build 2>&1 || { grep -iE "error|fail" $L/build | head; tail -15 $L/build; exit 1; }
echo "map seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled,|failed" $L/build | tail -4; grep -iE "warning|error" $L/build | sort | uniq -c | sort -rn | head -12
grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { echo "SHAPES WITHOUT COLLISION, do not play this"; exit 1; }
python tools/vmap.py check "$C/maps/chess.vmap" > $L/c1 2>&1 & C1=$!; python tools/check_files.py $A chess > $L/c2 2>&1 & C2=$!; R=0; for c in $C1 $C2; do wait $c || R=1; done; tail -n 8 $L/c1 $L/c2; ls -la "$V" || R=1; echo "result $R"; exit $R
