#!/bin/bash
# scripts/build.sh v1 [redraw ranges, e.g. 0-2,13-15.5]  -> out/riptab_v1.mp4
set -e; cd "$(dirname "$0")/.."
python3 scripts/audio.py /tmp/mix_$1.wav & node scripts/render.mjs /tmp/pic_$1.mp4 30 $2; wait
D=$(node -p "require('fs').readFileSync('src/timeline.json','utf8').match(/duration\": ([\d.]+)/)[1]")
ffmpeg -v error -y -i /tmp/pic_$1.mp4 -i /tmp/mix_$1.wav -t $D -c:v copy -c:a aac -b:a 224k -movflags +faststart out/riptab_$1.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 out/riptab_$1.mp4
ffmpeg -hide_banner -i out/riptab_$1.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
