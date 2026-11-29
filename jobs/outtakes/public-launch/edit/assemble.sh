#!/bin/bash
# Assembles the two cuts of the launch film from the 120 fps chunk renders (cache/s_0..3.mp4):
# 4 sub-frames averaged per output frame (motion blur) -> 30 fps master, then
#   the sound-effects cut (35.4 s, edit/sfx/sfx_mix.wav) and the voiceover cut (36.8 s, edit/vo/vo_mix.wav).
# Run from the job folder after bash edit/export_audio.sh:   bash edit/assemble.sh preview/v07 v6
set -e
cd "$(dirname "$0")/.."
OUT=${1:?preview folder}; V=${2:?version tag}
mkdir -p "$OUT"
printf "file 's_0.mp4'\nfile 's_1.mp4'\nfile 's_2.mp4'\nfile 's_3.mp4'\n" > cache/list_s.txt
ffmpeg -v error -y -f concat -safe 0 -i cache/list_s.txt \
  -filter_complex "[0:v]tmix=frames=4:weights='1 1 1 1',fps=30,format=yuv420p[v]" -map "[v]" -c:v libx264 -preset slow -crf 16 cache/master_36s8.mp4
# the sound-effects cut ends at 35.4 s = 1062 frames: encoded straight from the chunks (first generation), frame-exact
ffmpeg -v error -y -f concat -safe 0 -i cache/list_s.txt -i edit/sfx/sfx_mix.wav \
  -filter_complex "[0:v]tmix=frames=4:weights='1 1 1 1',fps=30,format=yuv420p[v]" -map "[v]" -map 1:a -frames:v 1062 \
  -c:v libx264 -preset slow -crf 16 -c:a aac -b:a 256k -movflags +faststart "$OUT/outtakes-launch-clients-9x16-$V.mp4"
# the voiceover cut is the whole master (1104 frames), video copied untouched
ffmpeg -v error -y -i cache/master_36s8.mp4 -i edit/vo/vo_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart \
  "$OUT/outtakes-launch-clients-9x16-$V-vo.mp4"
cp edit/sfx/sfx_mix.wav "$OUT/outtakes-launch-sfx-stem-$V.wav"
cp edit/vo/outtakes-launch-vo-v2.srt "$OUT/"
for f in "$OUT"/outtakes-launch-clients-9x16-$V*.mp4; do
  echo "$(basename $f): $(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 $f) frames, $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) s"
done
