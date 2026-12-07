#!/bin/bash
# usage: mut.sh <name> <python-snippet editing files in cwd>
cd /tmp/claude-0/rev4104/wt
name=$1; shift
git checkout -q -- .
python3 -c "$1"
git diff --stat | tail -1
for t in tests/features_surface.py tests/config_flow_steps.py; do PYTHONPATH=tests/hastub timeout 230 python3 $t > /tmp/claude-0/rev4104/ev/mut-$name-$(basename $t .py).txt 2>&1; echo "$name $t rc=$?"; done
git checkout -q -- .
