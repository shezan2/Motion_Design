#!/bin/bash
# metal/run.sh WORKDIR PYTHON  -> the ray-traced film, widescreen then vertical. Resumable: finished frames are kept.
set -e; D=$1; PY=$2; H=$(cd "$(dirname "$0")/.." && pwd); mkdir -p "$D"; cd "$H"
[ -f "$D/metal.npz" ] || $PY metal/mesh.py "$D/metal.npz"
for v in "wide 1920x1080 widescreen" "tall 1080x1920 vertical"; do set -- $v
  [ -f "$D/calls_$1.json" ] || node metal/calls.js $2 "$D/calls_$1.json" > /dev/null
  nice -n 5 $PY -W ignore metal/trace.py --mesh "$D/metal.npz" --calls "$D/calls_$1.json" --out "$D/$1" --samples 24 > "$D/$1.log" 2>&1
  printf '0 410\n410 820\n820 1230\n' | xargs -P3 -L1 bash -c '[ -f $0/$1_$3.mp4 ] || node render.js --look metal --metal $0/$1 --calls $0/calls_$1.json --size $2 --from $3 --to $4 --out $0/$1_$3.mp4' "$D" $1 $2
  for s in 0 410 820; do echo "file '$D/$1_$s.mp4'"; done > "$D/$1.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$D/$1.txt" -c copy "$D/video_$1_real.mp4"; ./finish.sh "$D" $1 real ozen-flow-metal-$3; touch "$D/$1.done"
done
