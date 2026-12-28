#!/bin/bash
# Contrôle de fichiers finaux : décodage, format, sonie, blocs noirs, planche
for f in "$@"; do n=$(basename $f .mp4); ffmpeg -v error -i $f -f null -; echo "$n $(ffprobe -v error -select_streams v -show_entries stream=width,height,color_transfer,bit_rate:format=duration -of csv=p=0 $f | tr '\n' ' ') $(ffmpeg -hide_banner -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I:|Peak:)' | tail -2 | tr -s ' \n' ' ') $(python3 specs/deglitch.py $f 2>&1 | tail -1 | cut -c1-90)"
ffmpeg -v error -y -i $f -vf "fps=1/2.6,scale=216:-1,tile=12x2" -frames:v 1 controle/a_$n.jpg; done
