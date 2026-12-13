Fix review: merge c03081e17293579635742848968ae679c5792b9b

bus-nonce: b54a91f90dc213d33bffc13d11944091
pending-ci: tests / coverage

## Scope

Round 1 of review for #4272. Light brief (CP hotfix): one budget value recorded down, `class_excess_loc` 16814 -> 16811, plus `recorded_at`; no other review scope.

## Evidence

- RESULT diff-scope: `git diff 2c6ade6f92...c03081e172` touches only tests/structure_budgets.json, keys `class_excess_loc` (16814 -> 16811) and `recorded_at` (884ac91c80 -> 2c6ade6f92, the merge base, set by the recorder). ev/diff.txt.
- RESULT head: `python3 tests/structure.py` at c03081e172 prints `ok class_excess_loc 16811 <= 16811`, `STRUCTURE RATCHET PASSED`, rc 0, and no IMPROVED-NOT-RECORDED line. ev/structure_head.txt.
- RESULT measured value: 16811 at the head, equal to the recorded value.
- RESULT mutation (restore 16814): the merge base 2c6ade6f92 carries the budget 16814 over the same production tree; `tests/structure.py` there prints `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED` (class_excess_loc 16814 -> 16811, -3) and exits 2. The body's mutation claim reproduces. ev/structure_mergebase.txt.
- RESULT earned (step 14): the movement is measured at the merge base without this diff, so it comes from main's own code (#4179/#4252 per the body), not from the instrument; the diff only records a value already measured. Direction is down only; no raise, so `budget-raise-gate` does not apply.
- RESULT merge with main: `git merge-tree --write-tree origin/main c03081e172` at origin/main a331d3f698 exits 0 (tree 8376a5b3fa); `tests/structure.py` on that merged tree prints `ok class_excess_loc 16811 <= 16811`, PASSED, rc 0. ev/merge_tree.txt, ev/structure_merged_main_a331d3f.txt.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. ev/vacuous_probe.txt.
- RESULT step 5: VERSION, manifest version and RELEASE_NOTES.md untouched (empty diff).
- RESULT D12 (owner order): no path under custom_components/ or www/ changes; no matrix owed.
- Body head figures (16811 on main 2c6ade6f92, recorded 16814) re-derived above.
- review_packet.py rendered with `REFUSE head-ready ... classify unreadable (rc 2)`: its live-head read uses GraphQL, which this session cannot reach; classify itself (REST) was read directly and decides CI state.
- CI: `merge_train.py classify c03081e172 --pr 4272` polled 08:15-08:45 UTC, every ~70 s, always rc 3 `WAIT c03081e17293579635742848968ae679c5792b9b pending: gate red: none`; at 08:45 the check-runs API shows only `tests / coverage` in progress and no red. ev/classify_poll.log. Head re-read at 08:45: still c03081e172.
- Owed-reds set (`merge_train.py owed-reds`) ends `tests / mutation`, `tests / typing`, `validate / validate-hacs`; no red on this head, so no `## Red checks` answer is owed.
- Seat comms: the heartbeat loop hit the session's background time limit once and was restarted.
