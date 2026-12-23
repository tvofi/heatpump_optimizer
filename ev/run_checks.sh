#!/bin/bash
# run_checks.sh <tree> <out>: the cold-restart controls and debug_replay's gate checks
cd "$1"; PYTHONPATH=tests/hastub:tests:custom_components:tools/replay python3 - > "$2" 2>&1 <<'P'
import sys, replay, debug_replay
r = (replay.cold_restart_checks() if hasattr(replay,'cold_restart_checks') else []) + debug_replay.gate_checks()
bad=[x for x in r if not x[1]]
for x in bad: print("FAIL", x[0], x[2][:300])
print(f"checks={len(r)} failed={len(bad)}")
P
