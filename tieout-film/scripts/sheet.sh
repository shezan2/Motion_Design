#!/bin/bash
# contact sheet: scripts/sheet.sh <name> <times> [scale] [cols]
[ -z "$REMOTION_CHROME" ] && export REMOTION_CHROME=$(ls /opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell 2>/dev/null | head -1)
rm -rf out/stills; node scripts/stills.mjs "$2" "${3:-0.34}" 2>&1 | grep -iE "error|throw" ; montage out/stills/*.jpg -tile "${4:-4}x" -geometry +6+6 "out/$1.jpg"
