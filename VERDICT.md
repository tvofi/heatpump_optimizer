Fix review: merge dc0f4bebd541a35b07770750ce02df996fd40266

bus-nonce: 3d554050
Reviewed: `dc0f4bebd541a35b07770750ce02df996fd40266` against `5316ce35843dce194572cc44c6ccf5796ab4b40a`
Carry table: `origin/probe/carry-actuation-feedback-p2-4ece8109:table.md`

Checks performed:
- Diff scope: 13 files changed, 92 insertions(+), 17 deletions(-). `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` untouched.
- `duty_switch.forget_closed(rec, step=None)`: preserves closed-latch drop; when `step` is provided and `rec.dhw_run` is open, drops stale or ahead-of-clock runs outside `0.0 <= utc_elapsed_seconds(step, rec.dhw_run[0]) <= PLAN_STEP_MINUTES * 60.0`.
- `pump_arbiter._arbitrate`: acquires `rec = duty_switch.record_for(coord)` before `if not _controls(inp):` and calls `duty_switch.drop_run(rec, False)` on `MODE_OFF`.
- `pump_arbiter._effective`: passes `plan_step_start(now) if i is None else inp.plan.timestamps[i]` to `duty_switch.forget_closed`.
- Docs & translations: `docs/configuration.md`, `strings.json`, and `translations/{da,de,en,fi,nb,sv}.json` aligned with stopped start-hold low-limit behavior (I3 preserved).
- Mutation ledger: 2 `killed_by` entries added for `duty_switch.py:forget_closed` (`CMP_BOUND`, `GUARD_OFF`).
- Verification: `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` -> `ALL 652 FEATURE CHECKS (ACTUATION SEAM) PASSED` (RC=0).

Note: `tests/mutation_survivors.json:723,748` still holds stale pre-`#4728` entries noted in carry table row 0. Carry: R12-TEST-mutation-hygiene
Note: `strings.json:915` floor-then-sum phrasing vs `pump_arbiter.py:913` sum-then-floor noted in carry table row 2. Carry: R12-TEXT-product-strings
