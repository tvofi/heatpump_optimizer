#!/bin/bash
# cpu_rows.sh <repeats>: the three red rows and three others, one process at a time on an otherwise idle box: CPU seconds of each solve, variants interleaved
for i in $(seq "$1"); do for tv in old:old fix:merged fix:late1 fix:early1 fix:early1late1 fix:early2; do t=${tv%%:*}; v=${tv##*:}; cd "$HOME/w/$t"
VARIANT=$v python3 $HOME/res/harness/trace_runs.py /dev/null winter/tariff+cycle winter/tariff+pv+cycle winter/pv winter/tariff winter_extreme/2z/dhw 2>&1 | grep ' obj ' | sed "s/^/$v /" >> $HOME/res/cpu.txt; done; done; touch $HOME/done-cpu
