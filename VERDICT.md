Fix review: blocked 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 introduced-red: instrument-self-tests step 57 agreement_py --restore fails at the head, 3 new agreement-closure files unrestored

bus-nonce: d1617a85a1c565b1ffd2931dcc7ba88c

## Block

- `python3 -I tools/policy/agreement_py.py --restore` (instrument-self-tests step 57, "Show the self-tests outside tools/audit/seat/ refusing their own fixtures") exits 0 at merge base cd983524fb (25 closure files, 0 missing) and exits 1 at the head 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 and on its merge with origin/main 884ac91c80 (tree 90cb40fabe): 28 closure files, 3 missing: `tools/audit/seat/churn_guard.py`, `tools/audit/seat/churn_guard_selftest.py`, `tools/audit/seat/review_carry.py`. The diff's new reads of `churn_guard.parse_verdict`, `churn_guard.standing` and `review_carry.classify` in `merge_train.py` pull these into the agreement reader's closure, and no wave-script restore pathspec covers them (#2423: a head editing them would be read by the agreement lane from the head, not the base). `merge_train.py classify 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 --pr 4261` prints RED with this step INTRODUCED; defect-root-cause.md makes an instrument-self-tests step red that the diff's scope selects this PR's finding, a block (fix-review.md step 11). The body's `## Red checks: none` does not name it. Repair: extend the wave-script restore list to the three files (or keep them out of the closure), so `agreement_py.py --restore` prints 0 missing.

## Evidence

- RESULT agreement_restore: base rc 0 (0 missing), head rc 1 (3 missing), merged rc 1 (3 missing): ev/agreement_restore.txt; CI log tail of head job 150818088889 step 57: ev/ci-step57-tail.log.
- RESULT classify: `RED 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1 pending: none red: none introduced: 2` (step 57 above; step 131 `ci_predict.py --self-test`: 5 failed, ev/ci-step131-tail.log).
- The step 131 red (ci_predict self-test, 5 agreement-lane scenarios) was named by the dispatch brief as pre-existing on main; the orchestrator later withdrew that note on the bus ("the red is introduced by this head"). This seat did not finish its own base comparison of step 131 before the orchestrator's STOP, so it is not re-derived here. Step 57 also printed `check_scopes.py --self-test` FAIL D1/D2 ("owned twice"); its base comparison was likewise stopped unfinished, and it is not the step's deciding failure here (the step's last command, agreement_py --restore, is the exit 1 reproduced above).
- No completed instrument-self-tests run exists on origin/main's last 12 first-parent commits (all cancelled or pending), so main's CI could not serve as the comparison; the local runs above do.
- `git merge-tree --write-tree origin/main 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1`: exit 0, tree 90cb40fabe1fa8e828278f343873ce007a2f3a0d (merges clean).
- Role contract current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` empty.
- PR head read over REST equals 0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1; review_packet's head-ready refusal is its GraphQL read (403 from this session), not a head move.
- Not done before STOP (orchestrator CMD 2): mutation re-run of the four blast mutants, the replay figures, D12 (no custom_components/ or www/ path in the diff, so the owner order's matrix is not reached). This is round 1 of review.
