Fix review: merge 8c8e37e3d0893804f7e77f01fd11656295f5aaa6

bus-nonce: 13466c6e2dc5a2129965919f2ee990b2
pending-ci: gate

Note: figure: the body's "PR #3960's leg (job 141317323697, run 46239737928) hit the same cap" and the codeql.yml header's "PR #3960's dispatched leg ran to the 120-minute cap" do not match the job record. That job ran from 10:45:50Z to 12:30:32Z, which is 104.7 minutes. It was cancelled, not capped: run attempt 3 of the same run started at 12:30:45Z. The cause the fix rests on still holds. The run's event is `workflow_dispatch` with `pr=3960` (run name "CI code pr=3960 ..."), so the event-only guard did select the full path set.

## Review

Round 1, full scope, from detached worktrees at the head. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current. The three-dot diff against merge base 456613c0cf touches `.github/workflows/codeql.yml`, `tests/entities.py` and `dev/programme/delivery/3966.md`. It changes no `custom_components/` line, so step 16 (actuator) does not apply.

## Evidence

- RESULT mutation: the unmodified head (m0) reads `ALL 2821 ENTITY CHECKS PASSED`. Each mutant below runs the full `PYTHONPATH=tests/hastub python3 tests/entities.py` and fails exactly one check, rc=1. Diffs are in ev/mutant-m*.diff and logs in ev/entities-m*.log.
  - m1, cap 165 -> 120: `FAIL codeql.yml's analyze cap is per leg: python clears the measured worst case, the others stay at 45`. This is the body's mutant A, reproduced.
  - m2, dispatch clause dropped from both the workflow guard and `_CODEQL_GUARD`: `FAIL codeql.yml: tests/ and dev/ are ignored on a pull request's python leg only ...`. This is the body's mutant B, reproduced.
  - m3, my own mutant: `github.event.inputs.pr != ''` inverted to `== ''` on both sides, so the shape anchor still matches. It fails the same paths check.
  - m4, my own mutant: the `pr` predicate dropped on both sides, so every dispatch, including a train proof, would ignore tests/ and dev/. It fails the same paths check through the ('workflow_dispatch', '', python) row. The evaluation table therefore separates the with-`pr` and without-`pr` dispatch rows, and does not just restate the guard.
- RESULT null-control: the head reads `ALL 2821 ENTITY CHECKS PASSED` (m0), matching the body. I did not re-run the body's main-b34a7a2386 control.
- RESULT figures: I re-derived the job durations from `get_workflow_job` as completed_at minus started_at:
  - 139978198098: 110.5 min, success.
  - 140636018010: 103.3 min, success.
  - 141087910754: 117.3 min, success.
  - 141324298875: 120.1 min, cancelled. The body says 120.0, which is the cap within the stated one-minute rule.
  - 141317323697: 104.7 min, cancelled. See the Note.
  The per-step extraction and evaluation seconds, the versions and the "6 of 52 queries" figure come from job logs only. I did not re-derive them. The floor `_PY_WORST_CASE_MIN = 121` (first whole minute past the censored 120 cap) and 165 = 120 + 45 follow from the rule the file already states, applied to those durations. They are earned by the measured cancellation (step 14).
- RESULT end-to-end: on this head, `codeql / Analyze (python)` (job 141396874086) succeeded in 2.8 min, against 103-120 min on main's full-set runs. That run's event is `pull_request` (run 46278322154), so it exercises the pre-existing clause, not the new dispatch clause. See Findings.
- RESULT class: the PR changes one path-set selector, codeql.yml's `paths-ignore` guard. I swept the other `github.event_name` uses in codeql.yml at the head: lines 192 (base restore), 214 (stand-in PINNED) and 261 (D-5 extracted check). They are pre-existing and none selects the extracted path set, so this is a one-seam class. The body names no enumeration rule and its issue states one seam.
- RESULT version: `VERSION`, the manifest version, `RELEASE_NOTES.md` and both claim files are untouched in the three-dot diff (step 5). No golden moved, so the env_drift comparison has nothing to reconcile (step 4).
- RESULT merge: `git merge-tree --write-tree origin/main 8c8e37e3d0893804f7e77f01fd11656295f5aaa6` exited 0 (tree 95a72230f2). There is no conflict.
- RESULT head: the body names 8c8e37e3d0893804f7e77f01fd11656295f5aaa6 as its head, the head I measured.
- RESULT forward-carry: both body carries route to #3885 (carry_audit: 2 routed, 0 unrouted).
- RESULT ci: `WAIT 8c8e37e3d0893804f7e77f01fd11656295f5aaa6 pending: gate red: none`. I polled from 15:32Z to 16:04Z, at least 60 s apart (ev/poll.log). The head re-read at 16:04Z was unchanged.

## Findings

- Residual: the new dispatch clause (`github.event_name == 'workflow_dispatch' && github.event.inputs.pr != ''`) is pinned only as text by tests/entities.py, which evaluates it as Python over a table. No live run has exercised it yet: this PR's own CI arrived as a `pull_request` event. That `github.event.inputs.pr` resolves inside the `workflow_call` callee rests on the documented rule that a reusable workflow's `github` context is the caller's. The first bot-head dispatch after the merge should show `paths-ignore` with `tests/**` in its python leg's log and a minutes-scale duration. If it shows neither, the guard is dead and the cap alone carries the leg. Carry: #3885

## Red checks

The owed-reds set (`merge_train.py owed-reds`) holds tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing and validate / validate-hacs. See ev/classify-final.txt for the head's final state. `tests / nightly-status` is red at the head but is not in the owed set, so it is neither answered nor a block.

## Friction

none
