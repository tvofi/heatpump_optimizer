#!/bin/bash
# V2: run the verifier's own slower harnesses, four at a time; logs in $HOME/work/own_*.log. Run: bash v2_all.sh
cd $HOME/audit-r13-D16-s2; export PATH=$HOME/venv-ci/bin:$PATH PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
V=$HOME/verify-D16-2
run(){ n=$1; shift; "$@" > $HOME/work/own_$n.log 2>&1; echo "$n rc=$?"; }; export -f run
printf '%s\n' "lost python3 $V/v_02_72_73_76.py" "75 python3 $V/v_71_75.py 75" "71a python3 $V/v_71_75.py 71a" "71d python3 $V/v_71_75.py 71d" "71b python3 $V/v_71_75.py 71b" "71c python3 $V/v_71_75.py 71c" | xargs -P4 -I{} bash -c 'run {}'
