#!/bin/bash
# Full render 0-59.5 s with final SFX mix (09.11.): 120 fps -> 4-frame motion blur -> 30 fps, then audio from mix2.py
set -e
cd "$(dirname "$0")/../html"
node render.mjs --page index_3d.html --out out/_FULL_120.mp4 --from 0 --to 59.5 --fps 120 --scale 1 --crf 12 --force
ffmpeg -loglevel error -y -i out/_FULL_120.mp4 -vf "tmix=frames=4,fps=30" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p out/_FULL_30.mp4
cd ../edit
python3 mix2.py cues_all.json ../html/out/_FULL_30.mp4 /tmp/_full_mix.mp4 0 59.5
ffmpeg -loglevel error -y -i ../html/out/_FULL_30.mp4 -i /tmp/_full_mix.mp4 -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest ../final/Director_Showcase_v64_SFX.mp4
rm -f /tmp/_full_mix.mp4 ../html/out/_FULL_120.mp4
ffmpeg -hide_banner -i ../final/Director_Showcase_v64_SFX.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
echo DONE
