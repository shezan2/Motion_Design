#!/usr/bin/env bash
# tools/build.sh [voice.wav]  → final/pay-app-explainer.mp4, cover.jpg. PY = python with numpy, scipy, pyloudnorm
set -euo pipefail; cd "$(dirname "$0")/.."; PY=${PY:-python3}; W=$(mktemp -d)
node tools/render.mjs "$W/pic.mp4" 30 4; $PY tools/mix.py "$W/pic.json" "$W/mix.wav" "$@"
ffmpeg -v error -y -i "$W/pic.mp4" -i "$W/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart final/pay-app-explainer.mp4
cp "$W/pic.json" final/timeline.json; rm -r "$W"; ls -la final
