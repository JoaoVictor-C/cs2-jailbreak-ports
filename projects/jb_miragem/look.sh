#!/bin/bash
# quick pictures, two Blenders at a time:   bash look.sh OUT SAMPLES WIDTH VIEW,VIEW VIEW,VIEW ...
O="$1"; N=$2; W=$3; shift 3; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
for v in "$@"; do while [ "$(jobs -rp | wc -l)" -ge 2 ]; do wait -n; done; "$B" -b -P "$(dirname "$0")/scene.py" -- "$O" "$v" "$N" "$W" 2>&1 | grep -E "PICTURE|Error|  File|Out of memory" & done; wait
