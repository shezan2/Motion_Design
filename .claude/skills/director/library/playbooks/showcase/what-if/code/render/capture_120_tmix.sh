#!/bin/bash
# BIBLIOTHEK (what-if): echte Bewegungsunschärfe für eine HTML/three.js-Szene (Pixel-Welt, Pinnwand).
# Genau die Befehlskette aus der Session vom 26./27.11. (Projekt What If): Seite mit 120 fps rendern (jedes Bild eine reine
# Funktion von t), dann je 4 Unterbilder in ffmpeg mitteln (tmix=frames=4) und jedes 4. behalten -> 30 fps.
# 4 Unterbilder decken das ganze 1/30-s-Intervall ab = 360°-Verschluss (durchgehende Wischspur, kein Stottern).
# Für sehr schnelle Fahrten (scharfe Kanten als gestapelte Kopien) die 240·P-Variante nehmen: render_mb_240xP.sh.
# usage: capture_120_tmix.sh <html-ordner> <von_s> <bis_s> <ausgabe_ordner_png>
# BRAUCHT: node + puppeteer-core (package.json) + Chrome, ffmpeg.
set -e
HTML=$1; FROM=$2; TO=$3; OUT=$4; TMP=$(mktemp -d)
( cd "$HTML" && node render.mjs --out "$TMP/pxr.mp4" --from "$FROM" --to "$TO" --fps 120 --frames-dir "$TMP/pxr" --force )
F0=$(ls "$TMP/pxr" | head -1 | sed 's/f_0*//; s/\.png//')          # erstes Bild = round(FROM*120)
mkdir -p "$OUT"
ffmpeg -v error -y -framerate 120 -start_number "$F0" -i "$TMP/pxr/f_%06d.png" \
  -vf "tmix=frames=4,select='not(mod(n+1\,4))'" -vsync 0 -start_number $((F0 / 4)) "$OUT/pxo_%04d.png"
echo "30-fps-Bilder in $OUT (Nummer = Videobild @30 fps); Zwischenordner $TMP"
