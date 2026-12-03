#!/bin/bash
# Telegram tutorial reel: builds both sound tracks from the cue tables, loudness two-pass to -14 LUFS / -1.5 dBTP.
#   edit/sfx/sfx_mix.wav  16.93 s, sound effects only (the cut for ads)
#   edit/vo/vo_mix.wav    23.87 s, the voiceover take (one clip) over the effects, ducked under speech; no noise bed
# Run from the job folder: OT_SRC=epidemic bash edit/export_audio.sh
set -e
cd "$(dirname "$0")/.."
loud() {  # loud IN OUT TARGET_LUFS: two-pass loudnorm, a peak limiter, then passes that add back the gain the limiter took
  local M I pre=0 pass
  M=$(ffmpeg -hide_banner -i "$1" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
  g() { echo "$M" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
  local LN="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
  for pass in 1 2 3 4 5 6; do
    ffmpeg -v error -y -i "$1" -af "$LN,volume=${pre}dB,aresample=192000,alimiter=limit=0.74:attack=1:release=60:level=disabled,aresample=48000" "$2"
    I=$(ffmpeg -hide_banner -nostats -i "$2" -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1 | awk '{print $2}')
    pre=$(python3 -c "d = $3 - ($I); print(round($pre + d, 2) if abs(d) > 0.25 else 'ok')")
    if [ "$pre" = ok ]; then break; fi
  done
  echo "  $(basename $2): $I LUFS after $pass pass(es)"
  return 0
}
PYTHONDONTWRITEBYTECODE=1 python3 edit/sfx/mix.py
loud edit/sfx/sfx_raw.wav edit/sfx/sfx_mix.wav -14.2
OT_VO=1 PYTHONDONTWRITEBYTECODE=1 python3 edit/sfx/mix.py
PYTHONDONTWRITEBYTECODE=1 python3 edit/vo/vo_mix.py
loud edit/vo/vo_raw.wav edit/vo/vo_mix.wav -14.2
for f in edit/sfx/sfx_mix.wav edit/vo/vo_mix.wav; do
  echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) s $(ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tr -s ' ' | tr '\n' ' ')"
done
