#!/bin/bash
# The test room for the look: write, compile, check.   bash projects/jb_hotel_cs2/design/room.sh [good|fast|nolight]       CS2 closed. No vis, no nav.
set -o pipefail; cd "$(dirname "$0")/../../.."; U="C:/Program Files (x86)/Steam/steamapps/common/Counter-Strike Global Offensive"; C="$U/content/csgo_addons/jail_sky_games"; B="$TEMP/hotel_look_build.txt"
tasklist | grep -qi "^cs2.exe" && { echo "CS2 IS OPEN, not built"; exit 1; }
python projects/jb_hotel_cs2/design/room.py || exit 1
cmd //c "templates\\BUILD_MAP.bat jail_sky_games hotel_look ${1:-good}" < /dev/null > "$B" 2>&1 || { grep -iE "error|fail" "$B" | head; tail -15 "$B"; exit 1; }; grep -E "BUILD OK|compiled," "$B" | tail -2; grep -iE "warning|error" "$B" | sort | uniq -c | sort -rn | head -8
python tools/vmap.py check "$C/maps/hotel_look.vmap" | tail -2; python tools/check_files.py jail_sky_games hotel_look | tail -3; python tools/check_flicker.py "$C/maps/hotel_look.vmap" | head -6 | cut -c1-220; ls -la "$U/game/csgo_addons/jail_sky_games/maps/hotel_look.vpk"
