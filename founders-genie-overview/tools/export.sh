#!/usr/bin/env bash
# Founders Genie overview film: render picture -> build sound -> loudness -> mux.
# usage: bash tools/export.sh <sfx kit folder> <version> [voiceover take]
#   with a take: voice + SFX, no music  -> final/founders-genie-overview-9x16-<version>-vo.mp4 (+ .srt)
#   without:     music + SFX, and SFX only
set -euo pipefail
cd "$(dirname "$0")/.."
KIT="$1"; V="$2"; TAKE="${3:-}"
mkdir -p cache final logs mix
# 1. picture: four parallel ranges (46.0 s = 1380 frames), joined without re-encoding
RANGES=("0 11.5" "11.5 23" "23 34.5" "34.5 46.0001")
( cd html; for r in "${RANGES[@]}"; do set -- $r; node render.mjs --out ../cache/seg_$1.mp4 --from $1 --to $2 --format jpeg --crf 14 --force > ../logs/render_$1.log 2>&1 & done; wait )
: > cache/concat.txt; for r in "${RANGES[@]}"; do set -- $r; echo "file 'seg_$1.mp4'" >> cache/concat.txt; done
ffmpeg -v error -y -f concat -safe 0 -i cache/concat.txt -c copy cache/picture.mp4
# 2. loudness: two-pass loudnorm to -14 LUFS / -2 dBTP
norm() {  # in out
  local J; J=$(ffmpeg -hide_banner -i "$1" -af loudnorm=I=-14:TP=-2.0:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  local m; m=$(echo "$J" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_i"],d["input_tp"],d["input_lra"],d["input_thresh"],d["target_offset"])')
  read -r mi mt ml mth mo <<< "$m"
  ffmpeg -v error -y -i "$1" -af "loudnorm=I=-14:TP=-2.0:LRA=11:measured_I=$mi:measured_TP=$mt:measured_LRA=$ml:measured_thresh=$mth:offset=$mo:linear=true,aresample=48000" -c:a pcm_s16le "$2"
}
# 3. mux with light film grain, master settings from reference/ozen/formats.md
enc() {  # audio out
  ffmpeg -v error -y -i cache/picture.mp4 -i "$1" -map 0:v -map 1:a -vf "noise=c0s=4:c0f=t+u,format=yuv420p" \
    -c:v libx264 -profile:v high -pix_fmt yuv420p -r 30 -crf 16 -preset slow -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$2"
}
if [ -n "$TAKE" ]; then
  python3 tools/sound.py "$KIT" --vo "$TAKE"
  norm mix/mix_vo.wav cache/mix_vo_norm.wav
  enc cache/mix_vo_norm.wav "final/founders-genie-overview-9x16-$V-vo.mp4"
else
  python3 tools/sound.py "$KIT"
  norm mix/mix.wav cache/mix_norm.wav; norm mix/sfx.wav cache/sfx_norm.wav
  enc cache/mix_norm.wav "final/founders-genie-overview-9x16-$V.mp4"
  enc cache/sfx_norm.wav "final/founders-genie-overview-9x16-$V-nomusic.mp4"
fi
ls -la final
