#!/bin/bash
# V1 re-run of the finders' light harnesses, three at a time. Run: bash v1_quick.sh ; logs in $HOME/work/v1/
# Each harness once as stated, once under its perturbation or null arm.
export PYTHONPATH=tests/hastub; O=$HOME/work/v1; mkdir -p $O
r(){ n=$1 t=$2; shift 2; ( cd $HOME/audit-r13-D11-s$t && s=$(date +%s); env "$@" >$O/$n.log 2>&1; echo "$n rc=$? $(( $(date +%s)-s ))s load1=$(cut -d' ' -f1 /proc/loadavg)" ); }
export -f r; export O
D=dev/audit/rounds/round13/D11
xargs -P3 -I{} bash -c '{}' <<X
r hook0 6 python3 $D/s6/hook_verdicts.py
r hook1 6 WIRED=1 python3 $D/s6/hook_verdicts.py
r rotabs0 6 python3 $D/s6/rot_absent.py
r rotabs1 6 GUARD=1 python3 $D/s6/rot_absent.py
r rotl0 6 python3 $D/s6/rot_lines.py
r rotl1 6 METRIC=coordinator_attrs python3 $D/s6/rot_lines.py
r vac0 6 python3 $D/s6/vacuous_args.py
r vac1 6 GUARD=1 python3 $D/s6/vacuous_args.py
r ngt0 7 python3 $D/s7/nightly_fail_open.py
r ngt1 7 python3 $D/s7/nightly_fail_open.py --pipefail
r ngt2 7 python3 $D/s7/nightly_fail_open.py --nofault
r rec0 7 python3 $D/s7/record_summary.py
r rec1 7 python3 $D/s7/record_summary.py --no-coe
X
echo ALLDONE
