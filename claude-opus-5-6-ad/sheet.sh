#!/bin/bash
# Quick check shots, split over two processes. sheet.sh <out> <width> <samples> <times...>
O=$1; W=$2; N=$3; shift 3; PY=${BPY:-python3}; A=(); C=(); i=0; for t in "$@"; do if ((i++%2)); then A+=($t); else C+=($t); fi; done
$PY scene.py -- $O $W $N "${C[@]}" > $O.a.log 2>&1 & p=$!; ((${#A[@]})) && $PY scene.py -- $O $W $N "${A[@]}" > $O.b.log 2>&1; wait $p
grep -hE 'FRAME|Error|error|RAYS|HOUSES' $O.*.log | sort -u
