Fix review: merge 20a4e5807b26aacdbe84e02dd8e2031420b1996e

bus-nonce: ac628d3e
PR: #4951 r6
Commit: 20a4e5807b26aacdbe84e02dd8e2031420b1996e
Base: origin/handoff/r12-pr4970-r9

## Delta Summary
Single-line import fix in `custom_components/heatpump_optimizer/duty_switch.py`:
adds `from .plan_step import PLAN_STEP_MINUTES`. No behavior, version, manifest, or release note changes.

## Check Results
- `tests/guard_pins.py`: exit 0 (`ALL 670 GUARD PIN CHECKS PASSED`)
- `tests/structure.py`: exit 0 (`STRUCTURE RATCHET PASSED`)
- `tests/closure.py no-copies`: exit 0 (`closure: no test file defines a symbol production also defines`)
- `tests/mutation_table.py --scope changed --base origin/handoff/r12-pr4970-r9 --max 0`: exit 1 (`805` unpinned sites vs `247` at ratchet base `e760bbdd5d85b1bff5ece4b29484d59689ee1926`, `564` added by the cumulative diff vs `origin/handoff/r12-pr4970-r9`)

Note: the delta commit `20a4e5807b26aacdbe84e02dd8e2031420b1996e` only adds an import line in `duty_switch.py` and introduces no new mutation sites; the `mutation_table.py` exit 1 reflects cumulative unpinned sites vs `origin/handoff/r12-pr4970-r9`. Carry: PR #4951 mutation table follow-up
