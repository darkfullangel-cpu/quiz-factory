#!/bin/bash
# Assemble et finit un Grand Quiz : specs/finalize_long.sh <clé> <dossier des morceaux>
set -e
k=$1; D=$2
grep -q "tous les morceaux" sortie/render_$k.log
for f in $D/part_??.mp4; do echo "file '$PWD/$f'"; done > $D/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $D/list.txt -i $D/part_00.mp4.tmp_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest $D/full.mp4
python3 specs/deglitch.py $D/full.mp4 publish/$k.mp4 --wh 1920x1080
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 publish/$k.mp4)
BR=$(python3 -c "print(int(95*8*1000*1000/$DUR/1000*0.985-192))")
echo "débit web $BR k"
ffmpeg -v error -y -i publish/$k.mp4 -c:v libx265 -preset fast -b:v ${BR}k -maxrate $((BR*3))k -bufsize $((BR*4))k -tag:v hvc1 -pix_fmt yuv420p -x265-params log-level=error -c:a aac -b:a 192k -movflags +faststart publish/${k}_web.mp4
for o in publish/$k.mp4 publish/${k}_web.mp4; do ffmpeg -v error -i $o -f null - && echo "décodage OK $o $(stat -c %s $o)"; done
ffmpeg -hide_banner -i publish/${k}_web.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,nb_frames -of compact publish/${k}_web.mp4
echo FINI
