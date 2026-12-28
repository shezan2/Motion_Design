#!/bin/bash
# run.sh WORKDIR TEXDIR PYTHON SHAPES.npz FONT.ttf -> out/ozen-recap-2026.mp4. Resumable: finished frames are kept.
set -e; cd "$(dirname "$0")"; D=$1; PY=$3; export SHAPES=$4; mkdir -p "$D/full" "$D/lb" out; node labels.js "$D/lb"; $PY sound.py "$D/s.wav"
for w in 0 1; do nice -n 5 $PY -W ignore anim.py "$D/full" "$2" "$5" --samples ${SAMPLES:-16} --frames $w:720 --step 2 > "$D/full$w.log" 2>&1 & done; wait
$PY finish.py "$D/full" "$D/lb" "$D/s.wav" out/ozen-recap-2026.mp4
