#!/bin/bash
# 74 taken apart: smoothing alone, and a house with hot water
cd "$HOME/audit-r13-D0-s1" || exit 1
export PYTHONPATH=tests/hastub V=$HOME/verify-D0-1 PY=$HOME/venv-ci/bin/python3
HINGE_ONLY=1 $PY $V/v2_loop.py 74 winter_extreme > $V/logs/q/loop74h_ext.log 2>&1 &
DHW=1 $PY $V/v2_loop.py 74 winter_extreme > $V/logs/q/loop74dhw_ext.log 2>&1 &
wait
