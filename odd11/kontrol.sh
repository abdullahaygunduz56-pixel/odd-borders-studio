#!/bin/bash
# kullanım: kontrol.sh cikti.jpg k1 k2 ...
o=$1; shift; args=""
for k in "$@"; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $k.mp4); echo "$k $d $(grep -o '"durum": "[A-Z]*"' $k.log 2>/dev/null)"; ffmpeg -loglevel error -y -i $k.mp4 -vf "fps=8/$d,scale=200:356,tile=8x1" -frames:v 1 s_$k.jpg; args="$args -i s_$k.jpg"; done
ffmpeg -loglevel error -y $args -filter_complex vstack=inputs=$# $o
