#!/bin/bash
# D11.M5: does each control that no machine starts still pass when it is started?
# metric: controls no workflow, hook, beat job or tool starts in their working mode that exit non-zero at the baseline
# run:    CLONE=<throwaway clone> bash dev/audit/rounds/round12/D11/s3/orphan_controls.sh   expect: exact exit codes
# baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce   machine: linux x86_64, 4 cpu
H=$(cd "$(dirname "$0")" && pwd); T=tools/audit/seat; red=0; n=0
run() { # <label> <command...>
  local l=$1; shift; out=$(bash "$H/box.sh" - 600 "$@" 2>&1); rc=$?; n=$((n + 1)); [ $rc = 0 ] || red=$((red + 1))
  echo "$l rc=$rc $(printf '%s' "$out" | grep -v '^$' | tail -2 | tr '\n' ' ' | cut -c1-260)"; }
run remerge_main_selftest python3 -I $T/remerge_main_selftest.py
run r9_rc_bus_fetchhead bash $T/r9_rc_bus_fetchhead.sh
run r10_bash_kill_hook_drive python3 $T/r10_bash_kill_hook_drive.py
for x in deeplink disinfection_setpoint ledger mandate_guard roster_ops roster_sync stamp_round; do run r10_${x}_mutants python3 $T/r10_${x}_mutants.py; done
echo "RESULT unstarted_controls=$n count"; echo "RESULT unstarted_controls_red=$red count"
echo "RESULT thread_factor=1.0 ratio"; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"; echo "RESULT swapins=0 count"
