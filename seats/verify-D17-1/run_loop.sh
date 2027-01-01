#!/bin/bash
cd $HOME/audit-r13-baseline; VW=4 PYTHONPATH=tests/hastub python3 $HOME/verify-D17-1/v_coord.py loop > $HOME/verify-D17-1/logs/v_loop.log 2>&1
