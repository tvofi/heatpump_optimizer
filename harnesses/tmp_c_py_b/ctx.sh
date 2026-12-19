#!/bin/bash
# usage: ctx.sh N... (row numbers of chunk) prints code context
S=/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad; W=$S/wt
B=${B:-6}; A=${A:-6}
for n in "$@"; do
  IFS=$'\t' read -r u l k t < <(sed -n "${n}p" $S/ledger/c_py_b)
  f=${u%%#*}
  echo "=== $n $f:$l"
  s=$((l-B)); [ $s -lt 1 ] && s=1
  sed -n "${s},$((l+A))p" $W/$f
done
