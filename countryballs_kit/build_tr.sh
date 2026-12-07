#!/bin/bash
# Turkce videoyu uretir: tr/lines.json -> seslendirme -> kareler -> ses miksi -> mp4
set -e
cd "$(dirname "$0")/tr"
python3 tts_tr.py
rm -rf frames && python3 render_tr.py
python3 mix2.py
ffmpeg -y -loglevel error -framerate 24 -i frames/%05d.png -i mix2.wav -c:v libx264 -pix_fmt yuv420p -crf 20 -c:a aac -b:a 192k -shortest ../video_TR.mp4
echo "Hazir: video_TR.mp4"
