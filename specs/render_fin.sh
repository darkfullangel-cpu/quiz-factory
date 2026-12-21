#!/bin/bash
# Rendu + finition du lot du 25 au 31/12 (reprise possible : saute les vidéos déjà finies)
cd "$(dirname "$0")/.."
declare -A TH=([gta6b]="GTA 6" [legendes]="Légendes du foot" [francegeo]="La France" [hp]="Harry Potter" [records]="Records du monde" [dessins]="Dessins animés" [rapnoms]="Rap FR")
for k in gta6b legendes francegeo hp records dessins rapnoms; do
  [ -f publish/${k}_yt.mp4 ] && continue
  [ -f sortie/$k.mp4 ] || python3 make_video.py quiz_$k.json --out sortie/$k.mp4 || exit 1
  specs/finalize.sh $k sortie/$k.mp4 "${TH[$k]}" || exit 1
  echo "=== $k TERMINÉ"
done
echo "LOT TERMINÉ"
