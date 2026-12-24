#!/bin/bash
# bash render_all.sh <python with bpy> <frames dir> <width> <samples> [jobs=4]   Finished frames are skipped, so it can be re-run after a stop.
cd "$(dirname "$0")"; PY=$1 O=$2 W=$3 SP=$4 J=${5:-4}; mkdir -p "$O"
$PY - <<'P' | xargs -P "$J" -L 1 env THREADS=1 "$PY" film.py "$O" "$W" "$SP" 2>&1 | grep --line-buffered -E "DONE|Error|line [0-9]"
C = [0, 84, 216, 348, 480, 612, 816]; jobs = []
for n in range(1, 7):
    f = list(range(max(0, C[n - 1] - 3), min(816, C[n] + 3))); jobs += [(n, f[i:i + 35]) for i in range(0, len(f), 35)]
for n, f in sorted(jobs, key=lambda j: j[0] not in (3, 4)): print(n, 1, ','.join(f'{x / 24:.4f}' for x in f))
P
