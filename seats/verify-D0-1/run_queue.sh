#!/bin/bash
# one job per line, three at once: "<name> <script> <args>"; logs in logs/q/<name>.log
cd $HOME/audit-r13-D0-s1; export PYTHONPATH=tests/hastub V=$HOME/verify-D0-1
xargs -P 3 -L 1 bash -c 'n=$0; s=$1; shift; $HOME/venv-ci/bin/python3 $V/$s "$@" > $V/logs/q/$n.log 2>&1 || echo "FAILED $n"' < "$1"
