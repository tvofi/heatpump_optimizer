# r12-post1500-w3-remerge-batch-i2-r8

- bus-nonce: 56712456
- base: 21c033c7f2bee6c3894b23543dc502eec4aaa3b3 (handoff/r12-batch-i2-r7)
- merged: 2386678fec1195e252a556ede50afa058df8235b (main)
- pushed: 4e050f7ee39f907de116e1651479673e0aa5ae06 (refs/heads/handoff/r12-batch-i2-r8)

## Changes
- Unioned both sides of tests/features_inputs.py.
- Restored custom_components/heatpump_optimizer/setpoint_check.py from 2386678fec11 so the unioned tests/features_inputs.py stays complete.
- Pinned setpoint_check.py:_return_shared CMP_BOUND 7807a8cf killed by tests/features_inputs.py in tests/mutation_ledger/killed_by/setpoint_check.py/_return_shared.CMP_BOUND.7807a8cf.json.

## Verification
- tests/guard_pins.py: PASS
- tests/features_inputs.py: PASS
- tests/structure.py: PASS (STRUCTURE RATCHET PASSED)
- tests/closure.py no-copies: PASS
- tests/mutation_table.py --scope changed --base origin/handoff/r12-batch-q-ag-r4 --max 0: 0 added unpinned (1173 unpinned vs 1174 before pin, 1220 at ratchet base)
