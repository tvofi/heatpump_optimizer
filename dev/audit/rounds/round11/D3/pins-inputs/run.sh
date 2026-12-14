#!/bin/bash
# R11-D3-PINS-inputs mutation proof: each spec beside this file through the tracked mutant driver.
# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-inputs/run.sh [spec-name ...]
# guard_pins.json holds the 22 coordinator.py findings this group pins, each one-line patch from the D3 wave judge
# (a826f55f8c) re-located by its text at the merge base, its `old` widened by following lines until it occurs once.
# D3-wave-326b26f53972df61 is absent: its probe no longer moves at the merge base (a non-finding for the judge).
# ledger_guard_pins.json is every inventory site (tests/mutation_table.py's inventory()) of each anchor the
# tests/mutation_ledger/killed_by/ rows of this group name, as <digest>.<KIND>[.<n>]; a row is written only where
# every site of its anchor reads KILLED. mutant_run.py runs its NULL mutant first: NULL SURVIVED is the command
# passing on the unedited tree, and a KILLED line is a check failing under the patch.
set -u
here=dev/audit/rounds/round11/D3/pins-inputs
names=${*:-guard_pins ledger_guard_pins}
rc=0
for n in $names; do
  echo "== $n"
  python3 tools/audit/seat/mutant_run.py --spec "$here/$n.json" \
    --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py" || rc=1
done
exit $rc
