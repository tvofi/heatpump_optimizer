Fix review: merge 65ee3a7b1e1141bbbb3c13760e65f951f4f293f0

bus-nonce: eea7605541f2ae95e084e96812e5d829
pending-ci: gate

Round 1 (first round, full scope). Measured at head 65ee3a7b1e1141bbbb3c13760e65f951f4f293f0, merge base 7a381f1bd1bb75b4d4c12fb477bf39d007fc3b62 (= origin/main). No file under `custom_components/` changes.

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main 65ee3a7b1e` exits 0, clean (ev/merge_tree.txt).
- RESULT role contracts current: the three-dot diff of `dev/governance/roles/` from the merge base to origin/main is empty (ev/static.txt).
- RESULT failing test first: at 0a27792cf7, `features_freeze.py --check` exits 1 with six `copy:` refusals (`_DS_T0`, `_DS_OPTS`, `_DS_LEG`, `_ML_OFF`, `_ds_plan`, `_ds_pkg`). At the head it prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc 0 (ev/freeze_check.txt). This matches the body.
- RESULT controls: I cut the freeze section of `tests/entities.py` (lines 45367-45555) into a runner of its own (ev/rv_ffz_runner.py). Unmutated, all 8 checks pass, including the three new copy controls (ev/controls_unmutated.txt).
- RESULT mutation proof, my driver, one at a time (ev/mutants.py, ev/mutants.txt): M1 to M8 as the body names them all fail, and each failing set matches the body's list. M1 also fails the tree-read control, which was added after the body's first M1 run. M2 additionally fails the seam-home control. My own extra mutants: R2 (an import's origin ignores its module) fails the resolution-rule control. R1 (`_global_reads` no longer subtracts parameters or locals) SURVIVES. It is listed under Findings.
- RESULT the move, by AST (ev/movecheck.py, ev/movecheck.txt):
  - Every non-import top-level statement of `tests/plants.py` (61 names) has an `ast.dump` identical to a statement of base `tests/features.py`.
  - `tests/features.py` imports exactly the moved set from plants, no more and no less.
  - The only moved name `tests/features.py` binds again is `_t2_coord` (base binds it twice, at 19901 and 52888). The body handles it by re-importing at the old site.
  - No `global` statement names a moved name.
  - Every global a moved statement reads is bound in plants, and where features.py imports the same name, it imports it from the same origin.
  - The one non-import rebinding of a read global is `_pa`, bound at features.py:4130 and re-imported as pump_arbiter at 65713. Every moved `_pa` reader was defined and called after 65713 in the base, so its call-time value is unchanged.
- RESULT figures: `wc -l tests/features.py` = 105472 = the manifest's `lines` (down from 105814 at main), and the span list is unchanged. `tests/plants.py` is 568 lines. `plants.py` is on both `tests/run.sh` skip lists and in `NOT_A_TEST`. It is in the closures of features.py (171->173), features_plan.py (92->124, widened by the coordinator import, as the body states), entities.py (614->616) and doc_claims.py (308->311).
- RESULT VERSION, the manifest version, RELEASE_NOTES, the goldens and both claim files are untouched (ev/static.txt). No claim was owed.
- RESULT class: the enumeration rule is the guard itself, which reads every `tests/features_*.py` (features_plan.py and features_surface.py at this head). It returns none at the head and the six closed here at the guard-only commit.
- RESULT carry (step 10): the own-group `Carry: R11-ARBITER-PLANT` names a pending orchestrator ruling (the design review's routed `dt_util`/`_SI_STHLM` decision). That is fixer.md's permitted exception, so it is not carry-missing.
- RESULT figures not re-derived, cited only: the full `tests/features.py` before/after output equality and the import-purity probe. Those are CI's heavy runs and the fixer's own instruments, not mine.
- RESULT CI: `merge_train.py classify` printed `WAIT 65ee3a7b1e1141bbbb3c13760e65f951f4f293f0 pending: gate red: none` on every poll from 18:42 to 19:14 UTC (ev/classify.log). Still running at 19:15 were budget-raise-gate, arch-score, fast 3/4, coverage, arch-instrument, closures and instrument-self-tests. The edit-run `gate` failure reads `FAIL run(s) [46296205413] at this head are still being judged; their gate decides`, which defers to the code run. `tests / nightly-status` is red, but it is not in `owed-reds`, so it is neither answered nor a block. No owed red at this head.

## Findings

- Surviving mutant R1 in `dev/audit/harnesses/features_freeze.py` `_global_reads`: dropping the `- local` subtraction (parameters, stores and nested defs) fails no check. The mutant is not equivalent. Take a seam text `K = 2` plus `def f(K): return K`, against a plants text `def f(K): return K`. The head refuses `f`; the mutant holds it (ev/r1_witness.txt). Head behaviour is correct, and one control case pinning a parameter that shadows a seam-script global would kill the mutant. Carry: dismissed: a reviewer-drawn sub-expression mutant of a correct exclusion, head behaviour verified by direct witness; a missing control case, not a defect
- Instrument: nothing bounds `tests/plants.py` or enforces the design's R0-R7 cross-span-reader rule, nor its docstring's "nothing here runs a check, reads R". My plant moved `_fb_after_hold`, which only its own span reads, from features.py into plants.py with an import in its place. It lowered features.py by 6 lines and drew no refusal (ev/plant.txt). This diff's own move meets the rule: it equals the design's extraction set, by the body's claim, and every moved statement is byte-identical to a base statement. So this is an instrument finding under a sound change, not metric-gamed. Carry: dismissed: instrument proposal for round-end proposal triage, beside the design note's section 8 binder proposal; the rule is review-enforced until then

## Notes

- Note: case-closures: `tests/case_closures.json` is not re-derived. The header hash of features.py moves, so the case runner runs the script whole until its recorder re-derives it. The body states this.
