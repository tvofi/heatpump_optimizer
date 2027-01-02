#!/bin/bash
for s in structure features_dhw features_model features_cycle harness_headers features_actuation features_surface; do timeout 3000 python3 tests/$s.py > ../out/c_$s.txt 2>&1; echo "$s rc $? $(grep -E 'checks|passed|FAIL' ../out/c_$s.txt | tail -2 | tr '\n' ' ' | cut -c1-240)"; done
python3 tests/closure.py no-copies 2>&1 | tail -2; echo "no-copies rc $?"
python3 tests/env_drift.py --all 2>&1 | tail -6
