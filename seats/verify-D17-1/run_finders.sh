#!/bin/bash
# V1: re-run every finder harness with its flags, 4 at a time. Usage: bash run_finders.sh
L=$HOME/verify-D17-1/logs; cd $HOME/audit-r13-baseline; export L PYTHONPATH=tests/hastub
R=dev/audit/rounds/round13/D17; export R
cat <<Q | xargs -P4 -I{} bash -c 'set -- {}; n=$1; shift; s=$(date +%s); python3 $R/"$@" >$L/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s" | tee -a $L/index.txt'
s1-01 s1/k_hybrid_dhw.py
s1-02 s1/n_circ.py
s1-03 s1/h_lift.py
s1-04 s1/c3b_rescue.py --summer
s1-04hh s1/c3b_rescue.py --half-hour
s1-05 s1/t_zones.py
s2-01 s2/loop_return.py
s2-01fix s2/loop_return.py --fix
s1-71 s1-twin/f_assistant_source_error_clobbered.py
s1-72 s1-twin/f_room_source_rated_kw_no_stored_cap.py
s1-73 s1-twin/f_heat_meter_sees_dhw_thermal_power.py
s2-71 s2-twin/f71_unit_scale.py
s2-72 s2-twin/f72_wood_probe_leak.py
s2-73 s2-twin/f73_dhw_disabled_validation.py
Q
echo ALLDONE
