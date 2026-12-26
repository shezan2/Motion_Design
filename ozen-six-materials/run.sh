#!/bin/bash
# run.sh WORKDIR PYTHON METAL.npz -> out/ozen-six-materials.mp4. Resumable: finished frames are kept. METAL.npz comes from ../ozen-flow-launch/film/metal/mesh.py
set -e; cd "$(dirname "$0")"; D=$1; PY=$2; mkdir -p "$D/full" out; export SHAPES=$D/shapes.npz; [ -f "$SHAPES" ] || DASH=0,120.4 $PY shapes.py "$3" "$SHAPES"
node labels.js "$D/lb"; $PY sound.py "$D/s.wav"
for w in 0 1; do nice -n 5 $PY -W ignore render.py "$D/full" --samples 16 --frames $w:270 --step 2 > "$D/full$w.log" 2>&1 & done; wait
$PY finish.py "$D/full" "$D/lb" "$D/s.wav" out/ozen-six-materials.mp4
