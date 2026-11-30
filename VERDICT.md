Fix review: merge d72da5aff83c1d34cdf0d97bf0b97ed9b2827647

bus-nonce: 0d1b838c22502d843b46c0cfd7b1d029
pending-ci: arch-score / arch-score, codeql / Analyze (actions), codeql / Analyze (javascript-typescript), codeql / Analyze (python), gate, governance / env-matrix, governance / policy-docs, governance / wave-script, pr-contract / pr-contract, tests / arch-instrument, tests / briefs, tests / browser, tests / closure-scope, tests / closures, tests / coverage, tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing

## Scope

This is round 1 and a full review, from detached worktrees at head d72da5aff83c1d34cdf0d97bf0b97ed9b2827647 and at merge base 908956ba3c. `git diff <base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current. `git merge-tree --write-tree origin/main <head>` exits 0 with tree a0195cbe37, so the head has no conflict with main.

## Findings

- A reviewer mutant survives in `stale`. In `tests/case_select.py`, `stale` checks `ancestry_problem(e, str(ROOT / script), ref)`. Changed so the ancestry is checked against HEAD instead of `ref` (X2), the head's self-test still passes with 82 checks. Every `stale` row in the self-test calls with `ref` equal to the fixture repository's HEAD, so no row separates the two. When `--ref R` is not HEAD, for example the body's own `stale --ref origin/main` from a branch, an entry whose `at` is an ancestor of HEAD but not of R would print FRESH. Part B's nightly is where `stale` gets its caller, so part B needs a self-test row with `ref` ≠ HEAD (an `at` between ref and HEAD reads STALE). The control is X2 killed by that row. Carry: R11-CI-CASE-SELECT-P3
- A second reviewer mutant survives in `_main`. With the `record ... --union` refusal removed (X1), the self-test still passes with 82 checks. Without the refusal, `record S --union` silently replaces the entry instead of exiting 2. No union happens, so no wrong table is written; only the CLI's error message for a retired flag is unpinned. The derive shim row pins that `derive_closures.sh` no longer passes `--union`. Part B's writer is the next caller of `record`; it can add the row, and the control is X1 killed. Carry: R11-CI-CASE-SELECT-P3

## Evidence

- RESULT mutation proof (step 1): `python3 dev/audit/harnesses/case_select_p3_mutants.py` at the head printed `CASE-SELECT-P3 MUTANTS: ALL AS EXPECTED` with rc 0. M0 (the null) survived and M1 to M15 were killed (ev/mutants.txt), the same as the body's list. The body's `prepr.sh` note holds: the diff adds no `.py` line outside `tests/` and `dev/`.
- RESULT reviewer mutants: I wrote `ev/extra_mutants.py` and ran it at the head (ev/extra_mutants.txt). X3 (`entry` drops `at`), X4 (`dumps` drops `at`), X5 (`stale --out` writes nothing), X6 (`underscoped`'s needs loop dropped) and X7 (`record` stamps no `at`) were killed. X1 and X2 survived; both are under Findings.
- RESULT self-test: `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test` printed `CASE-SELECT SELF-TEST: PASSED (82 checks)`, rc 0 (ev/selftest.txt). This matches the body.
- RESULT null control (step 3): at base 908956ba, `closure.select(["tests/case_closures.json"])` returns `full` ("changes the gate itself"). At the head the entities span returns `scoped` with `run == []`, and its `case_select.py` arm returns `full`; M15 kills it.
- RESULT figures (step 8): `stale --ref fd489d16` printed STALE for all 4 scripts: features.py 20 of 253, entities.py 10 of 66, features_plan.py header moved 2 of 2, features_surface.py 1 of 2. At the head, entities.py read 11 of 67 (ev/stale_*.txt). All match the body.
- RESULT figures (step 8): `closure.py select --diff <merge-base>` printed `MODE: FULL`, as the body says (ev/select.txt).
- RESULT figures (step 8): `archscore score.py --diff 908956ba` printed `Architecture score: dS +0.0000 NULL`.
- RESULT figures (step 8): `structure.py`, `layout.py`, `harness_headers.py` and `env_drift.py --claims-only 908956ba` all returned rc 0 (ev/cheap_checks.txt).
- Figure not re-derived: the body's edit-rate figure (47 against 103 over 7 days) was taken at a past time and a moving window. I did not re-take it. It gates nothing in part A.
- RESULT claims and versions (steps 4, 5): `VERSION`, the manifest, `RELEASE_NOTES.md`, both claim files and every `*_budgets.json` are untouched three-dot against the base. No golden moved.
- RESULT earned movement (step 14): the `tests/closures.json` change adds only the new harness file to an existing closure, which the new file earns. The `INERT` entry and its `GATE_FILES` removal are the mechanism itself; with them reverted (M15) the entities row goes red. No budget moved.
- RESULT class (step 6): the body names no enumeration rule. The item is a single-seam design implementation (design 708c6fc7 part A) with no issue stating several seams, so it is a one-seam class. Other configurations covered: off-Linux `--cases` with and without `--single`, a foreign `at`, a descendant `at`, an `at` given as a ref name, a blob mismatch, a both-sides-moved ledger merge, and a pre-P3 entry with no `at`. All are pinned in the self-test.
- RESULT harness (step 9): there is no finder harness; the body says it is an owner report. The approved design note is the feature's harness. Part B is deferred under the note's own section 6, and the gate-scoping.md line is deferred pending an owner payment or raise. Both are carried to the group as split-part or pending-owner carries, the two `fixer.md` own-group exceptions.
- RESULT forward-carry (step 10): the roster group R11-CI-CASE-SELECT-P3 exists on origin/handoff/audit-r11-roster in `dev/programme/rosters/wave-r11-groups.json`. carry_audit at the head: 8 routed, 0 unrouted.
- RESULT step 16: the diff adds no actuator write and does not touch `custom_components/`.
- RESULT CI: `merge_train.py classify d72da5a... --pr 3980` printed `WAIT d72da5aff83c1d34cdf0d97bf0b97ed9b2827647 pending: gate red: none` on every run, polled every ~90 s from 10:29 to 11:00 UTC. Completed so far: budget-raise-gate, hassfest and validate-hacs, all success. The rest are queued or not yet created, which is the `pending-ci:` line. There is no red, so no `## Red checks` answer is owed at this reading.

## Notes

- Note: owner-gate: section 3 (the table moved to `INERT`) is built under the orchestrator's mandate, not the owner's answer. `tests/closure.py` is code-owned, so the owner's required review at merge is where that answer lands. The body names the revert (the INERT entry plus the entities row) if the owner refuses. Carry: #3885
