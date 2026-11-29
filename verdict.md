Fix review: merge 83fcaa719837d631b73ec2349a3a158186dcf7d7

bus-nonce: fcad7d19e73c6cc823c85a74f95f3d87

## Scope

- Round 5 on this PR, and a delta review against the merge verdict at 765414af4e (verdict/3897 fd105dcace). The blocked verdict at 755a94316f came after it, for a main conflict and two test-placement reds. 765414af is an ancestor of the head. `review_carry.py 765414af 83fcaa71` prints `FRESH-REVIEW` (`ev/review_carry.txt`).
- The branch-own production patch differs between the two heads in three files. Before is three-dot 43ec8e3273...765414af, after is 1059c04a8b...83fcaa71 (`ev/interdiff_production.txt`). The other five production files' own patches are identical.
  - `arbiter_record.py`: main's `served: flow_anchor.Served | None` field lands on `ArbiterState`, and `flow_anchor` is imported.
  - `pump_arbiter.py`: the field leaves `pump_arbiter.py`. The import line is the union. `_map_inputs` keeps main's live/anchor `min(...)` floor and takes this branch's `_floor_lift_k(inp)`, which is the same `start_flow_min_lift_k(...)` expression, extracted. `desired()` keeps `boosted=_boost_live(...)` and main's `settle=_settle(...)`.
  - `coordinator.py`: main's `_actuate_plan`, the cycle's and the duty toggle's shared write tail (N-solve-recompute), now runs `_overlay_boost()`, `_apply_action()` and this branch's `_async_step_tail()` under `tail_lock`, in place of main's frequency and pumps calls.
- Widened to exactly `coordinator.py` `_actuate_plan` and `async_apply_held`. The risk is that the duty toggle now runs the whole step tail (follower, ECL110 publish, frequency, valve, pumps) under a non-reentrant `asyncio.Lock`. By reading, there is no deadlock. The only caller of `async_apply_held` is `switch.py:191`, which spawns it as a task through `off_the_action`. Nothing inside the tail, nor `step_supply`'s locked region, calls it. The ECL110 publish this branch moved out of `_apply_action` into the tail still reaches the toggle path through `_actuate_plan`.
- `served` is never persisted. `arbiter_record.persist_record` writes `written`, `dropped` and `night_before` only.

## Prior findings (755a94316f): resolved

- Main conflict: `git merge-tree --write-tree origin/main 83fcaa71` exits 0 against main e041ac248e (`ev/merge_tree.txt`, `ev/main.txt`). The `served` port is as above. Carry: dismissed: verified here
- `tests/doc_claims.py` comment ratchet: the 41-word sentence is split in two (`03bb4a5ade`), and `tests / fast (3.14, 3/4)` is green at the head. Carry: dismissed: verified here
- Features freeze: the new span moved to `tests/features_plan.py`. Comparing sorted lines removed from `features.py` with lines added to `features_plan.py` gives 6 `R.check` calls on each side. Three removed lines are unmatched: the split sentence and one separator. The 45 added lines are the module header, imports and the 20-line plant copy (`ev/span_move_diff.txt`). `features_plan.py` passes `ALL 6 PLAN FEATURE CHECKS PASSED` (`ev/features_plan_head.txt`). Carry: dismissed: verified here

## Findings

- Follow-up: nothing pins the cycle-side `tail_lock`. Mutant M2 (`ev/mutant_M2.diff`) calls `_actuate_plan`'s `_async_step_tail()` without the lock. It survives block B (`ALL 16 FEATURES BLOCK PASSED`, `ev/blockB_M2.txt`) and the N-solve-recompute block (`ALL 3 FEATURES BLOCK PASSED`, `ev/blockSG_M2.txt`). Block B's `_r11awb_cycle` and `_r11awg_write` (tests/features.py:80707, :81069) re-implement the production cycle with their own `async with ... tail_lock`. So the tick-vs-cycle exclusion is pinned only on the tick side (`D16-s2-01 (invariant 7)`), and no mutation operator draws this mutant. By reading, the same gap held at 765414af, where the lock sat in `_async_update_data`; I did not measure that. Control: a check that holds `tail_lock` while a production cycle (`_async_update_data` or `async_apply_held`) runs, and expects the tail's writers to wait. It must fail under M2 and pass at the head. Carry: R11-ARBITER-PLANT
- Note: round-count: this is the fifth verdict on the PR. The two blocks were a regression (a36a6a73) and a main conflict (755a9431), with merge verdicts between them, so no review-driven re-cut is indicated. Carry: dismissed: the round count is the orchestrator's to weigh

## Evidence

- RESULT head=83fcaa719837d631b73ec2349a3a158186dcf7d7 reviewed-head=765414af4e6ad2bc24aa7f491267e205b8410d9b scope=delta round=5
- RESULT classify=GREEN: `merge_train.py classify 83fcaa71 --pr 3897` printed `GREEN 83fcaa719837d631b73ec2349a3a158186dcf7d7 pending: none red: none` (rc 0, `ev/classify.txt`). The packet's only red is `tests / nightly-status`, which is not in `merge_train.py owed-reds` (`ev/owed-reds.txt`), so it owes no answer.
- RESULT merge-tree=clean main=e041ac248e
- RESULT mutant M1 (`ev/mutant_M1.diff`, `_actuate_plan`'s locked `_async_step_tail()` replaced by `pass`): killed. The N-solve-recompute block reads `1 of 3 FEATURES BLOCK FAILED`. The failing check is `N-solve-recompute: the cycle's write tail the toggle shares runs inside every refresh -- action, frequency, pumps ...` (it ran only `_apply_action` and the bookkeeping steps, `ev/blockSG_M1.txt`). At the head the block reads `ALL 3 FEATURES BLOCK PASSED` (`ev/blockSG_head.txt`). Block B is blind to M1 (`ALL 16` in `ev/blockB_M1.txt` and `ev/blockB_head.txt`), because it drives the tick. Production was restored after each mutant.
- RESULT M2: survives, as under Findings.
- Figures re-derived at the head (`ev/freeze_figures.txt`): `tests/features.py` has 106299 lines against 105273 at main 1059c04a8b (+1026), and the manifest `lines` is 106299. `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`. `tests/ci_budgets.json` moves `script_runs_per_push` 56 -> 58 and `script_runs_full_case_pr` 68 -> 70, and no other row changes.
- Budget raises (step 14): the `lines` raise is the measured growth of the frozen file, and the two ci rows are the stated +1 per lane for one new script. The body's two refused payments, moving the `_pa_`-plant spans and copying the plant, rest on the plant's 35-span closure. I did not re-measure that, and I found no payment the body missed. `budget-raise-gate` is green at the head, on tvofi's approving review 6101092285 at commit 83fcaa71 under mandate 6893738184.
- VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched three-dot against merge base 1059c04a8b (`ev/version_claims_untouched.txt`).
- Not re-run: the finder harnesses and the body's earlier mutation proof. They are unchanged by the delta: the five other production files' own patches are identical, and the three changed files are read above. CI's heavy runs are cited, not re-run: `gate`, `tests / mutation` and `tests / fast` 1-4 are success at the head.
- `review_packet.py render` printed no refusal and no advisory. The packet's carry audit routed 9 of 9 body items, and its figure lint resolved 19 of 19 figures.
