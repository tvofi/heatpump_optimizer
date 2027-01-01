#!/bin/bash
# verify-D10-2: D10-s3-71 and D10-s2-74 test-gap mutations: does tests/doc_claims.py notice (m1) untyped_requirements=0 -> 7 in quality_scale.yaml,
# (m2) README "Sensors (62 total)" -> 61, (ctl) qs_py_typed_files=1 -> 7 (a guarded anchor; must fail)? Prints failing-check counts.
# Each arm is a throwaway git repo of its own, because doc_claims.py calls git ls-files.
# Run from the repo root: bash $HOME/verify-D10-2/v_gate_gaps.sh <ci python>. Expected base=m1=m2, ctl=base+1. Machine: linux x86_64, 4 CPU.
PY=$1; W=$(mktemp -d); SRC=$PWD
arm(){ n=$1; mkdir $W/$n; tar cf - --exclude='._*' . | tar xf - -C $W/$n; cd $W/$n; git init -q . ; git add -A -f . >/dev/null 2>&1; git -c user.name=v -c user.email=v@example.invalid commit -qm x; [ -n "$2" ] && { sed -i "$2" "$3"; cmp -s "$3" "$SRC/$3" && echo "ARM $n DID NOT MUTATE"; }
 PYTHONPATH=tests/hastub $PY tests/doc_claims.py > $W/$n.txt 2>&1; echo "RESULT doc_claims_exit_$n=$? code; failing=$(grep -cE '^ *(FAIL|✗|not ok)' $W/$n.txt)"; grep -E '^ *(FAIL|✗|not ok)' $W/$n.txt | head -4 | cut -c1-200; tail -1 $W/$n.txt | cut -c1-200; }
Q=custom_components/heatpump_optimizer/quality_scale.yaml
(arm base) & (arm m1 's/untyped_requirements=0/untyped_requirements=7/' $Q) & (arm m2 's/Sensors (62 total)/Sensors (61 total)/' README.md) & (arm ctl 's/qs_py_typed_files=1/qs_py_typed_files=7/' $Q) & wait
for a in m1 m2 ctl; do echo "NEW FAILS in $a:"; diff <(grep -E "^ *FAIL" $W/base.txt|cut -c1-90|sort) <(grep -E "^ *FAIL" $W/$a.txt|cut -c1-90|sort)|grep "^>"; done
echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg) load"
