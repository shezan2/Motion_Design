#!/usr/bin/env bash
# Holt CC-BY-Testmaterial (Blender Foundation) und schneidet kurze Ausschnitte.
# Namensnennung steht in test-material/CREDITS.md und muss mit ausgeliefert werden.
set -euo pipefail
cd "$(dirname "$0")/../test-material"
mkdir -p external
TMP=$(mktemp -d)
fetch() { # url start dauer ziel
  curl -fL --retry 3 -o "$TMP/src.mp4" "$1"
  ffmpeg -v error -y -ss "$2" -i "$TMP/src.mp4" -t "$3" -c:v libx264 -crf 22 -c:a aac -b:a 160k "external/$4" </dev/null
  rm -f "$TMP/src.mp4"
}
# Tears of Steel 720p: Dialogszene im Labor
fetch "http://ftp.nluug.nl/pub/graphics/blender/demo/movies/ToS/tears_of_steel_720p.mov" 00:01:30 40 tears_of_steel_excerpt.mp4
# Big Buck Bunny 1080p (liegt nur als ZIP vor)
curl -fL --retry 3 -o "$TMP/bbb.zip" "https://download.blender.org/demo/movies/BBB/bbb_sunflower_1080p_30fps_normal.mp4.zip"
unzip -q -o "$TMP/bbb.zip" -d "$TMP"
ffmpeg -v error -y -ss 00:01:00 -i "$(find "$TMP" -name '*.mp4' | head -1)" -t 30 -c:v libx264 -crf 22 -c:a aac -b:a 160k external/big_buck_bunny_excerpt.mp4 </dev/null
rm -rf "$TMP"
ls -la external
