#!/bin/bash
# V2 for D14-s2-75. Metric: wall seconds and outcome of the nightly's own P2 self-test against ratchet.py's 900 s limit.
. $HOME/verify-D14-3/lib.sh; C=$HOME/work/cp75; mk $C; cd $C
s=$(date +%s); python3 tests/class_ratchet.py --self-test P2 > out.txt 2>&1; echo "RESULT self_test_P2 rc=$? secs=$(( $(date +%s)-s )) load1=$(cut -d' ' -f1 /proc/loadavg) cpu_children=$(times | tail -1)"; tail -n 12 out.txt | cut -c1-300
