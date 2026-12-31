#!/bin/bash
# Stadium test map: generate, simulate, compile, check.   bash projects/sky_islands/games/stadium/build.sh [good|fast|nolight]
# Own addon jail_sky_stadium, so CS2 may be open with another addon. It stops when the stadium itself is in use. No vis, no nav.
set -o pipefail; cd "$(dirname "$0")/../../../.."; H=projects/sky_islands/games/stadium; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_stadium; L=$(mktemp -d); C="$U/content/csgo_addons/$A"; V="$U/game/csgo_addons/$A/maps/stadium.vpk"
[ -f "$V" ] && ! mv "$V" "$V.try" 2>/dev/null && { echo "THE STADIUM IS OPEN IN CS2, not built"; exit 1; }; [ -f "$V.try" ] && mv "$V.try" "$V"
python $H/build_stadium.py || exit 1; node $H/stadium.sim.mjs > $L/sim 2>&1 & SIM=$!
run() { "$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/$1" > "$L/$2" 2>&1 < /dev/null; }
run "materials/sky_games/*.vmat" a0 & P0=$!; run "panorama/styles/custom_game/stadium.css" a1 & P1=$!; run "panorama/layout/custom_game/stadium.xml" a2 & P2=$!; run "soundevents/*.vsndevts" a3 & P3=$!; run "postprocess/*.vpost" a4 & P4=$!
bad=0; for i in 0 1 2 3 4; do p=P$i; wait ${!p} || { bad=1; echo "== files $i"; tail -12 $L/a$i; }; done; run "materials/sky_models/*.vmat" a5 && run "models/sky/*.vmdl" a6 && run "models/stadium/*.vmdl" a7 || { bad=1; echo "== models"; tail -12 $L/a[567]; }; grep -hE "compiled,|ERROR|rror:" $L/a? | sort | uniq -c | head -20
wait $SIM || { cat $L/sim; exit 1; }; echo "simulator: $(tail -1 $L/sim)"; [ $bad = 0 ] || exit 1
s=$SECONDS; cmd //c "templates\\BUILD_MAP.bat $A stadium ${1:-good}" < /dev/null > $L/build 2>&1 || { grep -iE "error|fail" $L/build | head; tail -15 $L/build; exit 1; }
echo "map seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled,|failed" $L/build | tail -4; grep -iE "warning|error" $L/build | sort | uniq -c | sort -rn | head -12
grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { echo "SHAPES WITHOUT COLLISION, do not play this"; exit 1; }
python tools/vmap.py check "$C/maps/stadium.vmap" > $L/c1 2>&1 & C1=$!; python tools/check_files.py $A stadium > $L/c2 2>&1 & C2=$!; C3=; [ "$1" = nolight ] || { python -P tools/check_light.py $A > $L/c3 2>&1 & C3=$!; }; R=0; for c in $C1 $C2 $C3; do wait $c || R=1; done; for f in $L/c1 $L/c2 $L/c3; do [ -f $f ] && tail -n 6 $f; done; python tools/check_flicker.py "$C/maps/stadium.vmap" | cut -c1-200; ls -la "$V" || R=1; echo "result $R"; exit $R
