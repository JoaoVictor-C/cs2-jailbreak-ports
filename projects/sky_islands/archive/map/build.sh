#!/bin/bash
# Builds sky_base without Hammer's window (Hammer switches vis and nav on by itself):   bash projects/sky_islands/archive/map/build.sh [good|fast|nolight]
# CS2 and Hammer may stay open, but the map sky_base must not be loaded in the GAME. Waits up to 25 minutes for a running Hammer build of this map. Never changes the .vmap
set -o pipefail; cd "$(dirname "$0")/../../../.."; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; A=jail_sky_islands; M=sky_base; L=$(mktemp -d)
running() { powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='resourcecompiler.exe'\" | Where-Object { \$_.CommandLine -match '$M.vmap' }).Count" | tr -d '\r\n '; }
for i in $(seq 150); do n=$(running); [ "$n" = 0 ] && break; [ $i = 1 ] && echo "waiting for the Hammer build to end"; sleep 10; done; [ "$(running)" = 0 ] || { echo "HAMMER IS STILL BUILDING, nothing done"; exit 1; }
echo "start $(date +%T)"; s=$SECONDS
cmd //c "templates\\BUILD_MAP.bat $A $M ${1:-good}" < /dev/null > $L/build 2>&1 || { grep -iE "error|fail" $L/build | head; tail -15 $L/build; exit 1; }
echo "build seconds $((SECONDS-s))"; grep -E "BUILD OK|compiled,|failed" $L/build | tail -4; grep -iE "warning|error" $L/build | sort | uniq -c | sort -rn | head -12
grep -qE "Failed to create physics|ExtrudeReplaceHull failed" $L/build && { grep -B2 -A2 -E "Failed to create physics|ExtrudeReplaceHull failed" $L/build | head -20; echo "SHAPES WITHOUT COLLISION, do not play this"; exit 1; }
python tools/check_files.py $A $M > $L/c1 2>&1 & C1=$!; C2=; [ "$1" = nolight ] || { python -I tools/check_light.py $A > $L/c2 2>&1 & C2=$!; }
R=0; for c in $C1 $C2; do wait $c || R=1; done; for f in $L/c1 $L/c2; do [ -f $f ] && tail -4 $f; done; ls -la "$U/game/csgo_addons/$A/maps/$M.vpk" || R=1; exit $R
