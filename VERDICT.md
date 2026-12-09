Fix review: merge 495d76aea4bf507d99d8c88d405ff6a6d5b05647

bus-nonce: c940e3dfa4c6c51f7b7e7d6c7c936992

## Evidence

- Round 1, full scope (first review). Head measured: 495d76aea4bf507d99d8c88d405ff6a6d5b05647, the live head per `gh api repos/tvofi/heatpump_optimizer/pulls/4190` and the body's `## Head`. Role files are current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge: `git merge-tree --write-tree origin/main 495d76ae` rc 0. No conflict.
- CI: `merge_train.py classify 495d76ae --pr 4190` printed `GREEN 495d76aea4bf507d99d8c88d405ff6a6d5b05647 pending: none red: none` (ev/classify_1.txt). The head's one red check run is `tests / nightly-status` (ev/head_reds.txt). It is not in the `merge_train.py owed-reds` set (ev/owed_reds.txt), so no red is owed an answer; the body's `## Red checks: none` stands.
- Self-tests at head: `python3 -I tools/release/stamp.py --self-test` prints `RESULT stamp_self_test=pass`, rc 0, with 268 `ok` lines and 0 FAIL lines (ev/stamp_selftest.txt). `python3 -I tools/audit/seat/scorecard.py --self-test` prints `scorecard self-test: ok (with mutants)`, rc 0, with 83 `ok` lines, including the 5 new `mutant killed` rows (ev/scorecard_selftest.txt). Both match the body.
- Reviewer mutants on tools/release/stamp.py, each run through the self-test and then restored:
  - Revert in kind (`product_runs` reads the `gate` job's conclusion): rc 1, red on `part B: a push run red only in machinery ... stamps: PRODUCT green` plus three more. This fails for the reason the fix states.
  - `done` ignores run completion: rc 1.
  - Unread read as green: rc 1.
  - Event class `push` changed to `pr`: rc 1.
  - `--gate-check` returns 1 on an unread source: rc 1.
  - `--gate-check` dispatch deleted: rc 2.
  - PRODUCT/MACHINERY swapped in the check-flag print: rc 1.
  - `[:limit]` changed to `[:1]`: survives. This slice predates the PR (see Findings).
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). The diff touches no `custom_components/` or `www/` path, so the D12 matrix is not reached and the `--kernels` run is not owed.
- Live comparison against the old rule, on main's last 25 completed ci.yml push runs (ev/gatecheck_vs_gatejob.txt; `stamp.py --gate-check <sha>` at this head next to each run's `gate` job conclusion):
  - On all 10 runs whose `gate` job concluded `success`, PRODUCT reads green. No run in the window was red only in machinery.
  - On 4 runs whose `gate` job was `cancelled` (superseded), PRODUCT reads green because every product job had concluded success. Rule 2 now accepts such a run, where the old rule refused it. This follows the approved design's "green is final" and `gate.py` `status`. The body does not spell it out.
- Body figure `--gate-check 7a0615c593...`, re-derived: `run=47773026664 PRODUCT green MACHINERY red` (ev/gatecheck_7a06.txt). `selftest_scope.py static` prints `133 gated step(s), 0 problem(s)`, as the body states.
- Closure re-record, step 14 control: `selftest_scope.py record --step scorecard` at the head reproduces the committed table byte-identically. Because record unions with the committed table, I ran two arms on the base table (ev/record_null_control.txt):
  - Base scorecard: 0 `tools/ci` lines added.
  - Head scorecard: 6 `tools/ci` lines added.
  - The movement comes from the new `gate.py` load, so it is earned.
- shards.py READERS: removing `tools/release/stamp.py` is earned. The head's stamp.py names `fast (3.14` 0 times (the base's named it once), and `shards.census()` at the head returns `([], [])` (ev/shards_census.txt).
- VERSION, the manifest version, RELEASE_NOTES.md, golden fixtures and claim files are untouched (three-dot diff stat: 6 files, none of these).
- Not re-derived: the body's `scorecard.py report` figures over a 2026-12-07 job cache. That cache is not in the tree, and I did not rebuild it. The mechanism behind those figures is pinned by the self-test cases and the five scorecard mutants above.
- Forward-carry: the carry_audit section of the packet reports 5 routed body items, 0 unrouted. Four go to R11-TRAIN-THROUGHPUT on origin/handoff/audit-r11-roster; one is dismissed as the owner's decision under design a37706d599 section 6.
- review_packet refused `head-ready` because its classify read GraphQL, which this cloud session cannot reach. A direct `merge_train.py classify` read the head as GREEN, above.

## Findings

- The `[:limit]` slice of `product_runs` (renamed from the base's `gate_runs`, same semantics) survives a `[:1]` mutant: no self-test feeds two ci.yml push runs at one head, at the base or at this head. The PR did not introduce this, and two push runs at one main sha are not a normal state. Carry: dismissed: pre-existing untested slice, unchanged by this diff, no reachable defect shown
