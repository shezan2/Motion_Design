#!/bin/bash
# Assembles both cuts of the Telegram tutorial from the 120 fps chunk renders: 4 sub-frames averaged per output frame
# (motion blur) -> 30 fps.
#   effects cut  cache/s_0..3 (index120.html)   + edit/sfx/sfx_mix.wav -> 508 frames, 16.93 s
#   voice cut    cache/v_0..3 (index120vo.html) + edit/vo/vo_mix.wav   -> 716 frames, 23.87 s
# Run from the job folder after OT_SRC=epidemic bash edit/export_audio.sh:   bash edit/assemble.sh final v1
set -e
cd "$(dirname "$0")/.."
OUT=${1:?output folder}; V=${2:?version tag}
mkdir -p "$OUT"
cut() {  # cut PREFIX AUDIO FRAMES NAME
  printf "file '$1_0.mp4'\nfile '$1_1.mp4'\nfile '$1_2.mp4'\nfile '$1_3.mp4'\n" > cache/list_$1.txt
  ffmpeg -v error -y -f concat -safe 0 -i cache/list_$1.txt -i "$2" \
    -filter_complex "[0:v]tmix=frames=4:weights='1 1 1 1',fps=30,format=yuv420p[v]" -map "[v]" -map 1:a -frames:v $3 \
    -c:v libx264 -preset slow -crf 16 -profile:v high -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$OUT/$4"
  echo "$4: $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $OUT/$4) frames, $(ffprobe -v error -show_entries format=duration -of csv=p=0 $OUT/$4) s, $(ffmpeg -hide_banner -nostats -i $OUT/$4 -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | tr '\n' ' ')"
}
cut s edit/sfx/sfx_mix.wav 508 "outtakes-telegram-bot-9x16-$V.mp4"
cut v edit/vo/vo_mix.wav 716 "outtakes-telegram-bot-9x16-$V-vo.mp4"
