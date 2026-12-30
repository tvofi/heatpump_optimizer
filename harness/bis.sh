#!/bin/bash
# bis.sh GOOD BAD [--first-parent]: every commit where the plan's bill moves along the line, by halving
cd $HOME/wt/bis; mapfile -t L < <(git rev-list --reverse $3 $1..$2 -- custom_components); echo "${#L[@]} commits touch the integration"
bill() { git checkout -q "$1"; PYTHONPATH=$PWD/tests/hastub PYTHONDONTWRITEBYTECODE=1 timeout 60 python3 -W ignore $HOME/h/plan.py $PWD field -10 typical 42 18 2>&1 | sed -n 's/.*kWh \(space.* bill [0-9.]*\).*/\1/p' | head -1; }
g=$(bill $1); echo "good $g"; lo=-1; hi=$((${#L[@]}-1))
while [ $((hi-lo)) -gt 1 ]; do mid=$(((lo+hi)/2)); b=$(bill ${L[$mid]}); echo "$mid ${L[$mid]:0:10} ${b:-FAILED}"; if [ "$b" = "$g" ]; then lo=$mid; else hi=$mid; fi; done
git log -1 --format='FIRST MOVED %H %cd %p | %s' ${L[$hi]}; echo "it reads: $(bill ${L[$hi]}) ; its parent: $(bill ${L[$hi]}^)"
