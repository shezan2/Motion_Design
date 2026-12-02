#!/usr/bin/env bash
# Regenerates the two self-made test clips that were removed from the bundle to keep it under the 30 MB upload limit.
# Same properties as listed in manifest.json. Writes into generated/ next to this script; never overwrites.
set -euo pipefail
cd "$(dirname "$0")/generated"
[ -e motion_pattern_9x16_60fps.mp4 ] || ffmpeg -v error -f lavfi -i "testsrc2=size=1080x1920:rate=60:duration=10" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 motion_pattern_9x16_60fps.mp4
[ -e pauses_0.8s_2.3s.wav ] || ffmpeg -v error -f lavfi \
  -i "aevalsrc=0.062*sin(2*PI*220*t)*(between(t\,1\,3.2)+between(t\,4\,6.5)+between(t\,8.8\,11)):s=48000:d=12" \
  -ac 1 -c:a pcm_s16le pauses_0.8s_2.3s.wav
ls -la
