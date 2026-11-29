#!/bin/bash
# Builds both sound tracks of the launch film from the cue tables and the VO take, loudness two-pass to -14 LUFS / -1.5 dBTP.
#   edit/sfx/sfx_mix.wav  32.63 s, sound effects only (room tone bed, beat drop, silence)
#   edit/vo/vo_mix.wav    34.03 s, the voiceover over ducked effects (no bed under speech)
# Run from the job folder: bash edit/export_audio.sh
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
OT_DUR=32.633 python3 edit/sfx/mix.py
OT_DUR=34.0333 OT_VO=1 python3 edit/sfx/mix.py
python3 edit/vo/vo_mix.py | grep -E "voice over|spread"
loud edit/sfx/sfx_raw.wav edit/sfx/sfx_mix.wav -14.2
loud edit/vo/vo_raw.wav edit/vo/vo_mix.wav -14.2
for f in edit/sfx/sfx_mix.wav edit/vo/vo_mix.wav; do
  echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) $(ffmpeg -hide_banner -nostats -i $f -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+I:' | tail -1)"
done
