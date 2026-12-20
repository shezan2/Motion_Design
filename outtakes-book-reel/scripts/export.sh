#!/usr/bin/env bash
# Render picture once per format at 120 fps, then mux both sound mixes and make 60 fps social copies.
#   bash scripts/export.sh            (both formats)
#   bash scripts/export.sh Book-16x9  (one format)
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="${REMOTION_CHROME:-/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell}"
IDS="${1:-Book-16x9 Book-9x16}"
python3 scripts/mix.py
mkdir -p out/video out/final
for f in vo sfx; do  # two-pass loudnorm to -14 LUFS, -1 dBTP (social standard)
  J=$(ffmpeg -hide_banner -i out/audio/mix_$f.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
  get() { echo "$J" | python3 -c "import sys,json;print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -y -v error -i out/audio/mix_$f.wav -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true" -ar 48000 -c:a pcm_s16le out/audio/final_$f.wav
done
for ID in $IDS; do
  tag=$([ "$ID" = "Book-16x9" ] && echo 16x9 || echo 9x16)
  npx remotion render "$ID" "out/video/$tag-120.mp4" --muted --codec=h264 --crf=15 --x264-preset=slow \
    --concurrency=4 --browser-executable="$CHROME" --log=error
  for f in vo sfx; do
    ffmpeg -y -v error -i "out/video/$tag-120.mp4" -i out/audio/final_$f.wav -map 0:v -map 1:a -c:v copy \
      -c:a aac -b:a 256k -shortest -movflags +faststart "out/final/outtakes-book-$tag-$f-120fps.mp4"
    ffmpeg -y -v error -i "out/final/outtakes-book-$tag-$f-120fps.mp4" -vf fps=60 -c:v libx264 -preset slow -crf 16 \
      -pix_fmt yuv420p -c:a copy -movflags +faststart "out/final/outtakes-book-$tag-$f-60fps.mp4"
  done
done
ls -la out/final
