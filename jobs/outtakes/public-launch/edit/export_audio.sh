#!/bin/bash
# Builds both sound tracks of the launch film from the cue tables and the VO take, loudness two-pass to -14 LUFS / -1.5 dBTP.
#   edit/sfx/sfx_mix.wav  35.4 s, sound effects only (room tone bed, beat drop, silence)
#   edit/vo/vo_mix.wav    36.8 s, the voiceover over ducked effects (no bed under speech)
# Run from the job folder: bash edit/export_audio.sh
set -e
cd "$(dirname "$0")/.."
loud() {  # loud IN OUT
  local M; M=$(ffmpeg -hide_banner -i "$1" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  g() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -v error -y -i "$1" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=disabled,aresample=48000" "$2"
}
OT_DUR=35.4 python3 edit/sfx/mix.py
OT_DUR=36.8 OT_VO=1 python3 edit/sfx/mix.py
python3 edit/vo/vo_mix.py | grep -E "voice over|spread"
loud edit/sfx/sfx_raw.wav edit/sfx/sfx_mix.wav
loud edit/vo/vo_raw.wav edit/vo/vo_mix.wav
for f in edit/sfx/sfx_mix.wav edit/vo/vo_mix.wav; do
  echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) $(ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+I:' | tail -1)"
done
