#!/bin/bash
S=/tmp/claude-0/-home-user-heatpump-optimizer/f92ed413-98f5-54e3-b929-e836dfaf741f/scratchpad
HP=/tmp/claude-0/wt-head
for end in base head; do
 W=/tmp/claude-0/wt-$end; cd $W; o=$S/h-$end; mkdir -p $o
 export PYTHONPATH=tests/hastub:.
 timeout 1200 python3 dev/audit/rounds/round11/D16/s1/cells.py --no-gates > $o/cells.txt 2>&1; echo "rc=$?" >> $o/cells.txt
 timeout 1200 python3 dev/audit/rounds/round11/D12/s3/repairs_surfaces.py > $o/repairs.txt 2>&1; echo "rc=$?" >> $o/repairs.txt
 timeout 1200 python3 $HP/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/timing.py > $o/timing.txt 2>&1; echo "rc=$?" >> $o/timing.txt
 timeout 1200 python3 $HP/dev/audit/harnesses/r11_actuation_ported.py --no-switch dev/audit/rounds/round11/D16/s2/timing.py > $o/timing_noswitch.txt 2>&1; echo "rc=$?" >> $o/timing_noswitch.txt
 timeout 1200 python3 $HP/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/D16/s2/timing.py --phases 1 > $o/timing_p1.txt 2>&1; echo "rc=$?" >> $o/timing_p1.txt
 for f in D16/s2/disinfect.py D16/s2/effect.py sweep/N-stale-step-actuation/harness/probe_peak_guard.py D16/s3/m6_restore.py; do n=$(basename $f .py); timeout 1200 python3 $HP/dev/audit/harnesses/r11_actuation_ported.py dev/audit/rounds/round11/$f > $o/$n.txt 2>&1; echo "rc=$?" >> $o/$n.txt; done
 timeout 1200 python3 $HP/dev/audit/harnesses/r11_full_draw_lift.py > $o/fulldraw.txt 2>&1; echo "rc=$?" >> $o/fulldraw.txt
 timeout 1200 python3 $HP/dev/audit/harnesses/r11_actuation_lost_writes.py > $o/lost.txt 2>&1; echo "rc=$?" >> $o/lost.txt
 timeout 1200 python3 $HP/dev/audit/harnesses/r11_actuation_lost_writes.py --double fake > $o/lostnull.txt 2>&1; echo "rc=$?" >> $o/lostnull.txt
done
echo done > $S/harn.done
