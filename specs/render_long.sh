#!/bin/bash
# Rendu d'un Grand Quiz par morceaux de 60 s (reprise possible), puis assemblage avec la piste son complète.
# Usage : specs/render_long.sh quiz_gq1.json sortie/gq1
set -e
export PYTHONHASHSEED=0
Q=$1; OUT=$2; mkdir -p "$OUT"
DUR=$(python3 -c "
import json
q=json.load(open('$Q'))
if q.get('format')=='lives': from engine.timeline_lives import LivesTimeline as LongTimeline
else: from engine.timeline_long import LongTimeline
class R:
    def texture(self,*a): pass
print(LongTimeline(q, R()).duration)")
N=$(python3 -c "import math;print(math.ceil($DUR/60))")
for ((k=0;k<N;k++)); do
  P=$(printf "%s/part_%02d.mp4" "$OUT" $k)
  [ -f "$P" ] && continue
  S=$((k*60)); E=$(python3 -c "print(min($DUR, $(( (k+1)*60 ))))")
  QF_SAMPLES=${QF_SAMPLES:-0} python3 make_video.py "$Q" --long --start $S --end $E --out "$P.tmp.mp4" && mv "$P.tmp.mp4" "$P"
done
echo "tous les morceaux sont prets"
