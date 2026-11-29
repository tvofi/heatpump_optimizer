Fix review: merge 0108abf7f765306bc26ac53988927c15fc253f0a

bus-nonce: 80f6f5e74cc6919e837cce66b6dd87d5

## Verdict

Round 5, at the same head round 4 reviewed (`probe/rev-3930-3cae2834`, `blocked ... required-red`). The head has not moved, so this is a re-verification, not a delta review. The code, tests and harnesses review clean again. The only reds are the main-borne `tests / fast (3.14, 2/4)` (with its aggregate `gate`) and the owed `budget-raise-gate` approval.

- Note: red-head: `merge_train.py classify 0108abf7f765306bc26ac53988927c15fc253f0a --pr 3930` reads `RED 0108abf7f765306bc26ac53988927c15fc253f0a pending: none red: gate` (rc 1, 22:34:27 UTC; `ev/classify_poll.txt`). The gate log names two failures, `tests / fast (3.14, 2/4)` and `budget-raise-gate` (`ev/ci_gate_tail.txt`). This `merge` rests on the dispatch's stated owner rule: a red whose cause is known, is unrelated to the PR, and is named in the body's `## Red checks` does not block review or merge. The body names this red. Its cause is the U5 `run_part` `HPO_FAST_SHARD` leak, which #3974 fixes and which main fails too. I could not find that rule's text in `dev/programme/RULINGS.md`. The nearest line is 2026-11-04: "You don't have to pause merges due to CI ratchets red, since it was not caused by any PR". `fix-review.md` card C8 still says `bus.sh post` refuses `merge` at a red, so whether this verdict can be posted is the relay's call, not this seat's. Carry: dismissed: the publication gate (C8) belongs to the relay and the owner; nothing is carried to a later stage
- Note: stale-body: this is still open from round 4. `## Raise justification` and `## Red checks` still claim a `tests/features_frozen_budgets.json` raise of `lines` 105810 -> 106062 and a `tests/features.py` +260/-8. At this head the three-dot diff touches no `tests/features_frozen_budgets.json`, `tests/features.py` numstat is 15/15, and the span lives in `tests/features_plan.py` (+254). `## Head` does not describe the hand-resolved merge `18ca77d82a` that moved it there. The raises left are `tests/structure_budgets.json` `module_excess_loc` 21590 -> 21610 and `seam_cut_total` 413 -> 415 (`ev/static_checks.txt`). Carry: dismissed: paperwork on this PR's own body; no later stage reads it

## Findings

- The required red `tests / fast (3.14, 2/4)` is main's U5 harness defect (leaked `HPO_FAST_SHARD`). Its fix is the open PR #3974, not this PR. Carry: dismissed: owned by hotfix PR #3974, which records the defect and its state; nothing to carry to a later stage

## Evidence

- Head: `0108abf7f765306bc26ac53988927c15fc253f0a`. Merge base `14c2dbc9fb`. `git merge-tree --write-tree origin/main 0108abf7f765306bc26ac53988927c15fc253f0a` exits 0 against origin/main `da9dee363d` (`ev/static_checks.txt`).
- Role contracts: `git diff $(merge-base)...origin/main -- dev/governance/roles/` prints 0 lines.
- Versions and claims (steps 4, 5): the three-dot diff touches none of `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `claimed_drift.txt` or `card_claimed_drift.txt`.
- Suite at the head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` reads `ALL 40 FEATURE CHECKS (PLAN SEAM) PASSED`. The span adds 12 `R.check` calls to `tests/features_plan.py`.
- Ratchets at the head: `tests/structure.py` reads `STRUCTURE RATCHET PASSED`, and `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/ratchets_head.txt`). `tools/audit/archscore/score.py --diff 14c2dbc9fb` reads `Architecture score: dS +1.2247 IMPROVES`, with `coord_footprint 2533 -> 2529` and `layer_violations 6 -> 2` (`ev/archscore.txt`). These match the body.
- Mutation proof (step 1). The driver is my own, independent of round 4's mutant set (`ev/mut_driver.py`). It makes an exact-text mutant, runs `tests/features_plan.py` and restores; `git diff --quiet -- custom_components` gives rc 0 afterwards (`ev/mut_fp.txt`). Unmutated: `ALL 40 ... PASSED`. Killed:
  - N1b, the ECL110 parse admits a bool.
  - N1c, a bool is admitted at both arms.
  - N2, `current_weather` reads row 0.
  - N3, a reply whose rows all ended is accepted (2 checks fail).
  - N4, the quiet mark is off.
  - N5, the covering row past the end returns the last row (4 checks fail).
  - N6, the humidity read is back on `InputReader(self.hass, {})`.
- N1 survives: the bare-number arm `type(data) in (int, float)` changed to `isinstance`. It is equivalent. The parse line `isinstance(raw, (bool, type(None)))` refuses the bool either way, so every input gives the same result. Not a finding.
- Round 4 recorded the R1 and R2 `entry_reader` keyword mutants as killed by `tests/features.py` lines 1-600. Not re-run here, because the head is unchanged.
- Finder-harness ports (step 2), base origin/main `da9dee363d` against the head (`ev/harness_both_ends.txt`):
  - `r11_inputs_freshness_current_weather.py`: `wind_mismatch_hours` 72 -> 0 and `booked_planned_wind_h30` 10.0 -> 40.0. The nulls `h0_match=1` and `outdoor_sibling_mismatch_hours=0` hold at both ends.
  - `r11_inputs_freshness_outdoor_companion.py`: `step0_outdoor_spread_K` 0.000 -> 35.000 and `step4` 0.000 at both ends. The `unset_` nulls read 0.000 at both ends.
  - These are the figures the body quotes.
- CI: every required context is success except `gate`, `tests / fast (3.14, 2/4)` and `budget-raise-gate`, read from the live check runs at 22:3x UTC. `tests / nightly-status` is red, but it is not in `owed-reds` (`ev/owed_reds.txt`). `budget-raise-gate` waits for the mandate approval owed after this verdict.
- Not re-derived: the body's class-sweep counts (the 22 census sites and `consumers.py`). Rounds 1 to 3 judged them, and the production code has not changed since.
