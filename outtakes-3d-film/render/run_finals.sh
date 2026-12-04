#!/bin/bash
# final renders, then finishing passes; each step resumes if restarted
P=/tmp/claude-0/s/721032317945/scratchpad/bvenv/bin/python
R=/home/user/Motion_Design/outtakes-3d-film
cd $R/edit/3d
for fmt in portrait landscape; do
  $P scene.py -- --format $fmt --out $R/render/$fmt --scale 0.75 --samples 10 >> $R/render/$fmt.log 2>&1
  if [ $fmt = portrait ]; then tag=9x16; else tag=16x9; fi
  $P $R/edit/comp/comp.py --format $fmt --frames $R/render/$fmt --audio $R/edit/sound/sfx_mix.wav \
     --out $R/final/outtakes-stories-told-through-frames-$tag.mp4 >> $R/render/comp_$fmt.log 2>&1
  echo "$fmt done $(date)" >> $R/render/status.txt
done
