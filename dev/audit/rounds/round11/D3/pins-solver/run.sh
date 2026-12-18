#!/bin/bash
# R11-D3-PINS-solver mutation proof: each spec beside this file through the tracked mutant driver.
# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-solver/run.sh [A B C D E F G]
# Every spec entry is one wave finding's one-line patch (D3 wave judge, a826f55f8c), its `old` widened
# by neighbouring lines until it occurs once; mutant_run.py runs its NULL mutant first. A KILLED line is
# a pin failing under the patch; the NULL line SURVIVED is the same command passing on the unedited tree.
set -u
here=dev/audit/rounds/round11/D3/pins-solver
rc=0
for n in ${*:-A B C D E F G}; do
  echo "== $n"
  python3 tools/audit/seat/mutant_run.py --spec "$here/$n.json" \
    --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py" || rc=1
done
exit $rc
