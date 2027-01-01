#!/bin/sh
# by-hand arms, from a private copy of the tree without ._* metadata files, as a one-commit git checkout
cd "$HOME/work/d6/tree" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub:tests:custom_components
S=dev/audit/rounds/round13/D6/s10
python3 $S/count_scan.py > "$HOME/work/d6/scan.out" 2>"$HOME/work/d6/scan.err"
python3 $S/count_scan.py --perturb > "$HOME/work/d6/scanp.out" 2>"$HOME/work/d6/scanp.err"
cat "$HOME/work/d6/scan.out" "$HOME/work/d6/scanp.out"; echo SCAN-DONE
export PYTHONPATH=tests/hastub
python3 $S/run_probes.py > "$HOME/work/d6/probes.out" 2>"$HOME/work/d6/probes.err"
grep RESULT "$HOME/work/d6/probes.out"; echo HAND-DONE
