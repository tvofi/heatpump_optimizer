#!/bin/bash
# runm.sh <tree> <out> <timeout>: lines "mutant|check|check.." on stdin, three at a time
cd $1; export OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub GOLDEN_MODE=drift GOLDEN_REF=a5b4956115a9a399e00bf0a157b2f22779569653
rm -rf $2; mkdir -p $2; i=0
while IFS= read -r l; do i=$((i+1)); printf '%s\0%s\0' "$i" "$l"; done | xargs -0 -n2 -P3 bash -c 'IFS="|" read -ra a <<< "$2"; timeout '$3' python3 $HOME/out/slice.py "${a[@]}" > '$2'/$(printf %02d $1) 2>'$2'/err$1; echo "   [rc $?] $2" | cut -c1-120 >> '$2'/$(printf %02d $1)' _
cat $2/[0-9]*
