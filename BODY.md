Repairs main's scheduled Nightly `slow` lane, red on `tests/replay.py`'s `owner-2026-10-30-away.json: cycle_cost` (`cpu_ratio` over its one `COST_BUDGETS` budget 589.6842: runs 47725304194 at 605.5 and 47590023953 at 612.3). Cause: #3736 (D0-s3-02) gave every first space solve beside a hot-water plan a fifth multi-start candidate at the lower bound, a full L-BFGS-B descent plus polish per descent arm. On the owner replay those descents are the added work. Per the orchestrator ruling of 2026-12-07T08:23:02Z (mandate 6893738184), the solver change removes it, with no `COST_CUTS` entry and no budget raise: `_solve_space` no longer descends from the all-off start but hands the all-off plan to `_commit_runs` beside the descent's plans, the mechanism the space-only path already uses for it. An unengaged `_commit_runs` now ships the relaxed plan its scope scores lowest (the first on a tie), where it used to ship `relaxed[0]`, so on every install the true objective still ranks the all-off plan. The cost: on the owner replay, 2 of 32 solves ship a plan scoring higher, and three may-drift goldens move up by 0.12-0.20 %. Numbers are in `## Figures`.

## Head

`9614753e4e5d71840474e3b3c713f37b5d1e31f8` is this PR's head: the reviewed head `9930b7dd78` with origin/main merged (`6bc25711d2`, clean, the claimnotes driver on) and three repair commits for the reds CI read on 2026-12-07.

`98ac7c58c59fc59f72540290d43b30689f71fe72`, cut from origin/main `7a0615c593c0398ae16c68a32314ece1196a5b63`, measured 2026-12-07 between 09:00Z and 11:45Z. The fix is commit `6210b6d93a`, and `98ac7c58c5` claims the golden drift.

Repairs at this head:
- `tests/doc_claims.py` measures the space-only solve, five starts, and the head's `how-it-works.md` stated only the DHW path's four. The paragraph now states five candidates, the all-off plan among them, refined on the space-only path and ranked as it stands beside a hot-water plan. `doc_claims.py`: `ALL 461 checks PASSED`.
- Main's `null control: an unengaged solve ships any relaxed plan unchanged ... the objective never consulted` (added after this branch's base) raised `AssertionError: the objective is not consulted` through the head's unengaged `min(...)`, ending `features.py` before its summary. Production regressed there: a lone relaxed plan is scored for nothing. `_commit_runs` ships a lone plan unscored again and ranks only two or more, in the one `return` line, so `module_excess_loc` stays at its budget (`tests/structure.py`: `STRUCTURE RATCHET PASSED`; a two-line guard read +2). Mutant: ranking a lone plan too re-raises that AssertionError.
- Five `#224 stage 3` headroom-clip checks read `[0,0,0]`. Their stub solver returns 9 kW and their toy objective is the plain sum, under which the all-off plan the commit stage now ranks always scores lowest and ships, so the checks saw the ranking, not the clip. That is the pinned setup wrong by design, not production: those five now score more heat lower (`_ss_heat_obj`, the clip score `-18.0`), so the clipped descent ships and the clip stays pinned (a dropped clip ships 9 kW, scored -27). The other `_ss` checks keep the sum.
- `the first solve (no warm start) adds the three structural seeds ...` pinned five starts with the all-off last; the DHW path now descends from four and the commit stage ranks the all-off plan (this PR's design, pinned by the `_sv` DHW check). The check pins four starts with no all-off among them; five means the descent is back.
- `PYTHONPATH=tests/hastub python3 tests/features.py` at this head: `ALL 6464 FEATURE CHECKS PASSED`.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 7a0615c593...HEAD --mutant '<site>' --cmd "env PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude \"exec(open('<prelude>').read())\" '# --- R11-SEAM-solver: the start set' '_sv_covered = _sv_starts(False, share=1.0)'"`. `<prelude>` is the file `features_block.py --emit-prelude <prelude> '# --- R11-SEAM-solver: the start set' '_sv_covered = _sv_starts(False, share=1.0)'` writes from the head. Every mutant `--list` draws on the diff:

```
PROOF custom_components/heatpump_optimizer/optimizer.py:719 LINE_REVERT: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:719 RETURN_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:719 CONST_SWAP: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:5139 STMT_DEL: killed by tests/features.py, which the diff changed; green on the head and on an inert edit
```

Two mutants by hand, against the same block:
- The deleted `starts.append(_lower_bound_start(bounds))`, re-added in `_solve_space`, fails `the DHW path's first multi-start descends from no all-off start ...`, 1 of 8.
- The unengaged ranking's `*(() if dhw is None else (dhw,))`, dropped to `scope[1](x)`, raises `TypeError: <lambda>() missing 1 required positional argument: 'dhw'` in the unengaged-commit check.

At this head, the ranking's line is `optimizer.py:721`: `custom_components/heatpump_optimizer/optimizer.py:721 LINE_REVERT` (the base's `return relaxed[0], scope` restored) is killed by `tests/features.py`. The same block prints `1 of 8 FEATURES BLOCK FAILED`, failing `an unengaged commit stage ships the relaxed plan its scope scores lowest ...`, the check this PR wrote for that ranking.

