#!/bin/bash
set -e
cd "$(dirname "$0")/en"
python3 tts.py
rm -rf frames && python3 render2.py
python3 mix2.py
ffmpeg -y -loglevel error -framerate 24 -i frames/%05d.png -i mix2.wav -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -b:a 192k -shortest ../video_EN.mp4
echo "Hazir: video_EN.mp4"
