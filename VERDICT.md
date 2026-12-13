Fix review: merge 49fca340229cd3557325267d3dec007787e5325a

bus-nonce: 3b500a9cc510d5150dde9b3d09aa7d04
pending-ci: gate

Round: fifth review of #4254, a delta round over the reviewed head 163be34235d00ae3e787e25e39095bef9ee7a1bc, which held `merge` (nonce f83df4f6). Its scope is `## Review scope: delta`. The delta's one branch-side production change is `_dhw_shortfall_k`'s body in `custom_components/heatpump_optimizer/optimizer.py`, which the review covers. The resolution of the hunks' interaction with #4183 is read below. The review is not widened further: every other production hunk in the delta takes main's text.

## Notes

- Note: body-stale-figure: `## Raise justification` says "The value recorded is the measurement, 21562" against origin/main `72445a43ec`'s 21546. At this head the record is 21597, which the ledger driver summed at the PR-head merge of `98f4f5e8`, and the head measures 21597. origin/main `98f4f5e8` records and measures 21581. The standing raise is therefore still +16 (`module_excess_loc` 21581 -> 21597), and `class_excess_loc` falls by 19 (16778 -> 16759). That is the same +16 the body justifies, against a newer main. The approval is owed under mandate 6893738184 (scope all), in force until 2026-12-15T12:00Z per its recorded grant. `budget-raise-gate` is red as the raise's designed hold. Carry: dismissed: paperwork only; the raise's size is unchanged and recorded equals measured at the head.

## Evidence

- Head measured: `49fca340229cd3557325267d3dec007787e5325a`, equal to the live head (REST `pulls/4254`, re-read 15:34 UTC). `review_carry.py 163be342 49fca340` prints `FRESH-REVIEW`, so this is a delta round. The role contract is current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Branch side before and after the delta (`ev/patchids.txt`): per-file `git patch-id --stable` of `git diff 2c6ade6f 163be342` against `git diff 98f4f5e8 49fca340`. Only the following differ: `optimizer.py`, `tests/features_plan.py`, `tests/closures.json`, `tests/structure_budgets.json` and the mutation ledger.
  - `optimizer.py`'s branch-side patch at the head (`ev/opt_after.diff`) is the reviewed change, minus the hunks main now carries (`_time_mod`, `init_base`, the DHW floor-breach figure), plus `_dhw_shortfall_k`'s new body.
- (1) Hand resolution of b0c60190 (`git show --remerge-diff`, `ev/remerge_b0c60190.txt`):
  - `optimizer.py` hunk 1 keeps the branch's `_hot_water_better` and all of main's `_walk_inputs`, `_dhw_shortfall_k`, `_OFF_DHW_SHORTFALL_K`, `_off_breaches_hot_water` and `_published_walk`. The one edit past the union is `_dhw_shortfall_k` reading through `hot_water_gaps`, the declared payment.
  - Hunk 2 takes main's `_dhw_shortfall_k(...)` call for `dhw_floor_breach_c`. The branch's inline gaps computation it replaces is the same function: same `None`/empty guard, `max(clip(gaps, 0))`.
  - Hunk 3 takes main's one-line `init_base`, identical to the branch's two lines.
  - `tests/features_plan.py` hunk 1 unions the stand-in's fields (`dhw_breach_cost=0.0`, `dhw_shortfall_k=0.0`) over main's `_sco_lo_scores` table. Hunk 2 keeps both appended sections.
  - The head's own merge of `98f4f5e8` has an empty remerge-diff.
  - The body's merge-resolution note matches the diff hunk for hunk.
- (1, cont.) The four follow-up check edits in 573c1f9a and 8c5fbb23 are where the two reviewed changes meet: priced, the combi all-off arm no longer ships. Each keeps main's assertion reachable:
  - The `_SA_ROWS` check keeps main's expectation as its null (with `hot_water_breach_cost` zeroed, the combi row ships the all-off lower bound).
  - `_bp_rank` skips only the `arm == _OFF` call.
  - T2 holds the gate open, as T1 does, so the all-off loop and priced-switch path is still driven.
  - T3's flip is phase-shifted so the walk never repeats under either `_co_optimize` outcome.
  - RESULT `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head: `ALL 318 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0, 481 s (`ev/features_plan_head_tail.txt`).