An earlier cut put the list on the `_commit_runs(..., 300,` line, and `CONST_SWAP` survived there (maxiter 300 -> 301, a pre-existing literal). The list moved to its own line, so the diff no longer touches the literal.

## Null control

Failing test first: the block above with the head's `tests/features.py` and the merge base's `optimizer.py` prints `2 of 8 FEATURES BLOCK FAILED`. The two that fail are `the DHW path's first multi-start descends from no all-off start ...` (detail `1 DHW multi-starts, 1 commit stages`) and `an unengaged commit stage ships the relaxed plan its scope scores lowest ...`. At the head it prints `ALL 8 FEATURES BLOCK PASSED`. The space-only checks of D0-s3-02 and D0-s2-01 pass at both ends: the space-only start set and commit stage are untouched.

Goldens: `GOLDEN_MODE=drift GOLDEN_REF=7a0615c593 python3 tests/env_drift.py --all 7a0615c593` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`. Of the 56, one moved and is claimed (`start_below_band`). Three may-drift fixtures moved plan-only (`direct_flow_carnot`, `flat_prices`, `fuse_guard`), and every other scenario is byte-identical or a may-drift fixture that did not move. The space-only scenarios are among the byte-identical ones. That is the null control for the unengaged ranking: there `relaxed` is `[descent, all-off]`, and the descent started from the all-off plan too, so it never scores above it.

## Figures

- The cause, stage CPU over one owner replay at the merge base (scratch probe `probe.py`, sha1 54c60ebe1d9834ff268a6e9bbbe1792d4567c404, wrapping `_multi_start_minimize`, `_commit_runs` and `_lbfgsb_run`; one 4-core box, BLAS on one thread). Total 2051.6 CPU-s over 16 cycles. The multi-start called from `_solve_space`: 32 calls, 1738.7 s. Descents whose start is the lower bound: 77 runs, 228.8 s, before their polishes.
- The cut, owner replay process CPU, base -> head, in parallel on one box: `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 bash -c 'time python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json'`. 1875.2 -> 1525.7 CPU-s (-18.6 %). The run's own `cost`: `cpu_ratio` 458.4 -> 450.0, at `ref_ms` 44.06 -> 36.30. The ratio is over each process's own reference solve, which contention moved by 18 %. On one common reference the cycle CPU (`cpu_ratio x ref_ms`) is 20198 -> 16334, -19.1 %. Projected onto the scheduled Nightly's ref23 readings (605.5 and 612.3): 490-496, inside (294.8, 589.7]. CI's own `tests / replay` and Nightly draws are the authority.
- The same cut, measured by a second scratch probe (`probe3.py`, sha1 71e33d68d1423d241e1dd794ca595a3001ce16a7, three replays in parallel): main 2051.8 CPU-s, this head's fix 1727.9 (-15.8 %). A variant that kept the all-off plan out of the commit stage and compared it after the commit read 1726.0.
- Plan cost on the owner replay (`probe3.py`): every `optimize` result's `objective_value` base vs head, 32 solves. 30 are identical. Two rise: cycle 8 964.0343 -> 964.7810 (+7.75e-04 rel) and cycle 22 460.2539 -> 461.0703 (+1.77e-03 rel). The compare-after variant read the same 32 values.
- Goldens that moved, `optimize`'s `objective_value` base -> head (scratch `gobj.py`, sha1 057f6fb3a7e4d1e1a46abdd58ddc91c47b1f4dba, around `golden.capture`): `start_below_band` 6099.8017 -> 6099.8072 (+9.0e-07 rel; `compressor_starts` 5 -> 4; `predicted_cost` 107.148797 -> 107.150262), claimed. `direct_flow_carnot` 90.7070 -> 90.8164 (+0.12 %), `flat_prices` 91.2083 -> 91.3928 (+0.20 %), `fuse_guard` 75.4101 -> 75.5520 (+0.19 %): may-drift, plan only. On those days the descent from the all-off start found a lower basin. Ranking the all-off plan as it stands keeps D0-s3-02's floor, that nothing ships above the all-off plan, but not that basin.
- `PYTHONPATH=tests/hastub python3 tests/optimality.py` at the fix: `ALL 85 OPTIMALITY CHECKS PASSED`.
- `python3 tests/structure.py`: passes. Its first cut read `class_excess_loc` +3 and `module_excess_loc` +6, paid by shortening this diff's own comment and docstring. No budget was re-recorded.
- `python3 tools/audit/archscore/score.py --diff 7a0615c593`: `Architecture score: dS +0.0000 NULL`.
- Gate scope: `python3 tests/closure.py select --diff 7a0615c593` prints `MODE: SCOPED -- 35 script(s) run, 5 scoped out`. Run here: the `features.py` block above, `golden.py`/`env_drift.py` (drift), `optimality.py` and `structure.py`; CI runs the rest.

Alternatives, and why each lost:
1. A `COST_CUTS` entry and a re-derived owner budget (about 807): a budget raise, which the brief and the ruling refuse.
2. Dropping the all-off plan from the DHW path altogether: reverts D0-s3-02.
3. Comparing the all-off plan with the commit's result after `_commit_runs`, inside `_solve_space`: the same CPU and the same 32 plans, but a second ranking beside the one `_commit_runs` already is. Unengaged installs would need it anyway.
4. Skipping duplicate L-BFGS-B runs from byte-identical starts (`probe2.py`): 34 of 457 runs, 4.2 of 2224 CPU-s, too little to matter.

D12 combination matrix. The diff reaches the DHW axis (the `_solve_space` start set and commit list) and the control surface's engagement (`start_price > 0` or `clamp_planned_levels`: which branch of `_commit_runs` runs):

| DHW | engaged | priced stop | behaviour | tested by |
|---|---|---|---|---|
| absent | no | - | relaxed = [descent, all-off]; the lowest-scoring ships, always the descent | goldens byte-identical (`winter_single_no_dhw`, `wide_band` and the rest); block check `an unengaged commit stage ...` |
| absent | yes | either | unchanged code path | `cycling_cost` (may-drift) did not move; the block's space-only commit check |
| present | no | - | no all-off descent; the all-off plan is ranked beside the descent's | block check `the DHW path's first multi-start ...` (`_mk_golden(dhw=True)`); `start_below_band` claimed |
| present | yes (clamp) | no | the all-off plan goes through `_best_runs` | owner replay, 32 solves above (buffer, wood tank and coil, two zones) |
| present | yes | yes | the all-off plan is scored in `rescope(all-off)`'s bound, as `_best_runs` scopes every candidate | not driven separately here: CI's `features.py` priced-stop blocks |

