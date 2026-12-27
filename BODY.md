Repair `governance / wave-script` on PR #4955 (`1e82db41f3890c74b3da463d870fb13e95ae399d`): commit `da9e22602b` added step `9. **Special cases.**` to `dev/governance/dimensions/D7.md` without registering `M9` in `dev/audit/config/rotation.json` or assigning it to a `D7` seat in `dev/audit/config/scopes.json`.

This change adds `"M9"` to `D7.steps` in `dev/audit/config/rotation.json` and to `D7.steps` and `D7.seats.s3[0].steps` in `dev/audit/config/scopes.json` (alongside `M5`, `M6`, and `M8`, keeping the seat count and `BOXES` mapping unchanged).

No `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` files were modified.

## Head

b083927a4cfa3b85dbc63d5b320977aabe559586

## Mutation proof

- Reverting `M9` from `dev/audit/config/rotation.json` `D7.steps` (observed at base `1e82db41f3890c74b3da463d870fb13e95ae399d`): `node tools/policy/check-wave-script.mjs` exits `1` with `FAIL every brief numbers its method steps 1..n, and rotation.json carries exactly those steps for every brief gaps: rotation.json D7 lacks D7.M9, which the brief numbers` (`328 passed, 1 failed`).
- Reverting `M9` from `dev/audit/config/scopes.json` `D7.seats.s3[0].steps` alone (at head tree before commit): `node tools/policy/check-wave-script.mjs` exits `1` with `FAIL every brief has scopes, and every scopes step is exactly a step its brief numbers no D7 seat names D7.M9` (`328 passed, 1 failed`).

## Null control

At unmodified `1e82db41f3890c74b3da463d870fb13e95ae399d`:
- `node tools/policy/check-wave-script.mjs` exited `1` (`328 passed, 1 failed`: `rotation.json D7 lacks D7.M9, which the brief numbers`).
- Note: the `FAIL (probe, expected) threw: deliberate` line printed by `check-wave-script.mjs` is the intentional throwing-block self-test probe followed immediately by `ok   a throwing block is reported as a failure rather than ending the run`.

## Figures

- `node tools/policy/check-wave-script.mjs` -> exit `0`, `329 passed, 0 failed` (after registering `D7.M9`).
- `python3 tools/audit/check_scopes.py --repo .` -> exit `0`, `seats=81`, `ok D7 mode=cells seats=4 universe=144`.
- `node tools/policy/brief_lint.mjs` -> exit `0` (`TOTAL: 0 error(s) across 43 file(s)`).
- `node tools/policy/policy_lint.mjs` -> exit `0` at `1e82db41f389` (`TOTAL: 0 error(s) across 58 policy file(s)`; unchanged by this commit).
- `python3 -I tools/policy/agreement_py.py` + `node tools/policy/agreement.mjs` + `node tools/policy/agreement.mjs --self-test` -> exit `0` at `1e82db41f389` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`).
- `python3 -I tools/audit/fold_ledger.py --self-test` + `python3 -I tools/audit/fold_ledger.py check` -> exit `0` at `1e82db41f389` (`0 violation(s)`).
- `python3 tests/structure.py` -> exit `0` at `1e82db41f389` (`STRUCTURE RATCHET PASSED`).
- `python3 tests/layout.py` -> exit `0` at `1e82db41f389` (`GUARD: 0 refusal(s) against 5611498b4ebc`).
- `PYTHONPATH=tests/hastub python3 tests/cycle_lane.py` -> exit `0` at `1e82db41f389` (`ALL 30 checks PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/closure.py selftest` -> exit `0` at `1e82db41f389` (`ALL 137 closure shrink pins PASSED`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` -> exit `0` at `1e82db41f389`.
- `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test` -> exit `0` at `1e82db41f389` (`89 checks`).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> `MODE: SCOPED -- 10 script(s) run, 34 scoped out.` (identical script set before and after adding `D7.M9`).
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py <class>` -> 26 of 27 classes passed (`failed=0`); `N-silent-zero` raised `StopIteration` when run from a checkout path containing the substring `tools` (unrelated to this diff; CI checkout path does not contain `tools`).

## Red checks

- `governance / wave-script`: fixed in `b083927a4cfa3b85dbc63d5b320977aabe559586` by registering `D7.M9` in `dev/audit/config/rotation.json` and `dev/audit/config/scopes.json` (`s3`). Cheaper detector already exists (`node tools/policy/check-wave-script.mjs`); no new check added.
- `tests / fast (3.14, 1/4)`: no product/test regression reproduced locally. Full end-to-end completion of `tests/entities.py` (reached ~line 34000 with zero non-probe failures before hitting a 550s cap), `tests/doc_claims.py` (zero failures through `docs/setup.md` before hitting a 600s cap), and `tests/harness_headers.py` (4 of 9 live harnesses plus `D6/claims.py`, `contract_scan=0`, `inline_scan=0`, and `#4634` controls all passed) did not finish within the remote task cap; standalone checks from `tests/entities.py`'s tail (`bare_array`, `record_row`, `roster_lib`, `state_docs`, `selftest_wiring`, `normalize-friction-keys`, `standing.md`/`fixer.md`, `policy_lint.mjs --budgets`, `structure.ratchet` deltas) all passed. CI on `b083927a4cfa3b85dbc63d5b320977aabe559586` should confirm `tests / fast (3.14, 1/4)`.

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review before merge (the PR diff touches 14 policy files; this repair commit only touches `dev/audit/config/rotation.json` and `dev/audit/config/scopes.json`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
