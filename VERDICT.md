Fix review: merge b3f6b7359558efb0601c616af323e1575967d928

bus-nonce: 1a6ad4e2f9b54fe6a09ff78e681a7ec4

Round 1 of review for this PR at this head. No `custom_components/` line is in the diff, so no `--kernels` run was owed.

## Evidence

- RESULT head: measured at b3f6b7359558efb0601c616af323e1575967d928 (ev/HEAD.txt), detached worktrees of that SHA; the dispatch's head equals the PR's live head (REST pulls/4518).
- RESULT role-currency: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty.
- RESULT CI: `merge_train.py classify b3f6b7359558efb0601c616af323e1575967d928 --pr 4518` rc=4: `APPROVAL-OWED b3f6b7359558efb0601c616af323e1575967d928 2 budget raise(s), first tests/ci_budgets.json: script_runs_full_case_pr: 86 -> 88 (a cap went up): a raise is the owner's (0013): no decisive review by tvofi (id 70032254) on this pull request` (ev/classify1.log). Judged as GREEN per the brief.
- RESULT selftests red (ciproxy/4518-b3f6b735, verdict-bus step, 2 of 261 failed in-job with `src refspec verdict/7 does not match any`): `selftests` is not in `merge_train.py owed-reds`; re-run at the head, `bash tools/audit/seat/bus.sh --self-test` reads `bus self-test: 261 checks, 0 failed`, rc=0 (ev/bus_selftest.log), matching the stand-in's own standalone re-run. The diff touches no file of bus.sh or its self-test inputs, and the live required checks hold no red but the budget approval, so the in-job red is not this PR's finding and is not reproduced here.
- RESULT ratchet at head: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` reads `RESULT classes=14 controls_run=11 void=2 failed=0`, rc=0; each of the 14 counts equals the body's table and class_ratchet.json's record (ev/ratchet_head.log).
- RESULT mutation (step 1, targeted mutants; no production line to delete, the diff's predicates are the instruments):
  - `tests/class_ratchet.py` `if got > rec:` -> `if got > rec + 1:`: KILLED, `FAIL judge: seams=6 against 5 read pass`, rc=1 (ev/mutC_judge.txt).
  - `n_staleness.py:84` flag forced to 0 (a blind enumerator): KILLED on the gate path, count reads `ok ... flagged=0 below its recorded 25` but `FAIL N-staleness: perturbation --perturb read 0, not 1`, rc=1 (ev/mutA_staleness_blind.txt).
  - Finder-direction plant on the real tree: a `return` under `finally` appended to `custom_components/heatpump_optimizer/const.py`: `FAIL N-finally-return: seams=2 above its recorded 1 (#3788)`, rc=1 (ev/mutB_plant_finally.txt). Each file restored by `git checkout`; `git status` clean after.
- RESULT step 4/5: no golden, claim file, `VERSION`, manifest or `RELEASE_NOTES.md` in the three-dot diff (`git diff --name-only` over those paths and `custom_components www` prints nothing); CI stand-in's `run.sh` MODE: FULL, GOLDEN_MODE=drift rc=0 cited, not re-run.
- RESULT step 6 class set: carry 0 of R11-CLASS-RATCHET (handoff/audit-r11-roster at 8793c4d6e5) names 24 issues; every one is dispositioned in the body (14 ratcheted, 2 void, the rest with no ratchet and a stated owner ruling owed), plus #3747 and #3767 from the brief's no-enumerator set. No R11 class in bugclasses.json references an issue in that range outside the body's set (scout read of bugclasses.json; my definition: issue numbers 3740-3810 in the class entry).
- RESULT step 8 figures re-derived: closures.json key diff vs merge base touches only `closures` for class_ratchet.py (0 -> 737), doc_claims.py (344 -> 345), entities.py (667 -> 683), and `inert_reads` class_ratchet.py (0 -> 1684), the body's figures. `fold_ledger.py check`: `0 violation(s)`. `tests/structure.py`: `STRUCTURE RATCHET PASSED`. `closure.py no-copies`: `no test file defines a symbol production also defines`. Per-class enumerator positive controls at `698eeeb2ab` and the 50-min P2 self-test were not re-run.
- RESULT step 10: both forward-carries are on `handoff/audit-r11-roster` at 8793c4d6e5 (ancestor of the branch tip), own-group, each naming a pending orchestrator ruling (fixer.md's exception); carry 1 states its control.
- RESULT step 11: owed reds named in `## Red checks` (tests / closures, closures-autofix, policy-docs, gate, tests / fast, budget-raise-gate), each answered; UNDER-SCOPED named.
- RESULT step 13: `git merge-tree --write-tree origin/main b3f6b7359558efb0601c616af323e1575967d928` rc=0, tree 6838820051bb96aa889745621f6bb713931d25c5 (ev/merge_tree.txt).
- RESULT step 14: `tests/ci_budgets.json` +2 on two rows is the one added script measured by the closures instrument and the coverage fast stage; reason in the commit message and the file's `reason`; payments judged (fold into finite_boundary/structure is a mechanical merge; off-gate leaves the barrier unenforced); no unlisted payment found. The raise's approval is owed under 0013 (budget-raise-gate) and follows this verdict. Architecture score dS 0 is consistent with a diff that touches no package file; not re-run.

## Findings

- Residual: the three classes not marked `gate_self_test` (P2, N-finally-return, N-leaf-imports-solver) run their controls only under `--self-test`, which no CI step runs; a blind enumerator for any of them reads at or below its record and passes the gate (N-leaf-imports-solver's record is 0, so blindness is invisible to the count). Disclosed in the body with its cost (35-50 s each, P2 about 50 min). Carry: dismissed: disclosed cost trade-off in the body, the controls stay runnable by `tests/class_ratchet.py --self-test`
