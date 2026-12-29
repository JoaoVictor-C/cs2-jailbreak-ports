#!/bin/bash
# Build a test map, start CS2, take pictures of it.   bash projects/sky_islands/games/pictures/pictures.sh wipeout OUT_FOLDER [good|fast|nobuild]
# VIEWS=FILE: another list of views, faster when only one thing changed.
# OUT_FOLDER/sheet.jpg = all views of GAME.txt, OUT_FOLDER/fps = the same with HUD and frames per second. It closes only the CS2 that it started itself, and leaves the new one open.
cd "$(dirname "$0")/../../../.." || exit 1; G=$1; O=$(cygpath -m "$(realpath -m "$2")"); S="$(cygpath -u "$TEMP")/sky_pictures"; mkdir -p "$S" "$O"; V=${VIEWS:-projects/sky_islands/games/pictures/$G.txt}; [ -f "$V" ] || { echo "no views: $V"; exit 1; }; A=jail_sky_games; B="build.sh $G"; [ "$G" = chess ] && { A=jail_sky_chess; B=chess/build.sh; }; [ "$G" = stadium ] && { A=jail_sky_stadium; B=stadium/build.sh; }; case $G in longjump|bhop|dropper|surf|roulette|casino|maze|gartic) A=jail_sky_classics; B="classics.sh $G";; esac        # the board games and the stadium have their own addon
MY=$(cat "$S/pid" 2>/dev/null); console() { timeout "$1" python tools/cs2_console.py "${@:2}"; }
if [ "$3" != nobuild ]; then
  if [ -n "$MY" ] && tasklist //FI "PID eq $MY" | grep -qi cs2.exe; then console 15 .5 "r_drawpanorama 1" "cl_drawhud 1" "r_drawviewmodel 1" "cl_firstperson_legs 1" "cl_showfps 0" "noclip 0" "disconnect" > /dev/null 2>&1; powershell -NoProfile -Command "\$p = Get-Process -Id $MY; [void]\$p.CloseMainWindow(); if (-not \$p.WaitForExit(25000)) { 'still open' }"; fi
  bash projects/sky_islands/games/$B "${3:-good}" > "$S/build.txt" 2>&1 || { tail -15 "$S/build.txt"; exit 1; }; tail -4 "$S/build.txt"
  powershell -NoProfile -Command "(Start-Process -FilePath 'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\cs2.exe' -ArgumentList '-addon $A -tools -steam -retail -insecure -netconport 29000' -PassThru).Id" | tr -d '\r\n ' > "$S/pid"
  for i in $(seq 40); do console 6 .3 "echo hi" 2>&1 | grep -q hi && break; sleep 2; done; sleep 8
fi
console 60 1 "map_workshop $A $G" "wait 16" "sv_cheats 1" "mp_warmup_end" "jointeam 2 1" "wait 2" "god" "noclip 1" "mp_roundtime 60" "mp_ignore_round_win_conditions 1" > "$S/con" 2>&1; grep -a "$G: .* problem" "$S/con"
mapfile -t W < <(tr -d '\r' < "$V")
timeout 110 python tools/cs2_shots.py "$O" "${W[@]}" --before "r_drawpanorama 0" "cl_drawhud 0" "r_drawviewmodel 0" "cl_firstperson_legs 0" | tail -1
[ "$(ls "$O"/*.jpg | grep -v sheet | xargs -d "\n" md5sum | cut -c1-32 | sort -u | wc -l)" -lt "${#W[@]}" ] && echo "WARNING: some pictures are the same, CS2 did not draw (window behind others?)"
timeout 40 python tools/cs2_shots.py "$O/fps" "${W[@]:0:3}" --before "r_drawpanorama 1" "cl_drawhud 1" "cl_showfps 1" | tail -1
console 15 .5 "r_drawpanorama 1" "cl_drawhud 1" "r_drawviewmodel 1" "cl_firstperson_legs 1" "cl_showfps 0" > /dev/null 2>&1
