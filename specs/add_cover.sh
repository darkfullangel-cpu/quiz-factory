#!/bin/bash
# Ajoute la miniature en première image (0,5 s) : specs/add_cover.sh <clé>  (publish/<clé>.mp4 + publish/<clé>_miniature.jpg)
k=$1; src=publish/$k.mp4; out=sortie/${k}_cover.mp4
ffmpeg -v error -y -loop 1 -framerate 30 -t 0.5 -i publish/${k}_miniature.jpg -f lavfi -t 0.5 -i anullsrc=r=48000:cl=stereo -i $src \
 -filter_complex "[0:v]scale=1080:1920,format=yuv420p,setsar=1[c];[2:v]setsar=1[v];[c][1:a][v][2:a]concat=n=2:v=1:a=1[ov][oa]" \
 -map "[ov]" -map "[oa]" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart $out && mv $out $src && echo "$k ok"
