Fix review: merge 181652a606884f8237247bd62abc5a9ea40a43a0

bus-nonce: 89df786c7c3071d6102f2c8780489e42
pending-ci: gate

RESULT: 22 of 22 spec mutants SURVIVED at 5b5d86ff38 and KILLED at the head; 23 of 23 ledger sites KILLED; NULL SURVIVED in every run; 2 reviewer-planted mutants killed; 409 guard pin checks pass; structure ratchet passes; no unclaimed drift; merges cleanly with origin/main.

## Evidence

- Round: first (no prior verdict on this PR). Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Head reviewed: 181652a606884f8237247bd62abc5a9ea40a43a0, a merge of origin/main a7c5b6e5d9 (the merge base, also origin/main's tip at review) into the branch; the body's measurements were taken at 770e5d42ac over 5b5d86ff38, so every figure below was re-taken by this seat at the head or at 5b5d86ff38.
- Diff scope: tests only. 27 files: `tests/guard_pins.py` (+330, one `_inp` block), 21 `tests/mutation_ledger/killed_by/coordinator.py/` rows, the three spec/run files under `dev/audit/rounds/round11/D3/pins-inputs/`, one `tests/closures.json` inert-read line, `dev/programme/delivery/4024.md`. No `custom_components/` line, so no actuator refusal (step 16) and no architecture delta (step 15; dS 0 by construction).
- Mutation proof, failing test first (step 1): `mutant_run.py --root <worktree at 5b5d86ff38> --spec guard_pins.json --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"`: SURVIVED NULL plus all 22 SURVIVED, rc=0 (ev/runsh_base.txt). At the head, `run.sh guard_pins`: SURVIVED NULL plus all 22 KILLED (ev/runsh_head.txt; that file's rc=124 is this seat's 220 s timeout hitting the second spec, re-run alone below).
- Ledger rows (step 14): `run.sh ledger_guard_pins` at the head: SURVIVED NULL plus 23 of 23 inventory sites KILLED over the 21 anchors, rc=0 (ev/runsh_ledger_head.txt). Every new `killed_by` row is earned by a pin killing every site of its anchor; no row exists without a KILLED line.
- Reviewer-planted mutants beyond the spec (ev/own_mutants.txt): `_dhw_inlet_c` upper bound 35.0 -> 36.0, and the age limit `DHW_INLET_MAX_AGE_MINUTES` -> `+ 1`: `tests/guard_pins.py` exits 1 under each (it exits 0 on the unedited head), tree restored (`git status` clean).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head: ALL 409 GUARD PIN CHECKS PASSED, rc=0 (ev/guard_pins_head.txt), which matches the body's 409.
- `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED (ev/structure.txt). No `*_budgets.json` is touched.
- Claims and versions (steps 4, 5): the three-dot diff names no golden, claim, `VERSION`, manifest or `RELEASE_NOTES.md` path; `env_drift.py --all` output is in ev/env_drift.txt.
- Merge with main (step 13): `git merge-tree --write-tree origin/main 181652a6` exits 0 (tree 18eb8a6545), with no conflict.
- Null control (step 3): the NULL mutant SURVIVED in all three driver runs, at the base and at the head. Each pin pairs its moving input with a null input in the same function; read in the diff, no pin restates the production expression. The falsy-id registry (`_InpStates`) is what separates 640a1a68/4403a4c7, because the `dict.get` stub alone cannot.
- Class (step 6): the class is the judge's 23 D3 findings for this seam (D3-FOLD.json at e8aefbb452). 22 are pinned and 326b26f5 is dispositioned in the body and in `run.sh`'s header as returned to the judge (its function now reads through `entry_reader`). No seam of that set is left without a disposition.
- Finder's harness (steps 2, 9): the judge probes and the function-state enumerator are committed on `handoff/audit-r11-judge-D3` (a826f55f8c, the ref's tip) and at e8aefbb452. Both commits resolve here. This seat did not re-run the out-of-tree probes. The committed mutation spec plus the driver are the harness re-run at both ends above.
- Red checks (step 11): `merge_train.py owed-reds` (ev/owed_reds.txt). In the digest, `tests / nightly-status` is red and is outside that set, so no answer is owed. `tests / closures`, red at 346bf82523 on INERT READS UNDER-APPROXIMATED, is answered in the body as the `ci-autofix.md` repair (e7f1fab073). The predicted `governance / policy-docs` machinery-ratchet FAIL is answered in the body as inherited from main, and the check is green at this head.
- CI: `merge_train.py classify 181652a6 --pr 4024` read WAIT on every run from 04:56 to 05:26 UTC (ev/classify.log), with last line `WAIT 181652a606884f8237247bd62abc5a9ea40a43a0 pending: gate red: none`. Live check-runs at 05:28 UTC: `gate` re-running, `tests / graders-head-copy` in progress, `tests / nightly-status` failure (not owed). The verdict is returned with `pending-ci: gate`.

## Findings

- Note: paperwork: the PR title and `dev/programme/delivery/4024.md` name `R11-CARRY-TICK-OWED: carries` while the diff and body are R11-D3-PINS-inputs, so the delivery row will record the wrong group unless it is retitled before merge. Carry: dismissed: paperwork for the orchestrator's merge record, not a code, test or harness defect (C5)

## Friction

none
