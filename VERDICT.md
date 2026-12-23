Fix review: merge ed8920485ad51a2cb20a3923d5f7fcecb359196f

bus-nonce: d829f5778217d8e6c3cdc91ca89c2d07
pending-ci: gate

Round 1, full review. The PR changes tests, closure records and a delivery row; no file under `custom_components/` changes.

Note: figure: `comment_ratchet` long units read 2250 at base and head here, not the body's 2251; main moved, and the branch still adds none.
Note: figure: the body says `tests/closures.json` adds 3 lines; at this head it adds 4, the fourth (`tests/entities.py`) from the `closures-autofix` commit the body predicted.
Note: figure: the hand-mutant check is `tests/entities.py:32207-32218`, not a check in `tests/run.sh`.

## Findings

- With the electricity price flat, a single-zone valved house (`cop_flow_carnot=True`) publishes a saving of 1.6533 (13.89 %). The plan charges the buffer from 26.60 to 48.23 °C in its last step, and `_deferred_energy_cost` credits that heat at the COP of the 70 °C buffer cap instead of the COP it was charged at. Control: the same solve with `cop_flow_carnot=False` reads 0.0064. The body dismisses this as out of scope, which leaves a measured production defect with no owner; precondition for its fix: this strict xfail turns XPASS and is promoted to a plain assertion. Carry: R12-SEAM-money-settlement
- With the price flat, a two-zone unvalved house started at its own steady state publishes a saving of -2.3952 (-14.49 %). The likely cause, not proven here, is that `_thermostat_held_state` puts both floors at 21.0 °C, which is not a steady state of this plant (upper 21.0 needs lower 21.745). Control: a start whose blended room is exactly 21.0 still reads -2.1451, so the oracle's start is not what produces it. The body dismisses this one as out of scope too; same precondition on the xfail. Carry: R12-SEAM-money-settlement
- The two strict xfails accept any saving beyond 0.05, in either direction and of any size. Three settlement mutants therefore survive the oracles: the settlement's sign flipped, the start gap dropped, and the tank's own COP correction removed. `tests/features.py` kills the first and the third. No kill of the dropped start gap was found: `tests/features_model.py` and `tests/guard_pins.py` pass under it, and `tests/features.py` raised no related failure in its first 468 s, where my run stopped. Precondition for the settlement fix: replace both xfails with bounded assertions, and re-run these three mutants. Carry: R12-SEAM-money-settlement
- The check "booked vs flow_meter measured_heat_kw parity" passes when `simulate_step` ignores the meter reading, because it only feeds back the heat the model already books; its `house_heat_kw` sibling has a 0.75-scaled probe and does fail. It does catch a reading scaled by 1.1. Carry: dismissed: `tests/features_model.py` kills the ignored-meter mutant with three or more named checks
- Two physics mutants survive the oracles: solar gain ten times too large, and `store_step` booking the nominal draw. The energy balance takes solar from the model's own function. Carry: dismissed: `tests/features.py` kills both, by the checks named in `ev/features_kill.txt`

## Evidence

- Oracles: 29 of 29 pass at seeds 0, 1 and 2, in 4.9 to 5.6 s (`ev/clean_seed*.txt`).
- The body's five perturbations are all detected, with the fail counts it quotes (`ev/perturb.txt`).
- Wiring: with one oracle made to fail, `tests/features_model.py` exits 1 and names the subprocess check. Clean, it passes 333 checks, which matches the body's 361 in-process count (361 - 29 + 1).
- Hand mutant: with the `NOT_A_TEST` entry removed, the set rule of `tests/entities.py:32207-32218` returns `physics_metamorphic.py`; at the head it returns nothing. This is the reviewer's rebuild of the rule, not a run of `tests/entities.py` (`ev/reviewer_skiplist.txt`).
- Production mutants, reviewer-built, 16 plus a clean control: 11 killed and 5 survive the oracles, all listed above (`ev/reviewer_mutants.txt`).
- Class: the parity checks claim every supported layout and emitter cell. `topology_layout_valid` admits 2 cells for one zone and 15 for two, which is the 17 asserted; `slab_shunt` is never valid. All 17 reach the metered-heat arm.
- Body: it names no finder's harness, so there was none to run at both ends.
- Instruments at the head: `STRUCTURE RATCHET PASSED`; archscore `dS +0.0000 NULL`; `tmp_paths` 0 refused; `closure.py no-copies` clean; 137 shrink pins pass; no orphan files; `ci_predict` predicts no red. No budget file changes, and `script_runs_per_push` stays 76 and `script_runs_full_case_pr` 88.
- Drift: `env_drift.py --all` reads no unclaimed drift and no stale fixture over 57 scenarios. `VERSION`, the notes and both claim files are untouched.
- Merge: `git merge-tree --write-tree origin/main` is clean against c2f41ca8ac.
- CI: `gate` concluded success on the code run 51208052429 and every required unit in it is green. `merge_train.py classify` printed `WAIT ... pending: gate red: none` (rc 3) for over 30 minutes. The one red is the `gate` of the body-edit run 51208055953, which failed at 00:37 with `run(s) [51208052429] at this head are still being judged; their gate decides` (`ev/edit_gate_tail.txt`). That run has not been re-run, so the WAIT may not clear by itself; that link is my inference.
- Not re-derived: the 592 s and 3936.8 s `tests/entities.py` timings, the strace file counts, and the two earlier-head reds under the body's Red checks, which I read but did not replay.
