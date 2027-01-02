#!/bin/bash
# Hotel Miragem: check the plan, write the map, compile, check.   bash projects/jb_miragem/build.sh [good|fast|nolight]       CS2 closed. No vis, no nav.
set -o pipefail; cd "$(dirname "$0")/../.."; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_games; G=jb_miragem; L=$(mktemp -d); C="$U/content/csgo_addons/$A"
tasklist | grep -qi "^cs2.exe" && { echo "CS2 IS OPEN, not built"; exit 1; }
python projects/$G/gray.py > $L/plan & P=$!; python projects/$G/build_$G.py || exit 1; node projects/$G/miragem.sim.mjs > $L/sim || { grep FAIL $L/sim; exit 1; }; tail -1 $L/sim; # the runner works beside the compiler, its answer is read at the end
"$U/game/bin/win64/resourcecompiler.exe" -nop4 -i "$C/materials/miragem/*.vmat" "$C/models/miragem/*.vmdl" "$C/soundevents/*.vsndevts" > $L/mat 2>&1 < /dev/null || { tail -15 $L/mat; exit 1; }; grep -hE "compiled," $L/mat
s=$SECONDS; cmd //c "templates\\BUILD_MAP.bat $A $G ${1:-good}" < /dev/null > $L/build 2>&1 || { grep -iE "error|fail" $L/build | head; tail -15 $L/build; exit 1; }; echo "map seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled," $L/build | tail -3; grep -iE "warning|error" $L/build | sort | uniq -c | sort -rn | head -8
grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { grep -B2 -A2 -E "Failed to create physics|ExtrudeReplaceHull failed" $L/build | head -20; echo "SHAPES WITHOUT COLLISION"; exit 1; }
python tools/vmap.py check "$C/maps/$G.vmap" > $L/c1 2>&1 & a=$!; python tools/check_files.py $A $G > $L/c2 2>&1 & b=$!; [ "$1" = nolight ] || { python -P tools/check_light.py $A > $L/c3 2>&1 & c=$!; }; R=0; for p in $a $b $c; do wait $p || R=1; done; tail -qn 2 $L/c?; python tools/check_flicker.py "$C/maps/$G.vmap" | head -4 | cut -c1-200
ls -la "$U/game/csgo_addons/$A/maps/$G.vpk" || R=1; wait $P || { R=1; sed -n "/problems/,\$p" $L/plan; }; tail -1 $L/plan; echo "result $R"; exit $R
