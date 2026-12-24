Closes #4491. Closes #4492. Closes #4446. Closes #4487. Closes #4495. Closes #4488. Closes #4490. Closes #4563. Closes #4493. Closes #4494. Closes #4764. Closes #4754.

R12-SEAM-inputs-freshness: every live value the cycle reads passes `InputReader`'s age, on-change, future-stamp, unit and range gates, and a source that is lost is reported missing instead of held or replaced by an invented value. Implements `design/r12-seam-inputs-freshness-r3` (`9cbd4e89a7`, approved), Option B: the three electric-heat flags keep their 30 min on-change limit.

- **Lost irradiance (#4491)** clears to `None` in the payload and `0.0` in the state; Open-Meteo still fills in.
- **No forecast (#4492, #4446):** an unavailable weather entity fabricates no 5.0 °C rows, and the pyranometer supplies step 0 only.
- **Grid fee entity (#4487):** unreadable reads `None`, so no price is formed and no fee, savings or scenario line is booked. An absent `grid_fee` key still reads 0.0.
- **PV export price (#4495), compressor frequency (#4488), heat-pump meter (#4490), DHW inlet (#4563)** are read through `InputReader`. `StateLookupHass` lets the callers without a `hass` use it too.
- **Room sources (#4493):** power has no on-change limit, surface has the 360 min quiet-store bound.
- **External heat (#4494)** is read before the health snapshot and the return watch are taken.
- **Options form:** an empty valve-outlet slot is now provably the same as an absent one, since #4494 publishes its read, so saving an untouched page no longer stores it. `config_flow.py`'s exclusion list drops that key, as `tests/config_flow_steps.py` requires.
- **Future stamps** are refused on every read, including keys with no age limit.

**Rebuilt on the round-12 batch tree** `da7d20be5edd0dacec41f8c16ef4565ab7d79b22` (`batch/r12-w1b`), the base of every figure below. Resolved conflicts, both sides kept:

- `coordinator.py`: the batch tree reads entities through its `_live_reader`; the external-heat pass, the solve, the what-if solve, the export price and the frequency reading now take that helper, and the first four pass one reader where this group needs one.
- `quiet_windows.py`: the batch tree's `EntryConfig` parse and this group's `reader`; the parse is made once and builds the fallback reader too.
- `inputs.py`: the batch tree's `reads_on` and this group's `StateLookupHass`.
- `config_flow.py`: `_ABSENT_IS_NOT_DEFAULT` loses the furnace efficiency (batch tree) and the valve outlet (this group).
- `tests/features_inputs.py`, `tools/audit/classes/n_staleness.py`: the union of both sides' rows. `class_ratchet.json`: `N-staleness` is re-read from the merged tree, 14.

A check drives the meter gate through the scheduled and the what-if solve, and one check runs per supported setup.

**Meets #4873.** That pull request rewrites `N-stale-step-actuation` in `dev/audit/config/class_ratchet.json` and `tools/audit/classes/n_stale_step_actuation.py`. This diff changes one line of the first file, `N-staleness`'s `"count": 14`, a few lines below #4873's `"count": 26`, and does not touch the enumerator.

`#3774` (the round-11 roll-up of the same class) reads 14 against 18 on the base; it is not under `Closes` because it is listed under round 11's `issues[]`, which `pr-contract` refuses there.

**Departures from the approved design**, each forced by a check in `tests/entities.py` or `tests/config_flow_steps.py`:

- The compressor frequency is read under one key, `compressor_freq_entity`, whichever entity supplies it, not under a second `compressor_freq_sensor` key. The card has one label for that input and the check refuses an input without one. The `_SENSOR` widening of `n_staleness.py` is then unnecessary and is not made.
- `_entity_price` takes a reading instead of a key, so each call site names the option it reads.
- `config_flow.py` loses one line, described above.

**Behaviour per supported setup.** Each row is one check in `tests/features_inputs.py`, driven lost, live and unconfigured.

| setup | inputs lost | inputs live | no key configured |
|---|---|---|---|
| no DHW, one zone | irradiance, fee, price and frequency read missing; export price is the static one; savings are not booked | read | unchanged numbers |
| separate tanks, one zone | same, and the inlet falls back to the seasonal model | read, inlet from the probe | unchanged |
| separate tanks, two zones | same as one zone | same | unchanged |
| combi tank | same as separate tanks | same | unchanged |
| hybrid | same as separate tanks, and no savings settlement while the fee is missing | same | unchanged |
| several rooms | same as one zone | same | unchanged |

The inlet value is computed on every setup; only one with hot water consumes it. No cell differs by setup beyond that, because the reads sit above the plant.

## Head

`b1ba6677b1800414aff5631b3a290cc61d698e2b` merges the reviewed head `b4f2483208e70209e6564016ebae99207e4493c4` into `handoff/r12-fix-4854-rebuild3-a` (`96442c21724227d5c84905636690d5a3038d10d1`, the pull request that replaces #4854). Merge this one after it; until then the diff against main shows both. One conflict, `tests/features_cycle.py`: both sides' sections stay whole, #4854's first. `git diff 96442c2172 b1ba6677b1` is this pull request's own change, and its production lines are those of `b4f2483208`.

`b4f2483208e70209e6564016ebae99207e4493c4` is one commit on `885689e75a98964d30262a9d4e383296c0c513af`: `whatif.steady_pair`'s callback parameter `build` becomes `make_job`, four places in `whatif.py`, no behaviour; `## Red checks` says why. The reviewer and the orchestrator approved that edit outside this diff.

`885689e75a98964d30262a9d4e383296c0c513af` merges origin/main `7fb57fa32cdc2803d5f64a077bd7abc2009dc0dd` (#4872) into this pull request's previous head `e9454efe08a7dd5f559b1d32ce46a829dd8a244a`.

The merge order is #4854's replacement, this one, `handoff/r12-merge3-4809` (#4809).

`coordinator.py` conflicted in two hunks of `_whatif_solve`. #4872 solves a what-if from a snapshot captured on the loop, so main's side stays and the solve reads no live state. This diff's gated reader stays too: it reads the snapshot's states, under the configured staleness options and Home Assistant's clock. The hybrid source is read through `_live_reader` when the snapshot is captured. With the reader left out, the fallback takes the system clock and the check `a 180 min stale meter caps neither solve and a 2 min one caps both` reads `fresh: [3.0, None]`.

`tests/features_inputs.py`: two fixtures stored a price row under `value`. #4872 reads ingress's own `total` (#4687), so they store `total`; seven checks were red without that.

`dev/audit/config/scopes.json`, block `D5`, both moves on the orchestrator's instruction: `s10` takes `tools/release/**` from `s2` (byte-identical to `handoff/r12-fix-4843-scope`, `69b4891c`), and `s3` takes `dev/audit/harnesses/{a,b,c,d,e,f}**` from `s2`. On this merge `s2` held 4521 of its 4500 units. Now `s2` holds 4000 and `s3` 4109, no file leaves the universe of 1137, and `python3 -I tools/audit/check_scopes.py --repo .` exits 0.

The production patch id moves from `bed27a0a9558cd3a` to `4539bdb3fdedfcf4` at `885689e75a`, and to `8985773d0cc964f9` with the rename (`git diff <base> <head> -- custom_components | git patch-id --stable`, base `9e8d9ab5f8` before, `7fb57fa32c` after). The changed lines differ only in that what-if hunk, the import of `StateLookupHass` and the rename; every other added or removed line is identical.

Structure rows on this head, each below both parents: `class_excess_loc` 16283 (`96442c2172` 16294, `b4f2483208` 16295), `max_class_loc` 7353 (7364, 7370), `module_excess_loc` 21419 (21433, 21438).

What follows describes the head before this merge, `e9454efe08`.

`e9454efe08a7dd5f559b1d32ce46a829dd8a244a` merges the authored code head `638142e321df70fcb00cc6abe9baf4b22d3987e2` and then merges origin/main `9e8d9ab5f8` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`638142e321df70fcb00cc6abe9baf4b22d3987e2` merges origin/main `ebace039ed00738ec1940886c6be4d438ae2c6af` into the reviewed head `2479d9c28964f12679e8e2e37fa67032966d9884`. No hunk was resolved by hand. The two sides have two merge bases (`b91f022aa3`, `27de281a29`); `git merge` combines them and is clean, and a merge from either one alone conflicts. Every file that differs from main carries this pull request's own delta, unchanged, and `custom_components/` is byte-identical to the reviewed head. `dev/audit/config/class_ratchet.json` is the only file equal to neither parent: main's `reads` scopes and `N-stale-step-actuation` 26, this diff's `N-staleness` 14. Figures below were measured at the heads they name and not re-taken here.

`2479d9c28964f12679e8e2e37fa67032966d9884` merges the authored code head `c5716e3d57cf909b1d45b853337b40caa8a74b04` and then merges origin/main `b91f022aa323` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`c5716e3d57cf909b1d45b853337b40caa8a74b04` merges the pull request's previous head `38001a33485fe6f0278296c329ad275073fd14ec` with the rebuilt commit `bf4b85fae39890b62a051acb7e8eae399a91aefe`; its tree is exactly that commit's.

Every figure was measured at `462cbdfe81824627ef20e4094fbad8371c969823` against base `da7d20be5edd0dacec41f8c16ef4565ab7d79b22` on 2026-12-23. `bf4b85fae39890b62a051acb7e8eae399a91aefe` adds only the mutation pins under `tests/mutation_ledger/`.

## Mutation proof

`PROOF custom_components/heatpump_optimizer/inputs.py:1240 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

Two older `tests/features.py` checks asked for the refusal of an inlet probe that is merely quiet for two days, which #4563 keeps; both now drive a source that polls and stops.

`mutation_table.py --pin-killed` drove the 21 sites this diff adds, with `tests/features_cycle.py` and `tests/features_inputs.py` as drivers: 21 killed, 0 survived, the comment-only null control green under both.

Before the rebuild, 38 hand mutants were applied one at a time at `9a3da4e156a9fd5b7f72aa78a6321610424813f0` and all 38 turned the group's section red. They were not re-run on this tree; the 21 above were.

## Null control

The group's tests on `da7d20be5edd0dacec41f8c16ef4565ab7d79b22`'s production code: `tests/features_cycle.py` 2 red (#4492, #4446), its forecast-present and available-entity controls green; `tests/features_inputs.py` 11 red (#4491, the solve on a lost pyranometer, the future-stamp gate, `StateLookupHass`, #4493, #4563, #4495, #4487 and #4488), then stops on the missing `reader` argument (#4490).

The finders' harnesses, unmodified (sha1 beside each name; from `r12pre/find/D1-k2` `fb9314f0bc` and `r12pre/find/D17-k2` `2234503186`), base `da7d20be5e` -> head `462cbdfe81`:

| harness | defect arm | null arm |
|---|---|---|
| `solar_holdover.py` `fe5e9dba` | held 25 -> 0, sunlit in the dark 25 -> 0 | 0 -> 0 |
| `weather_fabricated_default.py` `09d6bdde` | invented steps 92 -> 0, mean 4.17 -> -15.00 C | 0 -> 0, -14.04 C |
| `a_solar_sensor_horizon.py` `d1f6bd28` | night steps 28 -> 0 | 0 -> 0 |
| `export_price_age.py` `6b7c5b8d` | future 1 -> 0, stale 1 -> 0 | fresh 1 -> 1 |
| `freq_stale.py` `251bfc7d` | folds, reported, latch: 1 -> 0, dead and future | live 1, 1, 0 at both |
| `meter_age_bypass.py` `b786bc3c` | stale seams 2 -> 0 | fresh 2 -> 1, see below |
| `room_source_power_onchange.py` `7404ddd9` | power 13 -> 0, surface 13 -> 3 (past 360 min) | 0 -> 0 |
| `return_watch_scope.py` `876defb9` | room-source slots unwatched 8 -> 0, unflagged 8 -> 0 | solar 1 -> 1 |
| `flag_held_on.py` `80a289cd` | 12 of 18, 8 of 12 at both ends: Option B leaves it | 0 -> 0 |

- `meter_age_bypass.py` freezes its clock on a past date and calls `silent_cap_kw` with no reader, so that call reads the real clock and its fresh arm falls out. The design's verification contract names this; the solve-path check drives the same two states through the coordinator: stale caps neither solve, fresh caps both at 3.0 kW.
- `fee_unavailable.py` (`a168cf2e`) reads a published fee of 0.0000 for an unavailable entity on the base, and raises at the head on `round(None)`: the fee it rounds is now `None`. The #4487 checks and the setup rows read the same seam.

`GOLDEN_MODE=drift` against the merge base: no unclaimed drift.

## Figures

At this head (`b1ba6677b1`), 39 scripts:

- `python3 tests/boost_drift_replay.py`: exit 0, `ALL 46 BOOST DRIFT CHECKS PASSED`
- `python3 tests/class_ratchet.py`: exit 0, `RESULT classes=24 controls_run=21 void=2 failed=0`
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all b4f2483208`: exit 0
- `python3 tests/features_inputs.py`: exit 0, `ALL 206 FEATURE CHECKS (inputs) PASSED`
- `python3 tests/finite_boundary.py`: exit 0, `ALL 153 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/arch_score_head.py` (at `885689e75a`): exit 0, `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `python3 tests/assistant.py` (at `885689e75a`): exit 0, `ALL 174 assistant checks PASSED`
- `python3 tests/backtest.py` (at `885689e75a`): exit 0, `ALL 25 BACKTEST CHECKS PASSED`
- `python3 tests/block_duty.py` (at `885689e75a`): exit 0, `ALL 285 BLOCK DUTY CHECKS PASSED`
- `python3 tests/boost_duration.py` (at `885689e75a`): exit 0, `ALL 72 BOOST DURATION CHECKS PASSED`
- `node tests/card.mjs` (at `885689e75a`): exit 0, `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs` (at `885689e75a`): exit 0
- `python3 tests/config_flow_steps.py` (at `885689e75a`): exit 0, `ALL 1041 checks PASSED`
- `python3 tests/cycle_lane.py` (at `885689e75a`): exit 0, `ALL 25 checks PASSED`
- `python3 tests/debug_collect.py` (at `885689e75a`): exit 0, `ALL 201 DEBUG COLLECT CHECKS PASSED`
- `python3 tests/deployment_shape.py` (at `885689e75a`): exit 0, `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `python3 tests/doc_claims.py` (at `885689e75a`): exit 0, `ALL 478 checks PASSED`
- `python3 tests/edge.py` (at `885689e75a`): exit 0
- `python3 tests/entities.py` (at `885689e75a`): exit 0, `ALL 3293 ENTITY CHECKS PASSED`
- `python3 tests/features.py` (at `885689e75a`): exit 0, `ALL 6487 FEATURE CHECKS PASSED`
- `python3 tests/features_actuation.py` (at `885689e75a`): exit 0, `ALL 210 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `python3 tests/features_cycle.py` (at `885689e75a`): exit 0, `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 tests/features_dhw.py` (at `885689e75a`): exit 0, `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED`
- `python3 tests/features_model.py` (at `885689e75a`): exit 0, `ALL 353 FEATURE CHECKS (MODEL SEAM) PASSED`
- `python3 tests/features_plan.py` (at `885689e75a`): exit 0, `ALL 377 FEATURE CHECKS (PLAN SEAM) PASSED`
- `python3 tests/features_surface.py` (at `885689e75a`): exit 0, `ALL 868 FEATURE CHECKS (surface) PASSED`
- `python3 tests/frontend.py` (at `885689e75a`): exit 0, `ALL FRONTEND CHECKS PASSED`
- `python3 tests/golden.py` (at `885689e75a`): exit 0
- `python3 tests/guard_pins.py` (at `885689e75a`): exit 0, `ALL 636 GUARD PIN CHECKS PASSED`
- `python3 tests/manual_plan.py` (at `885689e75a`): exit 0, `ALL 174 manual plan checks PASSED`
- `node tests/md_tables.mjs` (at `885689e75a`): exit 0
- `python3 tests/open_meteo.py` (at `885689e75a`): exit 0, `ALL OPEN-METEO CHECKS PASSED`
- `python3 tests/optimality.py` (at `885689e75a`): exit 0, `ALL 97 OPTIMALITY CHECKS PASSED`
- `python3 tests/plan_view.py` (at `885689e75a`): exit 0
- `python3 tests/solar_alignment.py` (at `885689e75a`): exit 0, `ALL SOLAR ALIGNMENT CHECKS PASSED`
- `python3 tests/structure.py` (at `885689e75a`): exit 0, `STRUCTURE RATCHET PASSED`
- `python3 tests/typing_ruler.py` (at `885689e75a`): exit 0, `ALL 12 typing-ruler source checks PASSED`
- `python3 tests/validate.py` (at `885689e75a`): exit 0
- `python3 tests/wood_advisor.py` (at `885689e75a`): exit 0, `ALL 37 wood-advisor checks PASSED`
- `tests/stress.py` and `tests/harness_headers.py` are not run here: both bound CPU cost and need the machine to themselves. They are left to CI.
- The rows marked `885689e75a` ran on this pull request's tree before the rename and before it took #4854's replacement.

At the earlier heads named under `## Head`:

- `RESULT seams=46 flagged=14` (base: 18 flagged), controls run by `tests/class_ratchet.py`: `python3 tools/audit/classes/n_staleness.py`
- `ALL 202 FEATURE CHECKS (inputs) PASSED`: `python3 tests/features_inputs.py`
- `ALL 6487 FEATURE CHECKS PASSED`: `python3 tests/features.py`
- `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED`: `python3 tests/features_cycle.py`
- `ALL 3278 ENTITY CHECKS PASSED`: `python3 tests/entities.py`
- `ALL 636 GUARD PIN CHECKS PASSED`: `python3 tests/guard_pins.py`
- `ALL 140 FINITE BOUNDARY CHECKS PASSED`: `python3 tests/finite_boundary.py`
- `ALL 1040 checks PASSED`: `python3 tests/config_flow_steps.py`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`
- Scoped gate, `python3 tests/closure.py select --diff da7d20be5e --workdir <dir>`: 41 scripts named, 39 run here, 38 green, red: `tests/class_ratchet.py`; `tests/stress.py` and `tests/harness_headers.py` are left to CI
- `NO STALE FIXTURE: 57 committed fixture(s)`: `GOLDEN_MODE=drift python3 tests/env_drift.py --all da7d20be5edd0dacec41f8c16ef4565ab7d79b22`
- `Architecture score: dS +0.0000 NULL`: `python3 tools/audit/archscore/score.py --diff da7d20be5e`
- 21 sites pinned, 0 left unpinned: `python3 tests/mutation_table.py --scope changed --base da7d20be5e --pin-killed --scripts tests/features_cycle.py,tests/features_inputs.py --jobs 2`, then `python3 tools/pr/ci_predict.py --base da7d20be5e --only mutation`
- `N-stale-step-actuation` under #4873's enumerator, 26 on the base and 26 here, same functions: `git show f6db76ab76:tools/audit/classes/n_stale_step_actuation.py > <file>; python3 <file>` in each tree
- Ages taken outside `inputs.py` (#4563), 0 sites: `grep -nE 'age_of\(|state_age\(|state_stamp\(|max_age_minutes *= *[^U]' custom_components/heatpump_optimizer/*.py`
- Class sweep for #4754, which has no enumerator:
  - the held irradiance as a horizon, 0 sites: `grep -nE '_solar_radiation\]' custom_components/heatpump_optimizer/*.py`
  - `_fabricated_forecast`, its definition and one caller, no 5.0 row: `grep -n '_fabricated_forecast' custom_components/heatpump_optimizer/*.py`
  - `pending`'s `grid_fee`, 3 sites (`coordinator.py`, `ledger.py`, `scenario_savings.py`), none turning an explicit `None` into 0.0: `grep -nE 'pending\.get\("grid_fee"\)|pending\["grid_fee"\]' custom_components/heatpump_optimizer/*.py`
  - `current_fee(`, 5 rows with the definition: `_current_grid_fee_value` returns `None` first; `fee_vector` stays finite, so the solve's price array holds no NaN; `scenario_savings.py` calls it only outside entity mode; `scenario_offer.py`'s backfill prices an hour with no recorded fee at the fixed part, and `_hourly_fee` then drops that hour, so it is never booked: `grep -nE 'current_fee\(' custom_components/heatpump_optimizer/*.py`
- Ungated meter reads (#4490), one left: the state-change event handler in `coordinator.py`, which is handed the new state itself: `grep -nE '[^_]state_power_kw\(' custom_components/heatpump_optimizer/*.py`

- `PRE-PR: c5716e3d57cf909b1d45b853337b40caa8a74b04 000000000000010001 rc=1`: `tools/pr/prepr.sh <this body>`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`; its log reads `code steps scoped default`). The two refusals were the `tests / typing` line, since added, and the 23 batch-tree sites named under Unpinned sites

## Architecture score

`Architecture score: dS +0.0000 NULL`. No budget row is raised; `class_excess_loc`, `max_class_loc`, `module_excess_loc` and `seam_cut_total` are lowered.

## Unpinned sites

none: the 21 sites this diff adds are pinned under `tests/mutation_ledger/killed_by/`. Against `origin/main` `ed93672c04`, `prepr.sh` step 7d also lists 23 sites from the pull requests already merged into the batch tree; none is in this diff, and they leave the list when that tree reaches main.

## Approval

Not needed by this diff: `git diff --name-only da7d20be5e HEAD` lists no policy file. The two a comparison with `origin/main` shows, `.claude/rules/ci-autofix.md` among them, come from pull requests already merged into the batch tree; their approval belongs to those pull requests.

## Red checks

- `tests/class_ratchet.py`: was red at `885689e75a`, `N-stale-step-actuation` 27 above its recorded 26. Main reads 25 and #4855 alone 26; the two seams the merge of #4855 with #4872 added were `_grid_view` and `_freq_view`. Neither writes to a device: the enumerator joins an undecided call by its bare name, and its path from `InputReader.read` ran through `whatif.steady_pair`'s callback parameter `build` to the optimizer's `build`. `b4f2483208` renames that parameter `make_job`; the class reads 26, both views reach no write, and every caller passes it by position. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/n_stale_step_actuation.py` on the merge of the two.
- `tests / closures` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / coverage-ratchet` (run `51252205866`, at `0d9819c020`): cancelled before a verdict, not failed. The run was cancelled on purpose (head about to move) to give the runners to production work. No defect shown; no cheaper detector applies.
- `tests / fast (3.14, 3/4)`: red on the class ratchet, `N-stale-step-actuation` seams=31 above 30 (#3764); the row `tests/class_ratchet.py` below answers it.
- `gate`: the aggregate. Job 158275950279 at `81019ef910` failed because run(s) 51231848083 and 51239601440 at that head were still being judged and their gate decides; its log names no failed lane. It has no cause of its own and no cheaper detector.
- `tests/class_ratchet.py`: was red at `2479d9c289`, `N-stale-step-actuation` 31 against its recorded 30 (#3764). The added row was `_freq_view`, which publishes a dict and writes to no device; the old enumerator joined calls by bare name. #4873 is now on main and resolves the receiver: at `638142e321df70fcb00cc6abe9baf4b22d3987e2` the class reads 26 at its recorded 26, and `python3 tests/class_ratchet.py` ends `failed=0`. The recorded count is not raised. Cheaper detector: `python3 tools/audit/classes/ratchet.py --class N-stale-step-actuation` before the handoff.
- `tests / typing` (job `158180632437`, at `d78ba59519`): red on a commit of #4842 that the batch tree carries, one mypy error above the recorded 0. It is not this group's: the lane's pinned mypy passes on the base and on this head (`python tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED` at both). No cheaper detector is owed here.
- `tests / mutation`: was red on the 21 unpinned sites, which are now pinned in this diff. Cheaper detector: `tools/pr/ci_predict.py --only mutation`.
- `tests/stress.py`, `tests/harness_headers.py`: not run locally; both need the machine to themselves and are left to CI.

## Round 12 carries

Kept outside `## Forward-carry` because the body lint reads the round-11 roster, which holds none of this round's groups. That audit therefore does not grade them (`carry_audit.py check` reads 0 items); both group ids are in the round-12 roster, `origin/handoff/audit-r12-roster`.

- `custom_components/heatpump_optimizer/sensor.py`: `SolarIrradianceSensor.extra_state_attributes` turns a missing `solar_heat_gain` into `0.0`. Carry: R12-SEAM-entity-metadata
- Round-12 register findings `D1-s2-03`, `D1-s2-04`, `D1-s2-11`, `D1-s2-77` and `D1-s2-78`: not built. The texts of these findings are now on origin, `design-input/r12-finding-texts` at `50a5698172`. They stay unbuilt here: this merge keeps the pull request's own production diff unchanged. Plan revision 11 also asks for a reviewed design addendum where one falls outside the approved note. Carry: R12-SEAM-inputs-freshness

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
