#!/bin/bash
# sound.sh <out.wav> : cues -> mix -> gentle limiter. PY = python with numpy/scipy
cd "$(dirname "$0")"; PY=${PY:-python3}; $PY cues.py && $PY mix.py cues.json /tmp/_mix.wav --lib sounds --events events.json --quant 12 --len 36 --gain 9 | tail -1
ffmpeg -v error -y -i /tmp/_mix.wav -af "volume=1.5dB,alimiter=limit=0.72:attack=1:release=80:level=false" -ar 48000 -c:a pcm_s24le "$1"; rm /tmp/_mix.wav
