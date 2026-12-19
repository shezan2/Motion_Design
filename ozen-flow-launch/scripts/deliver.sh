#!/usr/bin/env bash
# Make the 60 fps posting file from the 120 fps master (every other frame; same picture, same audio).
set -euo pipefail
cd "$(dirname "$0")/.."
in=out/ozen-flow-launch-16x9-120fps.mp4
out=out/ozen-flow-launch-16x9-60fps.mp4
ffmpeg -y -v error -i "$in" -vf fps=60 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 256k "$out"
echo "$out"
