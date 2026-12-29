#!/bin/bash
# usage: make.sh WORKDIR NAME full|green LEAD TAIL CAPTIONS EMPH   (expects WORKDIR/NAME.wav + .json from voice.py)
set -e; cd "$(dirname "$0")"; w=$1 n=$2 m=$3
python3 animate.py $w/$n.json $w/$n-$m.json $4 $5 $m "$6" $7
rm -rf "$w/fr-$n-$m"; node render.js $w/$n-$m.json $w/fr-$n-$m
frames=$(ls $w/fr-$n-$m | wc -l)
ffmpeg -v error -y -framerate 30 -i $w/fr-$n-$m/%05d.jpg -i $w/$n.wav -af "adelay=$(python3 -c "print(int($4*1000))"),loudnorm=I=-15:TP=-1.5,apad,aresample=48000" \
 -t $(python3 -c "print($frames/30)") -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ac 2 -movflags +faststart ../$n-$m.mp4
