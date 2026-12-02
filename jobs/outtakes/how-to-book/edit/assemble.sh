#!/bin/bash
# Assembles the reel from the 120 fps chunk renders (cache/s_0..3.mp4, html/index120.html): 4 sub-frames averaged per
# output frame (motion blur) -> 30 fps, 594 frames (19.8 s), with the sound effects mix (edit/sfx/sfx_mix.wav).
# Run from the job folder after OT_SRC=epidemic bash edit/export_audio.sh:   bash edit/assemble.sh final v1
set -e
cd "$(dirname "$0")/.."
OUT=${1:?output folder}; V=${2:?version tag}
mkdir -p "$OUT"
printf "file 's_0.mp4'\nfile 's_1.mp4'\nfile 's_2.mp4'\nfile 's_3.mp4'\n" > cache/list_s.txt
NAME="$OUT/outtakes-how-to-book-9x16-$V.mp4"
ffmpeg -v error -y -f concat -safe 0 -i cache/list_s.txt -i edit/sfx/sfx_mix.wav \
  -filter_complex "[0:v]tmix=frames=4:weights='1 1 1 1',fps=30,format=yuv420p[v]" -map "[v]" -map 1:a -frames:v 594 \
  -c:v libx264 -preset slow -crf 16 -profile:v high -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$NAME"
cp edit/sfx/sfx_mix.wav "$OUT/outtakes-how-to-book-sfx-stem-$V.wav"
echo "$(basename $NAME): $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $NAME) frames, $(ffprobe -v error -show_entries format=duration -of csv=p=0 $NAME) s"
ffmpeg -hide_banner -nostats -i "$NAME" -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | tr '\n' ' '; echo
