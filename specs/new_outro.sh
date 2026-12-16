#!/bin/bash
# Usage : specs/new_outro.sh <cle>
# Refait seulement la conclusion d'une vidéo déjà finalisée (publish/<cle>.mp4 et _yt.mp4) :
# rendu de la conclusion, passe finale (deglitch + netteté), raccord image exacte, nouvelle piste audio complète.
set -e
k=$1
O=$(python3 -c "
import json,sys;sys.path.insert(0,'.')
from engine.render import Renderer;from engine.timeline import Timeline
tl=Timeline(json.load(open('quiz_$k.json')),Renderer(64,64,cache='cache'),compact=True,voiced=True);print(tl.outro_start)" | tail -1)
N0=$(python3 -c "print(15+int($O*30))")
echo "$k : conclusion à $O s, raccord après l'image $N0"
mkdir -p sortie publish/avant_site
[ -f publish/avant_site/$k.mp4 ] || cp publish/$k.mp4 publish/avant_site/$k.mp4
[ -f publish/avant_site/${k}_yt.mp4 ] || cp publish/${k}_yt.mp4 publish/avant_site/${k}_yt.mp4
python3 make_video.py quiz_$k.json --start $O --out sortie/${k}_outro.mp4
python3 specs/deglitch.py sortie/${k}_outro.mp4 sortie/${k}_outro_dg.mp4 --yt sortie/${k}_outro_dg_yt.mp4
for v in "" "_yt"; do
  if [ -z "$v" ]; then MR=9M; BS=18M; else MR=11M; BS=22M; fi
  ffmpeg -v error -y -i publish/avant_site/${k}${v}.mp4 -i sortie/${k}_outro_dg${v}.mp4 -i sortie/${k}_outro_mix.wav \
    -filter_complex "[0:v]trim=end_frame=$N0,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v];[2:a]adelay=500:all=1[au]" \
    -map "[v]" -map "[au]" -c:v libx264 -preset faster -tune animation -crf 15 -profile:v high -pix_fmt yuv420p -maxrate $MR -bufsize $BS -r 30 \
    -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest publish/${k}${v}.mp4
  ffmpeg -v error -i publish/${k}${v}.mp4 -f null - && echo "décodage OK publish/${k}${v}.mp4"
done
ffprobe -v error -show_entries format=duration -of csv=p=0 publish/$k.mp4
ffmpeg -hide_banner -i publish/$k.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
rm -f sortie/${k}_outro.mp4
echo "fini $k"
