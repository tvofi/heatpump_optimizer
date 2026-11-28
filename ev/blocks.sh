#!/bin/bash
# usage: blocks.sh <tree> <outprefix>
cd $1; export PYTHONPATH=tests/hastub:.
FB="python3 tools/audit/seat/features_block.py"; P=$2
run2(){ n=$1; st="$2"; en="$3"; timeout 1500 $FB --emit-prelude $P.pre.$n "$st" "$en" > $P.emit.$n.txt 2>&1; timeout 1500 $FB --prelude "exec(open('$P.pre.$n').read())" "$st" "$en" > $P.$n.txt 2>&1; echo "rc=$?" >> $P.$n.txt; }
run2 CA "# R11-SEAM-actuation-release (ADR-004" "# ---- B14 (D7-s1-05)" &
run2 B "# ---- R11-SEAM-actuation-writes B" "# ---- R11-SEAM-actuation-writes G" &
run2 G "# ---- R11-SEAM-actuation-writes G" "# ---- The round-3 design" &
run2 G5 "# #1067 W1067-G5: the pump's own disinfection switch" "# The mode block is read live, on the same cycle" &
wait
