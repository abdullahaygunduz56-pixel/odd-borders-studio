#!/bin/bash
# Behind Pacific Lines / The Odd Borders üretim araçları — kurulum (Linux bulut makinesi)
set -e
cd "$(dirname "$0")"
pip install -q pillow pyshp shapely edge-tts yt-dlp
mkdir -p motor/veri && cd motor/veri
B=https://naciscdn.org/naturalearth/10m
for z in cultural/ne_10m_admin_0_countries cultural/ne_10m_admin_1_states_provinces physical/ne_10m_lakes; do
  f=$(basename $z); [ -f $f.shp ] || { curl -s -A map -o $f.zip $B/$z.zip && unzip -o -q $f.zip && rm $f.zip; }
done
[ -f cities500.txt ] || { curl -s -o c.zip https://download.geonames.org/export/dump/cities500.zip && unzip -o -q c.zip && rm c.zip; }
cd ../.. && python3 -c "import sys;sys.path.insert(0,'motor');import motor;print('motor hazır')"
which ffmpeg >/dev/null && echo "ffmpeg var" || echo "ffmpeg YOK: apt-get install -y ffmpeg"
