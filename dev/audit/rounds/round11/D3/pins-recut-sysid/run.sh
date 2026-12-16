#!/bin/bash
# R11-RECUT-sysid mutation proof, the six #3921 survivors R11-D3-PINS-sysid left: the spec beside this file through the tracked mutant driver.
# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-recut-sysid/run.sh
# Every spec entry is one wave finding's one-line patch (D3 wave judge, a826f55f8c), re-located at
# main by its text inside the finding's enclosing function, its `old` widened by neighbouring lines
# until it occurs once; mutant_run.py runs its NULL mutant first. A KILLED line is a pin failing under
# the patch; the NULL line SURVIVED is tests/guard_pins.py passing on the unedited tree.
set -u
here=dev/audit/rounds/round11/D3/pins-recut-sysid
python3 tools/audit/seat/mutant_run.py --spec "$here/guard_pins.json" \
  --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"
