The quality-scale register states what is not met, services are set up in a callback, and the guards for a Home Assistant older than hacs.json's floor are gone.

Closes #5152
Closes #5153
Closes #5154
Closes #5156
Closes #5157
Closes #5158
Closes #5456

## Head

96d11111bad05732664f53ee36a347b67819d247 (parent 8ef45c567198e4c7623eeb3fdc1b214b400bd2f7, merge base f67d358409ef8a012915dd41788f54f71f779ac5, 2027-01-02).

## Mutation proof

`python3 tests/mutation_table.py --pin-killed --base origin/main`: coordinator.py:4537 GUARD_OFF killed by tests/entities.py, debugger.py:649 CMP_BOUND by tests/debug_collect.py, inputs.py:270 GUARD_OFF by tests/features_inputs.py.
tests/doc_claims.py's floor check reads two shims in the base's frontend.py and none at the head; its null control reads one of each kind.

## Null control

At the base the 5158 finder's harness reads action_setup_shape_violations=3 (head: 0). All eight round harnesses named in finding 3 (`d6_own_D6-01.py`, `bogus_entry_actions.py`, `rules.py`, `claims.py`, `btn_actions.py`, `svc_set_away.py`, `facts.py`, `surfaces.py --entry`) run at both `f67d358409ef` and `96d11111ba` (`rc 0`). The drift gate passes with no fixture claimed. No entity, unique id, service, option or stored key changes.

## Figures

- `tests/entities.py`: `PYTHONPATH=tests/hastub python3 tests/entities.py` (`ALL 3528 ENTITY CHECKS PASSED`, `rc 0`)
- `tests/doc_claims.py`: `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` (`ALL 502 checks PASSED`, `rc 0`)
- `tests/structure.py`: `PYTHONPATH=tests/hastub python3 tests/structure.py` (`STRUCTURE RATCHET PASSED`, `rc 0`)
- eight finding-3 harnesses at `f67d358409ef` and `96d11111ba`: all `rc 0`; `surfaces.py --entry` on `32` cells (`fail_count=1` on both ends)
- `python3 tools/audit/archscore/score.py --diff 8ef45c567198e4c7623eeb3fdc1b214b400bd2f7 HEAD`: dS +0.0000 NULL (our diff touches only `dev/audit/rounds/`)

## Red checks

none known; CI has not run.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
Architecture score: dS +0.0000 NULL