Buffer, wood, two-zone, valve and combi fixtures without DHW are byte-identical. With DHW, `winter_two_zone_dhw`, `wood_coil`, `wood_two_tank`, `valve_storage*` and `winter_single_dhw` did not move. Cooling and zones beyond two reach `_solve_space` only through the same start set and commit list, so they have no separate row.

## Red checks

- `tests / mutation`: red at the head CI last graded. On the first cut of this repair, the mutation predictor read two added sites in `_commit_runs` as unpinned. The repair then folded them into one `return` line (`optimizer.py:721`, under `## Unpinned sites`), and `prepr.sh`'s `ci predict` at this head predicts no red. The cheaper detector already exists and ran: `prepr.sh`'s `unpinned sites` step named the sites before handoff, at a standing cost of under a second per run. No new detector is owed.

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:721 RETURN_DEL`: pinned by `mutation-autofix`. Killed by `tests/features.py`: the `R11-SEAM-solver: the start set` block (`features_block.py`, the prelude as under `## Mutation proof`) prints `ALL 8 FEATURES BLOCK PASSED` at the head and raises `TypeError: zip() argument after * must be an iterable, not NoneType` with the line replaced by `pass`. Ranking a lone plan too, the line's other half, raises main's `AssertionError: the objective is not consulted` in the full `features.py` (run at the two-line cut).

## Forward-carry

none

## Friction

- r11-nightly-slow-lane: unenforced: no tracked seat instrument dispatches Nightly (`grep -rniE 'dispatch.*nightly|nightly.*dispatch' tools/audit/seat .claude/workflows tools/ci` finds none; `nightly.yml` takes `workflow_dispatch` with input `lanes`). The dispatch on this head is left to the orchestrator. Carry: dismissed: the brief routes it to the orchestrator.
- r11-nightly-slow-lane: cost: `tools/audit/seat/failure_logs.sh` takes a pull-request number, so a scheduled run's job log was read with `gh api repos/tvofi/heatpump_optimizer/actions/jobs/<job>/logs`. Carry: dismissed: one read, no repair owed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

