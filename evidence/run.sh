#!/bin/bash
cd /home/user/heatpump_optimizer
H=1ce14cdedade21353eab5e6faba1abf7f0545e9a
for m in NULL M17 M18 R1_noOnGreen R2_headredcls R3_landcls R4_mandatecls R5_carryrc R6_nofetch R7_onmain R8_greenwait R9_onlyignored R10_nosha R11_verdictmatch R12_fourapproval R13_carriedcls; do
 ( W=$HOME/mut/wt-$m; git worktree add -q --detach $W $H >/dev/null 2>&1; cd $W
   python3 $HOME/mut/muts.py $m tools/audit/seat/merge_train.py || { echo "$m APPLYFAIL"; exit; }
   timeout 600 python3 tools/audit/seat/merge_train.py --self-test > $HOME/mut/$m.log 2>&1; rc=$?
   echo "$m rc=$rc $(tail -1 $HOME/mut/$m.log) $(grep -c '^  FAIL' $HOME/mut/$m.log)" ; git diff --stat | tail -1 ) &
done; wait
