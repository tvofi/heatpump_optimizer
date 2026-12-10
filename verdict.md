Fix review: blocked b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 ci-red: classify reads gate red at this head, two deferral reds from cross-deferring runs; the delta review is clean

bus-nonce: b4cc664376aaade470c03d57243f9b34

## Block

The head's code, tests and harness pass review (see Evidence). The verdict is `blocked` only because `python3 tools/audit/seat/merge_train.py classify b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 --pr 4203` exits 1, `RED b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 pending: none red: gate` (`ev/classify.txt`, read twice), and a head still red takes no merge verdict (C8). Three `ci.yml` runs exist at this head (`ev/code_run_jobs.txt`). In run 48498678454 (CI edit, attempt 1), `gate` job 149009990650 failed at 09:12 with `FAIL run(s) [48498674588] at this head are still being judged; their gate decides` (`ev/gate_edit_run_0912.log`). In run 48498674588 (CI code, attempt 2), `gate` job 149423324795 failed at 18:58 with `FAIL run(s) [48621949503] at this head are still being judged; their gate decides` (`ev/gate_code_run.log`). Every other job of that attempt is success or skipped, except `tests / nightly-status`. In run 48621949503 (CI edit, attempt 1), `gate` job 149431963173 succeeded at 19:16.
No check of the work failed: both reds are `gate.py` deferrals, and the run deferred to went green. `classify` keeps the worst of each suite's latest `gate` (A5), so the two deferral reds stand. Re-dispatch once a re-judge of run 48498674588's and 48498678454's `gate` (or a new run at a carried head) makes `classify` GREEN. `review_carry.py` carries this review to any head whose own diff is unchanged. Carry: dismissed: the block itself, cleared when classify reads GREEN

## Findings

- Follow-up: the `gate.py` tie-break between same-head runs (`busy()`, lower run id judges) did not hold. The lower-id code run 48498674588's attempt 2, re-run at 18:57, deferred to the newer, higher-id run 48621949503, so that attempt's `gate` stays red after the run it deferred to went green. `classify`'s A5 rule then holds the head red. Carry: dismissed: CI machinery on this head, not this PR's diff; the orchestrator's to re-judge (`tools/ci/sweep.py`) and route against the R10 gate-busy-defer class
- None owed by this PR: the previous verdict's block (main's `check_scopes` and `guard_pins` reds) no longer shows; at this head every required check but `gate` is green. Carry: dismissed: resolved at this head

## Notes

- Note: root-cause-unanswered: `gate` is in the owed set and red at this head. Its cause is the cross-deferral above, outside this diff. Carry: dismissed: CI machinery, the orchestrator's to route

## Evidence

- Review round: fourth, a delta over `cbc65ea7d56bb81daf50dd86ea3cb3224c149ba1`. The delta is one merge of origin/main (`12c3eaaa`) and nothing else: `review_carry.py cbc65ea7 b0eb2ecaa` prints `CARRY` ("0 of 1 branch-only commit(s) are non-merge"). The PR's own three-dot diff compares equal to the reviewed head's apart from blob ids and one hunk offset (`ev/owndiff_delta.txt`, 12 lines). It touches no `custom_components/` path, so the review does not widen, and no kernels or D12 matrix are owed.
- Changed paths at the head (three-dot): `.github/workflows/governance.yml`, `dev/audit/harnesses/r11_selftest_timeout.py`, `dev/programme/delivery/4203.md`, `tests/closures.json`, `tools/ci/selftest_scope.py`, `tools/ci/selftest_scope_mutants.sh` (`ev/changed_paths.txt`). No `VERSION`, manifest or `RELEASE_NOTES.md`.
- RESULT self-test at head: `selftest_scope self-test: 185 checks, 0 failed`, rc 0 (`ev/selftest_head.txt`), the body's 185.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Mutants: carried from the reviewed head (`M2-fork-parent-global`, `M1-global-ctx-inproc`, `M4-initializer-deleted`, each killed 3/3). Not re-run, because the own diff is unchanged.
- merge-tree with origin/main: clean, rc 0, `LEDGER-MERGE: resolved tests/closures.json` (`ev/mergetree.err`).
- Owed reds: `ev/owed_reds.txt`. `tests / nightly-status` is red but outside the set, so it blocks nothing.
- The PR head read by REST is `b0eb2ecaa6905e25008c2b849ab5a9005445b3f4` (`ev/HEAD.txt`). The review packet's `head-ready` refusal comes from its GraphQL read, which this seat cannot make, and does not concern the head.
- Finder's harness: none named. The body's fold-timing and census figures were not re-derived, so they are not verified.
