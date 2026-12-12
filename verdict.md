Fix review: merge 2571f50fa14161b7f1ff883bd3b77bac89862014

bus-nonce: b23811edee6a025eab4d077db8cf4969
pending-ci: tests / mutation, tests / closure-scope, governance / instrument-self-tests, governance / policy-docs

Round: third review of this PR, a delta review over dfc73f28f6c02b6240d747fe656f93f8447c94c8 (blocked mutant-survives, two survivors).

## Findings

- Note: figure: the body's production-size line (`## Figures`, "267 added, 26 deleted (13 files, strings included)") does not re-derive: the same command, `git diff --numstat $(git merge-base origin/main HEAD) HEAD -- custom_components`, prints 273 26 over 14 files at this head, at dfc73f28f6 and at 48ffc6d45f alike (ev/numstat.txt). The delta did not move it and it stays inside the brief's ~400, so it is paperwork, not a block. Carry: dismissed: a body figure this delta did not move; the production diff is byte-identical to the reviewed head's

## Evidence

- Head measured: 2571f50fa14161b7f1ff883bd3b77bac89862014 (ev/HEAD.txt), the PR's live head by the REST pulls API at read; merge base 15612092bf12006db7b44b28a458e807f25312f0. The body's `## Head` names this head.
- Scope: delta (review packet). The PR's own commits in the delta are 5b127c8092 (repair 1), 03b2a9ccd2, c4a02c7ed0, 8cec46c13e and the union merge 50b9cd7de5 (repair 2); the rest is main merged in. The PR's three-dot production diff is identical, line for line, at dfc73f28f6 and at this head (`diff` of the two `+/-` line sets prints nothing), and `switch.py` is byte-identical to the reviewed head (03b2a9ccd2's getattr rewrite reverted by c4a02c7ed0, which the body discloses with its archscore reading). No production delta, so no widening.
- Previous finding 1 (switch.py:306 `HybridSourceSwitch.is_on` `.enabled` -> `.manual`): killed. `tests/features_model.py` rc=1, `1 of 179 FEATURE CHECKS (MODEL SEAM) FAILED`, the six-toggle switch check (ev/m1_source_is_on_manual.log).
- Previous finding 2 (coordinator.py:3509 `_freeze_facts` `cooling=bool(signals.mode.cooling)` -> `cooling=False`): killed. rc=1, 1 of 179 failed, the cooling-facts check (ev/m3_cooling_false.log).
- Extra mutants of mine on the same seams: switch.py:326 `HybridManualSwitch.is_on` `.manual` -> `.enabled`: killed, rc=1, 1 of 179 (ev/m2_manual_is_on_enabled.log). `_freeze_facts` `cooling=True`: killed, rc=1, 2 of 179 (ev/m4_cooling_true.log). The tree was restored after each (`git status --short` empty).
- Baseline at the head: `PYTHONPATH=tests/hastub python3 tests/features_model.py` rc=0, `ALL 179 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/base.log). Under every kernel: `cloud-setup.sh --kernels python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none` (ev/kernels_base.log).
- Repair 1 intact: the head's `_hy_cooling_facts` sets the mode with `replace(c._pump_signals, mode=mode, mode_observed=True)` through the `pump_mode` module import, which are 5b127c8092's changes; repair 2's separate `pump_signals` import is gone (8cec46c13e), and the merge keeps one check of each kind, a superset of repair 1's rows (heat, cool and cool+DHW, plus manual). `git diff --numstat e59c39ab3c HEAD` prints only `48 6 tests/features_model.py`, as the body states.
- Body unions both repairs: `## Head` names 5b127c8092 (repair 1) and 50b9cd7de5 (repair 2) and the three repair proofs (ev/body_at_read.md).
- Fail-first control: the reviewed head's tests passed both survivors (the previous verdict's ev/m1.log and ev/m2.log, 178 passed); this head's tests kill them, so the kill is earned by the test change, and production is unchanged.
- vacuous_probe at the head: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- `git merge-tree --write-tree origin/main 2571f50fa1`: rc=0, no conflict (ev/merge-tree.txt).
- VERSION, the manifest version, RELEASE_NOTES.md and both claim files: absent from the three-dot diff.
- Role files: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- `tests/structure_budgets.json`: the three-dot change is the same 8-line reduction of `class_excess_loc` and `module_excess_loc` as at the reviewed head, re-based onto main's newer values. The delta adds no movement. The previous verdicts' residual and note on it stand unchanged.
- D12: the delta is test-only. It adds the cooling axis's cool and cool+DHW rows to the coordinator-level check, so no reachable row is newly untested.
- Mutation ledger: the delta adds no row for this PR's sites. Its ledger changes are main's (duty_switch, heat_energy, dhw_learning).
- Finder's harness: none is named for this part (the packet says `none named`). The delta touches no production code, so it was not re-run.
- CI: `merge_train.py classify 2571f50fa1 --pr 4249` printed rc=3 `WAIT 2571f50fa14161b7f1ff883bd3b77bac89862014 pending: gate red: none` at every poll, 18:11Z to 18:40Z (ev/classify.txt). Check-runs at 18:40Z: no failure; tests / mutation, tests / closure-scope and governance / instrument-self-tests in progress, governance / policy-docs queued, every other run success or skipped (ev/check_runs.txt). So this verdict goes with the pending-ci line above. No red, so no owed red to answer.
