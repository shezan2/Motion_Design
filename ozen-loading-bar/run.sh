#!/bin/bash
# run.sh WORKDIR PYTHON SHAPES.npz -> out/ozen-loading-bar.mp4. Resumable: finished frames are kept. SHAPES.npz comes from ../ozen-six-materials/shapes.py (DASH=0,120.4)
set -e; cd "$(dirname "$0")"; D=$1; PY=$2; export SHAPES=$3; mkdir -p "$D/full" "$D/lb" out; node labels.js "$D/lb"
$PY -W ignore -c "import bar as B, numpy as np; np.savez('$D/motion.npz', pct=B.PCT, x=B.FX, v=B.FV); np.save('$D/lb/num.npy', B.NUM)" > /dev/null; $PY sound.py "$D/motion.npz" "$D/s.wav"
for w in 0 1; do nice -n 5 $PY -W ignore render.py "$D/full" --samples ${SAMPLES:-24} --frames $w:360 --step 2 > "$D/full$w.log" 2>&1 & done; wait
$PY finish.py "$D/full" "$D/lb" "$D/s.wav" out/ozen-loading-bar.mp4
