#!/bin/bash
# my groups, two at a time with two workers each
cd $HOME/audit-r13-baseline; export PYTHONPATH=tests/hastub VW=2
printf '%s\n' rated hybrid lift circ rescue loop | xargs -P2 -I{} bash -c 'python3 $HOME/verify-D17-1/v_coord.py {} > $HOME/verify-D17-1/logs/v_{}.log 2>&1; echo "{} rc=$?"'
