#!/bin/bash
# Countryballs video kit - kurulum (Linux/Mac/WSL). ffmpeg ve Python 3.10+ gerekir.
set -e
cd "$(dirname "$0")"
pip install pillow numpy soundfile piper-tts kokoro-onnx
mkdir -p models geo
HF=https://huggingface.co/rhasspy/piper-voices/resolve/main/tr/tr_TR/dfki/medium
curl -L -o models/tr_TR-dfki-medium.onnx $HF/tr_TR-dfki-medium.onnx
curl -L -o models/tr_TR-dfki-medium.onnx.json $HF/tr_TR-dfki-medium.onnx.json
KR=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -L -o models/kokoro-v1.0.onnx $KR/kokoro-v1.0.onnx
curl -L -o models/voices-v1.0.bin $KR/voices-v1.0.bin
NE=https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson
curl -L -o geo/countries50.geojson $NE/ne_50m_admin_0_countries.geojson
curl -L -o geo/land10.geojson $NE/ne_10m_land.geojson
echo "Kurulum tamam."
