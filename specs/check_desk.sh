#!/bin/bash
# Contrôle d'un Short au pupitre : décodage, son, taille, blocs noirs, planche
for k in "$@"; do for f in publish/$k.mp4 publish/${k}_yt.mp4; do ffmpeg -v error -i $f -f null - && ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height -of csv=p=0 $f | tr '\n' ' '; done
ffmpeg -hide_banner -i publish/$k.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2 | tr '\n' ' '
python3 specs/deglitch.py publish/$k.mp4 | cut -c1-200
ffmpeg -v error -y -i publish/$k.mp4 -vf "fps=1/2.6,scale=216:-1,tile=12x2" -frames:v 1 controle/v2_$k.jpg; done
