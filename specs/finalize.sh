#!/bin/bash
# Usage : specs/finalize.sh <cle> <fichier mp4 brut> "<THÈME pour la miniature>"
# -> contrôle qualité, miniature, passe finale unique (deglitch + miniature + netteté + HQ), version YouTube 1440p
set -e
k=$1; f=$2
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$f"
ffmpeg -hide_banner -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
COV=""
if [ -n "$3" ]; then
  python3 miniatures/bg_auto.py $k && python3 miniatures/thumb.py D miniatures/bg_$k.png "$3" publish/${k}_miniature.jpg
  COV=""  # 21/12/2026 : plus de miniature en première image (demande de l'utilisateur), la miniature reste un fichier à part
fi
python3 specs/deglitch.py "$f" publish/$k.mp4 $COV --yt publish/${k}_yt.mp4
for o in publish/$k.mp4 publish/${k}_yt.mp4; do ffmpeg -v error -i $o -f null - && echo "decodage OK $o"; done
ffmpeg -v error -y -ss 2.5 -i publish/$k.mp4 -frames:v 1 -q:v 3 publish/${k}_cover.jpg
ffmpeg -v error -y -i publish/$k.mp4 -vf "fps=1/6,scale=270:-1,tile=6x2" -frames:v 1 controle/planche_$k.jpg
echo "fini $k"
