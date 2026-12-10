Fix review: blocked b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 ci-red: gate red at this head in two older suites whose gate deferred to run 48621949503, now green; the delta review is otherwise clean

bus-nonce: bc33e395f8d90704acb482a75931baab

## Block

The delta is clean (see Evidence); the verdict is `blocked` only because the head is red and a head still red takes no merge verdict (C8). `merge_train.py classify b0eb2eca --pr 4203` exited 1 at 21:16:22Z: `RED b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 pending: none red: gate` (`ev/classify_poll.txt`). `classify` keeps the worst gate per check suite. Gate job 149009990650 (suite 131105319309, run 48498678454) and gate job 149423324795 (suite 131105309470, run 48498674588 attempt 2) each failed with `FAIL run(s) [...] at this head are still being judged; their gate decides`, and the run they deferred to, 48621949503, has a green gate (job 149431963173) (`ev/gate_logs.txt`, `ev/checkruns.txt`). No `tests / *` or `governance / *` lane is red. The cure is a re-run of those two stale gate jobs (gate-sweep's), not code; once classify reads GREEN at this head or a carried one, `review_carry.py` carries this review. Carry: dismissed: stale gate deferral, the orchestrator's re-run at this head

## Findings

- None. The previous verdict's only block (`cbc65ea7` ci-red: `gate`, `tests / fast (3.14) 4/4`, `instrument-self-tests`, all inherited from main) is resolved at this head: every `tests / *` and `governance / *` job at `b0eb2eca` concluded success or skipped, and the newest `gate` (job 149431963173, run 48621949503) concluded success. Carry: dismissed: resolved at this head

## Notes

- Note: root-cause-unanswered: `gate` job 149423324795 (run 48498674588, attempt 2, 18:58Z) is red at this head and not named by id in `## Red checks`; its log reads `FAIL run(s) [48621949503] at this head are still being judged; their gate decides`, the same deferral the body answers for job 149009990650, and run 48621949503's gate since concluded success (`ev/gate_logs.txt`). Carry: dismissed: a deferral to a run now green, paperwork only

- Note: known-unrelated: the dispatch's ciproxy red (`tests/stress.py` call-count, summer/2z/space/wood-two-tank 1.050x) cannot be reached by this diff: none of its six changed paths is in `tests/stress.py`'s closure at this head, and no `custom_components/` path is touched; the only closures holding a changed file are `tests/doc_claims.py`, `tests/entities.py` and `tests/harness_headers.py` (`ev/stress_reach.txt`). GitHub CI ran no red `tests / *` lane at this head. Carry: dismissed: not reachable by this diff, the orchestrator's ciproxy reading

## Evidence

- Review round: fourth reviewed head of this PR; scope `delta` over `cbc65ea7d56bb81daf50dd86ea3cb3224c149ba1`. The delta is one commit, `b0eb2eca`, a merge of origin/main `12c3eaaad8` into `cbc65ea7` with no branch-only non-merge commit; `review_carry.py cbc65ea7 b0eb2eca` prints `CARRY` (`ev/review_carry.txt`).
- The PR's own diff is unchanged: `git diff d6da72aa...cbc65ea7` and `git diff 12c3eaaad8...b0eb2eca` differ only in two `index` lines and one hunk offset in `tests/closures.json` (`ev/own_diff_compare.txt`). Changed paths: `.github/workflows/governance.yml`, `dev/audit/harnesses/r11_selftest_timeout.py`, `dev/programme/delivery/4203.md`, `tests/closures.json`, `tools/ci/selftest_scope.py`, `tools/ci/selftest_scope_mutants.sh` (`ev/changed.txt`). No `custom_components/` path, so the review does not widen and no kernel run or D12 matrix is owed.
- RESULT self-test at head: `python3 -I tools/ci/selftest_scope.py --self-test` gives `185 checks, 0 failed`, rc 0 (`ev/selftest_head.txt`), equal to the previous round's figure.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- The previous round's mutants (`M1-global-ctx-inproc`, `M2-fork-parent-global`, `M4-initializer-deleted`) were not re-run: the code under them is byte-identical, and `review_carry.py` carries those figures.
- merge-tree with origin/main `3fe682eb`: clean, rc 0, `LEDGER-MERGE: resolved tests/closures.json` (`ev/mergetree.out`, `ev/mergetree.err`).
- The three-dot diff touches neither `VERSION`, the manifest nor `RELEASE_NOTES.md`.
- The PR head read by REST is `b0eb2ecaa6905e25008c2b849ab5a9005445b3f4`, open (`ev/HEAD.txt`).
- Live checks (`ev/checkruns.txt`, 68 runs): non-green are `gate` 149009990650 and 149423324795 (both `still being judged` deferrals to run 48621949503) and `tests / nightly-status` 149423422251, which is outside `merge_train.py owed-reds` (`ev/owed_reds.txt`). All four `CI` workflow runs at this head are completed. `merge_train.py classify` read WAIT at 21:15:19Z and `RED ... red: gate` at 21:16:22Z (`ev/classify_poll.txt`).
- Finder's harness: none named. The body's fold-timing figures and the stress ratio it quotes were not re-derived here, so they are not verified by this seat.
- Seat comms: `seat_comms.sh` init, heartbeat and ckpt ran.
