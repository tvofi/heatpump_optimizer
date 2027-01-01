#!/bin/bash
# V2: every part of the verifier's own harnesses, four at a time; logs in $HOME/work/own_*.log. Run: bash v2_all.sh
cd $HOME/audit-r13-D16-s2; export PATH=$HOME/venv-ci/bin:$PATH PYTHONPATH=tests/hastub PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
run(){ n=$1; shift; python3 $HOME/verify-D16-2/"$@" > $HOME/work/own_$n.log 2>&1; echo "$n rc=$?"; }; export -f run
L=v_02_72_73_76.py; F=v_71_75.py
printf '%s\n' "closed $L closed" "1 v_01_04_74.py" "1fix v_01_04_74.py --fix" "lost $L lost" "75 $F 75" "71a $F 71a" "71b $F 71b" "71c $F 71c" "71d $F 71d" \
  "cut0 $L cut0" "cut1 $L cut1" "cut2 $L cut2" "cut3 $L cut3" | xargs -P4 -I{} bash -c 'run {}'
