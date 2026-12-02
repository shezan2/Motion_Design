#!/bin/bash
# [Bibliothek] Kopie aus Director Showvideo 2 (html/render_mb.sh). Im html-Ordner des Projekts ausführen (render.mjs + lib/runtime.js
# aus director/templates/html-starter; runtime.js addiert window.T_OFFSET auf t). Seite muss <script src="lib/curves.js"> enthalten.
# Motion-blurred render: P passes at 240 fps, each offset by 1/(240P) s, interleaved -> 240P sub-frames/s
# (renderer caps at 240 fps); 4P averaged in ffmpeg (= 1/60 s, 180 deg shutter, no 8-bit banding), every 8P-th kept -> 30 fps.
# Fast moves need P=4 (960/s): with fewer, sharp edges show as stacked copies.
# usage: render_mb.sh <out.mp4> [from] [to] [page] [passes]
set -e
OUT=$1; FROM=${2:-0}; TO=${3:-6.8}; PAGE=${4:-index.html}; P=${5:-4}
R=$((240*P)); MIX=$((4*P)); KEEP=$((8*P)); MID=$((4*P-1))
IN=""; FC=""; L=""
for ((k=0;k<P;k++)); do
  OFF=$(python3 -c "print($k/$R)")
  sed "s#<script src=\"lib/curves.js\">#<script>window.T_OFFSET=$OFF</script><script src=\"lib/curves.js\">#" "$PAGE" > _mb_page_$k.html
  node render.mjs --page _mb_page_$k.html --out out/_mb_$k.mp4 --from $FROM --to $TO --fps 240 --crf 10 --force >/dev/null
  IN="$IN -i out/_mb_$k.mp4"; FC="$FC[$k:v]setpts=(N*$P+$k)/$R/TB[v$k];"; L="$L[v$k]"
done
ffmpeg -v error -y $IN -filter_complex "${FC}${L}interleave=nb_inputs=$P,tmix=frames=$MIX,select='eq(mod(n\,$KEEP)\,$MID)',setpts=N/30/TB" \
  -r 30 -c:v libx264 -crf 16 -pix_fmt yuv420p "$OUT"
rm -f out/_mb_*.mp4 _mb_page_*.html
echo "done $OUT"
