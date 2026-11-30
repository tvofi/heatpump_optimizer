#!/bin/bash
# R11-D3-PINS-fabric mutation proof: each spec beside this file through the tracked mutant driver.
# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-fabric/run.sh [spec-name ...]
# guard_pins.json holds the 34 coordinator.py findings (part C), each one-line patch from the D3 wave judge
# (a826f55f8c) with its `old` widened by neighbouring lines until it occurs once. features_surface.json holds the
# 13 fabric_learning.py findings (part F) plus two equivalent-edit null controls (CTRL_eqconst, CTRL_comment),
# which must read SURVIVED. mutant_run.py runs its NULL mutant first; a KILLED line is a check failing under
# the patch, and NULL SURVIVED is the same command passing on the unedited tree.
set -u
here=dev/audit/rounds/round11/D3/pins-fabric
cmd_of() {
  case $1 in
    guard_pins) echo "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py";;
    features_surface) echo "env PYTHONPATH=tests/hastub python3 tests/features_surface.py";;
  esac
}
names=${*:-guard_pins features_surface}
rc=0
for n in $names; do
  echo "== $n"
  python3 tools/audit/seat/mutant_run.py --spec "$here/$n.json" --cmd "$(cmd_of "$n")" || rc=1
done
exit $rc
