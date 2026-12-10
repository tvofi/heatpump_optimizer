Fix review: blocked 89c63c1f745884722017117778551410c9d996a9 mutation-vacuous: 35 rule-C line reverts unmeasured, 1 measured killed

bus-nonce: b2bf2036c5f7ca2aee2a0b365135f2f5

## Block

Round 1 at this head. The packet's `## Review scope` reads `full`: no verdict ref names the reviewed head f7907a3259. `review_carry.py f7907a3259 89c63c1f74` prints FRESH-REVIEW.

The round note (R11-RCA-MUTATION-VACUOUS overlay) binds this seat. Every rule A/B/C line that `vacuous_probe.py` prints must be answered in the body by one of three things: delete the site, add a killing check, or a survivor_triage. For a reviewer, a line left unanswered is a `mutation-vacuous` block.

At this head the probe prints `VACUOUS-PROBE: FAIL -- 13 changed production file(s); rule A 0, B 0, C 36 (36 line revert(s), 0 hand-owed)` with `--base $(git merge-base origin/main HEAD)` (ev/vacuous_probe.mergebase.log).

The body's `## Mutation proof` does not answer the 36 lines one by one. It answers them as a group: "each answered by that head's own `## Mutation proof` and the train's `tests / mutation` run". It names no `<file>:<line> LINE_REVERT` result. It also states that its pre-handoff `mutation_table.py --pin-killed` drew 10 new unpinned sites and wrote no pin.

My own driver (ev/revert_drive.py, built by me as the reviewer) measured 1 of the 36:

- `config_flow.py:1930 LINE_REVERT`: KILLED by `tests/config_flow_steps.py` rc=1. That script reads `ALL 773 checks PASSED` unmutated at this head (ev/config_flow_steps.head-baseline.log).

I stopped after that one. Each revert's closure takes about 15 minutes on this 4-core box, so all 36 would take hours. The 35 left unmeasured, the probe's file:line at this head, are:

config_flow.py:1931, config_flow.py:3531, coordinator.py:1133, coordinator.py:1221, coordinator.py:3337, coordinator.py:3929, coordinator.py:5304, coordinator.py:5339, coordinator.py:5341, coordinator.py:5359, coordinator.py:5360, coordinator.py:5367, coordinator.py:5395, coordinator.py:6436, coordinator.py:6676, coordinator.py:7758, coordinator.py:7759, coordinator.py:7760, coordinator.py:7792, coordinator.py:9207, dhw_learning.py:498, dhw_learning.py:499, dhw_learning.py:520, dhw_learning.py:697, dhw_learning.py:737, flow_meter.py:227, flow_meter.py:241, heat_energy.py:479, heat_energy.py:497, optimizer.py:2596, optimizer.py:4113, optimizer.py:4122, optimizer.py:5282, thermal_model.py:1391, thermal_model.py:1392.

No survivor was measured, so this block lists unmeasured reverts, not survivors.

Remedy: record a `killed-by` or a disposition for each `<file>:<line> LINE_REVERT` in the body. One way is to run the probe with `--spec-out` and drive each revert. Another is to quote each line's per-line answer from the reviewed body of #4175, #4179, #4173 or #4155, re-keyed to this head's line numbers. Then re-run the probe until it prints C 0 unanswered.

## Findings

(none beyond the block)

## Evidence

- RESULT head: 89c63c1f745884722017117778551410c9d996a9 is the PR head I measured (ev/HEAD.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 89c63c1f74` exits 0, so there is no conflict (ev/merge_tree.log).
- RESULT delta vs f7907a3259: the branch adds two commits of its own, d0232a6441 (scopes.json) and efb70431b6 (moves tests). Neither touches `custom_components/`. I merged f7907a3259 onto merge base 2c2d7a2dc3 and diffed that against this head. The only differences are scopes.json, delivery/4206.md, features_inputs.py, features_model.py and plants.py, plus a reorder of one line in claimed_drift.txt.
- RESULT test move: efb70431b6's removed and added lines differ by three things only. Imports moved to tests/plants.py. One `asyncio` import was dropped. `_in_cop_runs` was reduced to its "one probe" cell, which takes the same `_in_n2_null` input as at f7907a3259. Counts: features_inputs.py 83 -> 61 and features_model.py 92 -> 114, all passing at d0232a6441 and at this head (ev/features_*.log). This matches the commit message.
- RESULT budgets: `tests/structure.py` at this head prints `STRUCTURE RATCHET PASSED`, with class_excess_loc 16831, max_class_loc 7591 and module_excess_loc 21515. These equal the re-recorded rows (ev/structure.head.log). Against main, max_class_loc rises by 3 and module_excess_loc by 36. `budget-raise-gate` is red pending its mandate approval.
- RESULT VERSION, manifest and RELEASE_NOTES.md: untouched in the three-dot diff.
- RESULT CI: `merge_train.py classify 89c63c1f74 --pr 4206` printed `WAIT 89c63c1f745884722017117778551410c9d996a9 pending: gate red: none` at the first and last poll (ev/classify.*.log). The packet's digest showed fast, mutation, replay, closures and coverage in progress, and `gate` concluded failure. I did not wait for CI because this verdict is a block.
- RESULT packet refusals: `head-ready` and `required-red` both came from classify being unreadable over GraphQL inside the packet. Run directly, classify reads WAIT.
- RESULT check_scopes at this head: its seat lines read `ok` (ev/check_scopes.head.log).
- Not run, because the block came first: steps 2–3 (the finder's harness; the packet says none is named), 4 (`env_drift.py --all`; CI's lane is in progress), 6 (the D12 matrix attack on the four heads' production changes) and 14 (a hunt for the payment the raise missed).
- A first driver run counted a 420 s timeout of `tests/features.py` as a kill. I discarded that result (ev/revert_drive.run1.timeout-miscount.txt). The second run treats a timeout as no verdict.
