#!/bin/bash
# closed loops of 72 and 74 at the settings nearer a shipped install
cd "$HOME/audit-r13-D0-s1" || exit 1
export PYTHONPATH=tests/hastub
V=$HOME/verify-D0-1; PY=$HOME/venv-ci/bin/python3
CYC=0.5 $PY $V/v2_loop.py 72 winter_typical winter_cold buf750 > $V/logs/q/loop72c05_typ.log 2>&1
PK=15 $PY $V/v2_loop.py 74 winter_extreme > $V/logs/q/loop74p15_ext.log 2>&1
PK=15 $PY $V/v2_loop.py 74 winter_typical > $V/logs/q/loop74p15_typ.log 2>&1
