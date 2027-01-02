#!/bin/bash
# all own models of all areas (after a change in finer_blender.py or a material), 2 areas side by side (more fight for the graphics card), about 8 minutes.   bash projects/jb_miragem/look/build_models.sh [AREA ...]     problems and sizes: TEMP/miragem_look/models_AREA.txt
cd "$(dirname "$0")"; A=${@:-rooms restaurant palmcourt lobby cellars salon casino halls lake mine baths front north horizon}
T="$(cygpath -m "$TEMP")/miragem_look"; echo $A | tr ' ' '\n' | xargs -P 2 -I{} sh -c "python models_build.py {} > '$T/models_{}.txt' 2>&1; r=\$?; [ \$r = 0 ] && echo {} ok || echo {} FAILED"
grep -hE "PROBLEM|Error|BUDGET" "$T"/models_*.txt | cut -c1-200