- (2) `_dhw_shortfall_k` is behaviour-preserving. `ev/eq.py` compares main's body and the head's body (with `hot_water_gaps` inlined verbatim) over 1,000,000 random cases: lengths 0-9, `None`, empty, NaN and ±inf. Result: 0 mismatches (`ev/eq_result.txt`).
- (2, cont.) Mutants at the head on the one-line body, each restored after its run:
  - `return 0.0`: `tests/guard_pins.py` fails 3 of 602, including `7da20bf5 dhw floor breach never negative`, `b373b301 equal-length tank trajectory` and `499eb4d6 long tank trajectory`.
  - `initial=-1e9` (clamp dropped): fails 2 of 602 (`7da20bf5`, `979263b5 empty requirement, no shortfall`).
  - `np.abs(gaps)` (surplus read as shortfall): fails 1 of 602 (`7da20bf5`).
  - The ledger's RETURN_DEL (`pass`): `tests/plan_view.py` fails, `TypeError: '>' not supported between instances of 'NoneType' and 'float'`, as `_dhw_shortfall_k.RETURN_DEL.0e6d27ce.json` records.
  - Baselines at the head: `guard_pins.py` `ALL 602 GUARD PIN CHECKS PASSED` and `plan_view.py` rc 0 (`ev/m_*.log`, `ev/base_*.log`).
  - `cloud-setup.sh --kernels python3 tests/guard_pins.py` reads `red on none` over SkylakeX, Haswell, Sandybridge and Nehalem (`ev/kernels_guard_pins.txt`).
- (3) Dropped pins: the 8 that 573c1f9a deletes are the six `_dhw_shortfall_k.*` (1ce5bbb6 ×3, a87bb4d8, ba9f85cb, 93c615c6) and `_publish_breach_reports.BOOLOP.7b074ff8` and `.CLAMP_DROP.2d734b26`.
  - Each pin's `old` line occurs 0 times in the head's `optimizer.py`.
  - The `a87bb4d8` and `ba9f85cb` lines live on in `hot_water_gaps`, which pins them (`dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8`, `.CMP_BOUND.ba9f85cb`).
  - The other branch-wide deletions against `98f4f5e8` (`_co_optimize`, `optimize` and `_avoid_priced_switches` CMP_BOUND/GUARD_OFF) name `score < best_score - 1e-9`, `candidate.objective_value < fixed_objective - 1e-9` and `score < base - 1e-9`. Each occurs 0 times at the head, so each is a reviewed site this PR replaced.
  - The 4 `_publish_breach_reports` pins this branch kept still name lines present at the head.
- (4) Structure: RESULT `python3 tests/structure.py` at the head gives `class_excess_loc=16759`, `max_class_loc=7522` and `module_excess_loc=21597`, each equal to its record, ending `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure_head.txt`).
  - At origin/main `98f4f5e8` it gives `class_excess_loc=16778` and `module_excess_loc=21581`, each equal to main's record (`ev/structure_main.txt`).
  - One metric rises above origin/main: `module_excess_loc` +16. A mandate approval is owed (Note above).
  - The body's payment `_dhw_shortfall_k` via `hot_water_gaps` is taken and verified behaviour-preserving (2).
  - Not re-derived: the body's per-payment deltas and the `dS +1.1207` figure.
- (5) The carry to R11-COLD-RANK-BOUND-REMEASURE (body item 2ac2fe8c) is in `origin/handoff/audit-r11-roster`'s `wave-r11-groups.json`, verbatim as the body's line (substring match). The group is `not-started` and the carry states its control (`--unpriced`). carry_audit at the head: 4 items routed, 0 unrouted.
- Round note: `vacuous_probe.py --head 49fca340 --base 98f4f5e8` prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (`ev/vp.txt`).
- Merge with main: `git merge-tree --write-tree origin/main 49fca340` exits 0 at origin/main `98f4f5e8`, which is the head's own merge parent (`ev/merge_tree.txt`). VERSION, the manifest, `RELEASE_NOTES.md` and both claim files are untouched (three-dot diff empty).
- Prior findings: the previous verdict's one note (body-stale-line-refs) stays dismissed; the probe now reads rule C 0.
- D12: the delta adds no configuration path. The reviewed matrix stands, and the combi and coil rows the merge touched are the four checks in (1).
- (6) CI at this head:
  - `merge_train.py classify 49fca340... --pr 4254` was polled from 15:05 to 15:35 UTC at about 72 s intervals (`ev/classify.log`). Every line read `WAIT 49fca340229cd3557325267d3dec007787e5325a pending: gate red: none`.
  - Still running at 15:34: `tests / closures`, `tests / coverage` and `tests / mutation`.
  - `tests / replay` completed success, so the synthetic-dhw-only `cpu_ratio` red seen elsewhere did not recur at this head.
  - `tests / fast (3.14)` 1-4/4 and `governance / instrument-self-tests` completed success (`ev/check_runs.txt`).
  - The `gate` failure (job 151113621182) prints `KIND: edit` / `FAIL run(s) [49124320476] at this head are still being judged; their gate decides`. That is a deferral to the push run, not a test red (`ev/gate_job_151113621182.txt`).
  - `budget-raise-gate` is red as the raise's hold (approval-owed). `merge_train.py owed-reds` was read (`ev/owed_reds.txt`).
- Not re-derived: the body's T2 gate-spy figures `(0.4386, 0.3817, False)` and `(0.4386, 0.0, True)`, and T3's `(off, adopted)` spy. The checks they explain pass at the head.
