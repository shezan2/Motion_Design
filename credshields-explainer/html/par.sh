#!/usr/bin/env bash
# par.sh <out.mp4> [fmt] [jobs] — render film.html in parallel chunks, then join losslessly (same encoder settings)
set -euo pipefail
OUT=$(realpath -m "$1"); FMT=${2:-port}; JOBS=${3:-4}; DUR=30
PAGE=film.html; [ "$FMT" = land ] && PAGE=film-land.html
TMP=$(mktemp -d "${TMPDIR:-/tmp}/cs-par.XXXX"); : > "$TMP/list.txt"
for ((k=0;k<JOBS;k++)); do
  A=$(python3 -c "print(round($DUR*$k/$JOBS*30)/30)"); B=$(python3 -c "print(round($DUR*($k+1)/$JOBS*30)/30)")
  node render.mjs --page "$PAGE" --from "$A" --to "$B" --out "$TMP/c$k.mp4" > "$TMP/log$k.txt" 2>&1 &
  echo "file '$TMP/c$k.mp4'" >> "$TMP/list.txt"
done
wait
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/list.txt" -c copy -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=nb_frames -of csv=p=0 "$OUT"
rm -rf "$TMP"
