Fix review: merge 9e37c828db7d75b082ff2140466485b48b840c1c

bus-nonce: 3c04a1d8d341696028173117ca5efbcf
pending-ci: gate

Round: 3 by reviewed heads; the delta round after the verdict at `63d094e35e89b26de498b77bd787c35f2e4a1e0b` (that verdict was round 2).
Scope: delta. The production delta was read whole; no widening beyond the re-merged `wood_fuel.wood_slots_to_kw`, `plan_step.covering_index`, `drift.stored_instant`, `coordinator._stored_isoformat` and `_current_humidity`.

## Prior findings, resolved

- `coordinator._stored_isoformat`: a naive ISO stamp stays naive, an aware one stays aware, an unrepresentable one gives None (`ev/probe.txt`).
- `drift.stored_instant` through `manual_plan._coerce_awareness`: naive into naive returns the same object (`ev/probe.txt`).
- Main-side reds the prior verdict listed as pending (replay, mutation): `tests / mutation` is success at this head; replay is read by `classify`, see CI state.

## Findings

- Residual: the stress sweep budget (68.54x) has no headroom on the 4-core Xeon 2.10 GHz box: main itself read 67.95, 73.81 and 69.10. It predates this PR and this PR does not move it. Carry: dismissed: pre-existing host margin, main crosses the budget in two of its three runs
- Residual: `carry_audit.py check` counts a `## Findings` bullet only when it holds a lead or non-blocking word; this verdict's first draft, with the bullet above unprefixed and its carry removed, exited 0 with 0 items. Carry: dismissed: an instrument gap outside this diff, stated here for the orchestrator to place

Note: stale-figure: the body's Round 4 table labels `loop_calls` 10565/10660/11071/10652/11071 "this head"; at this head they read 10615/10710/11121/10702/11121 (50 more each, after the merge of main), all under their limits.

## Evidence

- Mutants, hand-planted one per worktree (`ev/mutants_spec.py`, `ev/mutants.txt`): 11 of 11 killed by `tests/dst_checks.py`; the comment-only null survived all four scripts. Killed: naive read as UTC, identity lost, range check off, max exclusive, min exclusive, eager conversion, wall-clock bisect, inner-gap guard off, wood wall-clock overlap, wood end inclusive, humidity wall-clock distance.
- Own probe (`ev/probe.py`): 9600 `covering_index` lookups in five zones across DST changes, 0 wrong; 120 `wood_slots_to_kw` slots across both changes and in summer, 0 wrong; the four range extremes return an instant or None and never raise.
- Scripts at this head (`ev/head_runs.txt`): guard_pins 635, dst_checks 161, manual_plan 160, wood_advisor 32, features_surface 846, features_actuation 207, features_inputs 174, assistant 174, debug_collect 200, doc_claims 476, open_meteo, structure, class_ratchet (failed=0) and cycle_lane 25 all pass, matching the body's counts.
- `tests/entities.py` did not finish here: cut at 1500 s on a contended box (rc 124) after 3273 ok lines; each FAIL line printed is a planted grader control followed by its ok. Its result rests on the CI gate below, not on this run.
- Ratchets against `a1e6856484` (`ev/budgets.txt`): class_excess_loc, max_class_loc, module_excess_loc, seam_cut_total and P1 (51 to 39) only go down; archscore dS +0.0006 IMPROVES. VERSION, manifest, notes, goldens, `tests/features.py`, and the cycle and stress budgets are untouched. Claims hygiene ok.
- `git merge-tree --write-tree origin/main` exits 0.
- Not re-derived here: the finder-harness figures of rounds 1 to 3, the 724 to 643 unpinned-site count and the 65664/120000 parity corpora. The finder harnesses were covered by the earlier rounds, and `tests / mutation` is success at this head.

## Stress figures judged

Six runs, complete (`ev/stress_table.md`, `ev/stress_RESULT.md`), P measured at `0fb93c2a50`; `custom_components/`, `tests/stress.py` and its budgets are byte-identical at this head, so they apply.

- Sweep ratio: mean 70.29 on main, 71.09 on this PR (+1.1%), while main alone spreads 8.6%. Pairs, P minus M: +3.93, -1.62, +0.11.
- Solver CPU: mean 138.1 s on main, 137.4 s on this PR (-0.5%).
- All three P runs exit 1, on the sweep budget; main exits 1 in two of three. Main's shoulder scenario went over its budget twice, this PR's never in the two runs that printed it.
- Judgement: no regression is resolved. Three pairs cannot exclude a cost of a few percent. The source text says pairs 2 and 3 are "at or below M"; pair 3 is +0.11, slightly above, which does not change the reading.

## CI state

`2026-12-23T09:58:39Z rc=3 WAIT 9e37c828db7d75b082ff2140466485b48b840c1c pending: gate red: none`

The `gate` check run 158459283572 reads failure: it belongs to a body-edit run and prints `run(s) [51277956012] at this head are still being judged; their gate decides`. It is not a red on the code. `tests / fast (3.14, 1/4)`, typing, coverage and mutation are success at this head.

Posting note (dispatch seat): the stand-in ciproxy/4808-9e37c828 is PASS at this exact head, and probe/r12-stress-4808 reads HOST for both rows (main itself is over budget on that box).
