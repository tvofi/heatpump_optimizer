#!/bin/bash
# the finder's own closed loop of D0-s1-01, evidence cell, its flat twin and winter_typical
cd "$HOME/audit-r13-D0-s1" || exit 1
export PYTHONPATH=tests/hastub
printf '%s\n' winter_extreme flat winter_typical | xargs -P 2 -I{} sh -c '$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/dhw_loop.py {}/winter_mild/single-zone/dhw/plain/24h > $HOME/verify-D0-1/logs/q/finderloop_{}.log 2>&1'
