The quality-scale register states what is not met, services are set up in a callback, and the guards for a Home Assistant older than hacs.json's floor are gone.

Closes #5152
Closes #5153
Closes #5154
Closes #5156
Closes #5157
Closes #5158
Closes #5456

## Head

8ef45c567198e4c7623eeb3fdc1b214b400bd2f7 (merge base f67d358409ef8a012915dd41788f54f71f779ac5, 2027-01-02).

## Mutation proof

`python3 tests/mutation_table.py --pin-killed --base origin/main`: coordinator.py:4537 GUARD_OFF killed by tests/entities.py, debugger.py:649 CMP_BOUND by tests/debug_collect.py, inputs.py:270 GUARD_OFF by tests/features_inputs.py.
tests/doc_claims.py's floor check reads two shims in the base's frontend.py and none at the head; its null control reads one of each kind.

## Null control

At the base the 5158 finder's harness reads action_setup_shape_violations=3 (head: 0). The drift gate passes with no fixture claimed. No entity, unique id, service, option or stored key changes.

## Figures

- scoped gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh`
- real Home Assistant: `bash tools/audit/seat/nightly_ha_local.sh 2025.6.0`; 2026.12.4 with its interpreter line set to 3.14
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD`: dS +0.0000 (reflective_writes 15 -> 14, gate only)

## Red checks

none known; CI has not run.

## Forward-carry

none

## Friction

`tools/audit/seat/nightly_ha_local.sh`: stale: its python3.13 venv cannot install Home Assistant 2026.12.4, and a half-made venv blocks the next run Carry: dismissed: one-line seat recipe, reported to the lead

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
Architecture score: dS +0.0000 NULL
