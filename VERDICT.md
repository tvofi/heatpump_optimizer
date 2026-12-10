Fix review: blocked eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec ci-red: required gate red at this head, code run 48518386911's deferred gate (job 149423775842) never re-swept

bus-nonce: ac4425923ba9243b57401898826da3ad

## Block

- `merge_train.py classify eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec --pr 4164` exits 1, `RED ... pending: none red: gate`, on five reads from 19:59 to 20:03 UTC (ev/classify.txt). Earlier reads, at 19:56 to 19:58, printed WAIT. A head still red takes no merge verdict (C8), and the relay refuses one over a red.
- The cause is CI sequencing, not this PR's diff. At this head the code run 48518386911 (attempt 2) has a gate job, 149423775842, that failed at 19:06 with `FAIL run(s) [48622182588] at this head are still being judged; their gate decides` (ev/gate_runs.txt, ev/runs.txt). The gate of edit run 48622182588 then passed at 19:17, with workset `arch-score budget-raise-gate pr-contract` (ev/gate_149436581086.txt). No sweep re-ran the code run's deferred gate afterwards: only `sweep-self` ran, and it skipped (ev/gate_runs.txt, ev/gate_sweep_runs.txt). `latest_runs` keeps the worst gate per suite, so the red stands. Apart from `tests / nightly-status`, which is not in `owed-reds`, every required unit in that code run concluded success. Carry: dismissed: evidence, not a finding
- Remedy (orchestrator, outside this seat): run `gh api -X POST repos/tvofi/heatpump_optimizer/actions/runs/48518386911/rerun-failed-jobs`, or let the sweep re-run gate 149423775842. Once classify reads GREEN at this head, this review's code findings carry: the delta has none (below). The head does not need to change.

## Findings

- Follow-up: a deferring gate whose target suite goes green was not re-run by the gate sweep at head eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec: code run 48518386911's gate stayed red for more than 45 minutes after edit run 48622182588's gate passed, which strands a reviewable head at RED. Carry: dismissed: one observed instance, recorded here for the orchestrator's sweep watch, not yet measured as a class

## Evidence

- RESULT round: round 5 at this PR. The prior rounds were merge at e16d1d6c0b, blocked at 730c8dffc, blocked at 730c8dffc again, and blocked merge-conflict at 8c5d6e95. From the fourth round a re-cut is owed (fix-review.md). This round's block is CI state, not code.
- RESULT scope: delta (`git diff 8c5d6e954213f4910b467aa8dfd9b31c2031905a eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec`). `review_carry.py` prints FRESH-REVIEW because 6c9cae290f is not the automatic merge of its parents (ev/review_carry.txt). eb3ab821b7 has the same tree as 6c9cae290f (3a2905fabe; ev/trees_and_pr_files.txt). The three-dot diff has no custom_components/, www/, VERSION, manifest or RELEASE_NOTES.md path, so the review does not widen, no `--kernels` run is owed and no D12 row applies.
- RESULT previous finding (merge-conflict in docs/automations.md): resolved. The `--remerge-diff` of 6c9cae290f keeps main's Notifications bullet, with `saving_wood_cost` and `saving_includes_wood`, and this branch's wood-window bullet ("lead time set on the **Heating system and heat storage** page"). That is exactly the resolution the previous verdict asked for, with no other hand edit (ev/remerge_diff_6c9cae29.txt).
- RESULT merge: `git merge-tree --write-tree origin/main eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec` exits 0 at origin/main a5dbe3d3a0. Only `tests/closures.json` is resolved, by its LEDGER-MERGE driver (ev/merge_tree.txt).
- RESULT checks at the head (detached worktree): `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` prints `ALL 470 checks PASSED` (ev/doc_claims.txt).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT mutation: the delta writes no production line, so there is no mutant to re-run.
- RESULT owed reds: `gate` is in `merge_train.py owed-reds` (ev/owed_reds.txt). Its red comes from the deferral sequence above, not from a unit this diff turned red. `tests / nightly-status` is red and is not in the set, so it is neither answered nor a block.
- Note: review_packet refused `head-ready` only because its classify read uses GraphQL, which returns 403 in this cloud seat. classify was run directly. Carry: dismissed: evidence, not a finding
