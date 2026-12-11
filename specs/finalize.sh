#!/bin/bash
# Usage : specs/finalize.sh <cle> <fichier mp4> "<THÈME pour la miniature>"  -> contrôle qualité + copie dans publish/
set -e
k=$1; f=$2
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact "$f"
ffmpeg -v error -i "$f" -f null - && echo "decodage OK"
ffmpeg -hide_banner -i "$f" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
python3 specs/deglitch.py "$f" publish/$k.mp4   # retire les images à rectangle noir
f=publish/$k.mp4
# miniature (modèle D « Affiche ») en première image : 3e argument = thème écrit dessus
if [ -n "$3" ]; then
  python3 miniatures/bg_auto.py $k && python3 miniatures/thumb.py D miniatures/bg_$k.png "$3" publish/${k}_miniature.jpg && specs/add_cover.sh $k
fi
ffmpeg -v error -y -ss 2.5 -i "$f" -frames:v 1 -q:v 3 publish/${k}_cover.jpg
ffmpeg -v error -y -i "$f" -vf "fps=1/6,scale=270:-1,tile=6x2" -frames:v 1 controle/planche_$k.jpg
echo "fini $k"
