#!/bin/bash
# resumable: finished frames are skipped. usage: render_all.sh <step>
cd "$(dirname "$0")"; export STEP=${1:-1}
for seg in A B; do pids=(); for w in 0 1 2 3; do nice -n 5 ../bl/bin/python film.py $seg 1920 12 plates/$seg $w 4 >> plates_$seg$w.log 2>&1 & pids+=($!); done; wait "${pids[@]}"; done
echo "A $(ls plates/A | grep -vc tmp)/349 B $(ls plates/B | grep -vc tmp)/315"; grep -hE "Traceback|^[A-Za-z]*Error" plates_*.log | head
