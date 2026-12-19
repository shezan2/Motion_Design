#!/usr/bin/env bash
# Mux the silent 120 fps picture master with each soundtrack, then make the 60 fps posting files
# (every other frame; same picture, same audio).
#   out/master-picture-120fps.mp4   <- npx remotion render ... --muted (see README)
set -euo pipefail
cd "$(dirname "$0")/.."
pic=out/master-picture-120fps.mp4
for cut in sfx vo; do
  wav=public/audio/mix_${cut}.wav
  m120=out/ozen-flow-launch-16x9-120fps-${cut}.mp4
  m60=out/ozen-flow-launch-16x9-60fps-${cut}.mp4
  ffmpeg -y -v error -i "$pic" -i "$wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$m120"
  ffmpeg -y -v error -i "$pic" -i "$wav" -map 0:v -map 1:a -vf fps=60 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -shortest -movflags +faststart "$m60"
  echo "$m120"
  echo "$m60"
done
