#!/bin/bash
# tests/entities.py whole over drive.py's union trees (the arm QUICK=1 left out of union_controls.sh). Run: bash s6_entities.sh {entry|rule|null}
cd $HOME/audit-r13-D11-s6; export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; T=$(mktemp -d); mkdir $T/tmp
UNION_TREE=$T/t EXCLUDE=budget_gate-exit,figure_lint-exit,role_pack-exit python3 dev/audit/rounds/round13/D11/s6/drive.py union $1 || exit 3
cd $T/t; TMPDIR=$T/tmp python3 tests/entities.py >$T/log 2>&1; echo "RESULT entities_rc_$1=$? count"; grep -E '^ *FAIL' $T/log | cut -c1-200; tail -2 $T/log | cut -c1-200; echo "RESULT load1=$(cut -d' ' -f1 /proc/loadavg)"
