#!/bin/bash
cd /home/user/heatpump_optimizer
H=b13b2d0b9c145a9a8945fcc3efb7421fd979a3b8
for m in NULL M17 M18 R1_noOnGreen R2_headredcls R3_landcls R4_mandatecls R5_carryrc R6_nofetch R7_onmain R8_greenwait R9_onlyignored R10_nosha R11_verdictmatch R12_fourapproval R13_carriedcls R14_ongreenguard R16_preflightpass R17_mainmovedcls R18_readmitnoop; do
 ( W=$HOME/mut/wt-$m; git worktree add -q --detach $W $H >/dev/null 2>&1; cd $W
   python3 $HOME/mut/muts.py $m tools/audit/seat/merge_train.py || { echo "$m APPLYFAIL"; exit; }
   timeout 900 python3 tools/audit/seat/merge_train.py --self-test > $HOME/mut/$m.log 2>&1; rc=$?
   echo "$m rc=$rc $(tail -1 $HOME/mut/$m.log) $(grep -c '^  FAIL' $HOME/mut/$m.log)" ) &
done; wait
