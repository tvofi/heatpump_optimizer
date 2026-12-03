Fix review: merge a7cab08725760747916a61aaefcc4506c9d02097

bus-nonce: rev4041-1796260008
pending-ci: gate

## Scope

Round 1 (first review, full scope). Tests-only PR: the three-dot diff against merge base 7c9ffb609d touches no file under `custom_components/`, and leaves `VERSION`, `RELEASE_NOTES.md`, `tests/golden/` and every `*budgets*.json` untouched. Role contracts are current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT mutation proof (step 1): `bash dev/audit/rounds/round11/D3/pins-actuation/run.sh` in a worktree at the head printed `SURVIVED NULL`, then `KILLED` for all 20 entries, rc 0 (`ev/mutation_run_sh.log`).
- RESULT spec fidelity: every one of the 20 spec `old` texts occurs exactly once in coordinator.py at the head, inside the finding's enclosing function. `mutant_run.py` refuses any count other than 1. Each spec edit is the same operator, on the same guard, as the judge's patch in `JUDGE.json` at a826f55f8c. `20f57d1e`'s `old` text does not occur at a826f55f8c, which matches the re-cut the body discloses.
- RESULT ledger rows re-driven with `mutation_table.py --anchor <anchor> --scripts <driver> --jobs 1` at the head:
  - `a550a1f3` (BOOLOP): `killed by tests/guard_pins.py`.
  - `9f0fd699`/`15456e64`: `killed by tests/cycle_lane.py`.
  - `7573e9fc`/`420bcb85`: `killed by tests/features_plan.py`.
  - In each run the `NULL_COMMENT` survived and the pin re-verification read `1 reproduced` (`ev/ledger_anchor_mutants.log`).
  - Not re-derived: the body's `PIN NOT REPRODUCED ... tests/features.py LIVES` for the two old rows. That is a ~1300 s heavy run, which the brief says to cite rather than repeat. The rows' new drivers kill both, so the re-pin holds either way.
- RESULT null control (step 3): `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head prints `ALL 407 GUARD PIN CHECKS PASSED`, including 20 `R11-D3-PINS-actuation` checks. `mutation_table.py --normalize` leaves the tree clean (`git status --porcelain` empty).
- RESULT ported probes: `port_probes.py` at the head prints 22 RESULT lines, which match the body's `## Figures`:
  - 10 arms moved: 20f57d1e 1, cd1d099e 2, 47350804 2, ad8a02e5 2, e880fd35 2, 420bcb85 1.
  - 12 held: the 10 null arms and both 466c95cb cases (0, 0).
- RESULT pin soundness: each pin drives the production method (`_async_drive_pumps`, `_external_heat_override`, `_guard_floor_hold`, `_immersion_dhw_margin`, `_max_pump_rise`, `_outage_recovery_active`, `_open_loop_plan_value`, `_check_pump_mode_expired`, `async_shutdown`) and asserts an observable outcome. No production formula is restated; `1ee0ec89` asserts the volume ratio instead.
- RESULT claims (step 4): `env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`. The PR touches no golden or claim file.
- RESULT structure: `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- RESULT scope: `closure.py select --diff 7c9ffb609d`: `MODE: SCOPED -- 3 script(s) run, 35 scoped out`. The body reads `34 scoped out` against its own older base 5b5d86ff38; the difference comes from the base, not the diff.
- RESULT merge (step 13): `git merge-tree --write-tree origin/main a7cab08725` exits 0, tree 131896d983 (`ev/merge_tree.txt`).
- RESULT class (step 6): the class is the 23 judged keys of this group, and all 23 are dispositioned: 20 pinned, and 3 non-findings each re-measured above (466c95cb by `port_probes.py`, 420bcb85 and 15456e64 by their killing scripts).
- RESULT head (step 7): the body's head matches the head measured here.
- RESULT CI: `merge_train.py classify a7cab08725 --pr 4041` printed WAIT (`pending: gate red: none`) every ~75 s from 01:14 to 01:46 UTC (`ev/classify.log`). No required check was red at this head, so no `## Red checks` answer is owed.

## Findings

- Note: docstring: `_act_pin_375376c4`'s docstring says "and a fresh probe none", but the pin does not drive a fresh probe. Likewise `_act_pin_cd1d099e`'s docstring names step 0 staying off, which is asserted in `_act_pin_47350804` instead. Neither changes what is pinned: both pins are killed by their own patches. Carry: dismissed: test-docstring wording with no effect on any kill or later stage
- Note: carry-missing: not carried to R11-D3-PINS-inputs / R11-D3-PINS-solver-p3. The body's `## Forward-carry` routes the ledger-row re-drive precondition (control: `NULL_COMMENT` survives and pin re-verification reads `reproduced`, against `LIVES`) to #3917 and #3920. At review time no carry file, roster brief on `handoff/audit-r11-roster`, issue body or issue comment carries that text. It is owed in the tree by this PR's merge (finding-propagation.md). Carry: #3917
