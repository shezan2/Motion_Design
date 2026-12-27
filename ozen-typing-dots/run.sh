#!/bin/bash
# run.sh WORKDIR PYTHON SHAPES.npz FONT.ttf -> out/ozen-typing-dots.mp4. Resumable: finished frames are kept. FONT is Geist Bold as a plain ttf, for the stone k.
set -e; cd "$(dirname "$0")"; D=$1; PY=$2; export SHAPES=$3; mkdir -p "$D/full" "$D/lb" out; node labels.js "$D/lb"; $PY sound.py "$D/s.wav"
for w in 0 1; do nice -n 5 $PY -W ignore anim.py "$D/full" "$4" --samples ${SAMPLES:-20} --frames $w:360 --step 2 > "$D/full$w.log" 2>&1 & done; wait
$PY finish.py "$D/full" "$D/lb" "$D/s.wav" out/ozen-typing-dots.mp4
