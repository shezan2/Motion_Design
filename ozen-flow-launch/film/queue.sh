#!/bin/bash
# film/queue.sh OUTDIR SIZE NAME  -> renders both looks in resumable segments, three at a time, and joins them
set -e; D=$1; SIZE=$2; N=$3; H=$(cd "$(dirname "$0")" && pwd); mkdir -p "$D"
M="0:105 105:180 180:250 250:320 320:441 441:720 720:885 885:1095 1095:1230"; F="0:410 410:820 820:1230"
{ for r in $M; do echo "metal $r"; done; for r in $F; do echo "flat $r"; done; } | xargs -P3 -L1 bash -c 'l=$3; a=${4%:*}; b=${4#*:}; o=$0/$1_${l}_$(printf %04d $a).mp4; [ -f $o ] || nice -n 5 node '"$H"'/render.js --look $l --size $2 --from $a --to $b --out $o' "$D" "$N" "$SIZE"
for l in metal flat; do ls "$D"/${N}_${l}_[0-9]*.mp4 | grep -v part | sed "s/.*/file '&'/" > "$D/$N$l.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$D/$N$l.txt" -c copy "$D/video_${N}_$l.mp4"; done; echo joined
