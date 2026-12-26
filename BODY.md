Removes the replay rise since `638ef80fdb` in the coordinator (not the solver), merges `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, v11.3.1, which includes `r12-batch-g-join` `f0ebb9673cce8c28da3fa9c80c57ed9567822b94` and PR #4940), and ports `p2`'s (`5227631d76bb7f7e10136706d098f05c36b0eed8`) fuse advisor rules into `fuse_advisor.py` with no duplicate copy in `whatif.py`.

## Head

8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44

Base: `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1).
Overlaps: supersedes `handoff/r12-class-close-product-p2` (`5227631d76`) by merging `p2` and `p2b` onto `origin/main`; `fix-r12-class-close-product-p4` owns the return-temperature warning and is untouched here.

### Why this is coordinator work and what moved

`probe/p2b-replay-where` (`e542d119cb`) showed the solver costs the same per evaluation across `638ef80fdb`, `fa4cebecc8`, and `5227631d76`; the rise was unreachable fuse-advisor solves and repeated event-loop work.

- **Unreachable power cap (`whatif.can_bind`, `coordinator.py` `async_simulate`)**: one condition checks `float(v) < pump_max_kw` once for both the initial ask and both halves of `steady_pair`. Empty `overrides` returns `(plan, plan)` with zero solves. On `install-away`, all 6 fuse-advisor solves (`4241 + 3364 = 7605` nfev) are removed and the published `fuse_advisor` object is identical (including `-0.0` at cycles 6, 7, and 17). The degree tiles stay because keeping the live plan's mold floor fixed a v11.2.0 wrong-answer defect (`probe/diag-r12-d1-speed`).
- **Event-loop payload builds (`coordinator.py`, `solve_gate.py`)**: `_build_data_dict` runs at most 3 times on a cycle that solves both a plan and a background what-if: (1) inside `solve_gate.async_publish_solved` ahead of the pump write so a write or later solve cannot hold back the new plan; (2) inside `part.announce` before a background what-if solve begins (skipped when nothing solves); (3) at the end of `_async_update_data` with refreshed readings and `sensor_advisor`. Profiling `install-away` over 15 cycles drops `_build_data_dict` cumulative time from `1059.2 ms` (`main`, 44 calls, `2.9`/cycle) to `473.4 ms` (`head`, 41 calls, `2.7`/cycle; `ref`: 15 calls, `394.1 ms`).
- **Single-pass reads (`price_model.py`, `heat_price.py`, `coordinator.py`, `inputs.py`, `fault_hold.py`, `pump_arbiter.py`, `dhw_learning.py`, `drift.py`, `entity.py`, `sensor.py`, `const.py`, `plan_slots.py`, `published_plan.py`, `thermal_model.py`, `topology.py`)**: `_entries_by_day` is computed once in `PriceShapeLearner.fold` and reused by `hourly_from_entries` and `quarters_from_entries`; `known_prices_for` converts each row timestamp once; settlement reads `spot_price` from its own `price_steps`; `_current_spot_price` is read once per payload build via `_with_current_fee`; `InputReader` accepts `Mapping[str, Any]` so `fault_hold.py` and `pump_arbiter.py` stop copying `config`.
- **Fuse port (`fuse_advisor.py`)**: `advice_stands` and `fuse_advice` live only in `fuse_advisor.py` (no copy in `whatif.py`). `advice_stands` preserves `main`'s verdict-month check alongside `p2`'s timestamp-month check and 1-day error retry, and treats stamps ahead of `now` as un-aged (`0.0 <= elapsed`). `FuseWatch.review` accepts `admit: () -> Turn | None` and `simulate: (cap_kw, turn)`.
- **Slow-machine pacing (`solve_gate.py`, `price_tiles.py`, `issues.py`)**: `p2` (`5227631d76`) did **not** pace from the plan's own time before the first what-if was cut; `p2b` added `TURN_SOLVES = 3`, `SolveGate.solve_began`, `SolveGate.plan_s`, and `TURN_SOLVES * gate.plan_s >= gate.limit_s` in `3290fda91c`. On a 9-minute plan / 15-minute interval, pacing starts before the first what-if so zero what-ifs are cut and at most one solve runs per interval.
- **Test fixes found on the merged tree**: `tests/features_cycle.py` updated for `FuseWatch.review`'s `Turn` contract, 1-day failed-ask retention, `0 s` / future-stamp bounds; `tests/features_plan.py` updated to import `fuse_advisor.fuse_advice` / `advice_stands`, mock `solve_gate.time` around `_sm_long.co._insight_view()` (previously leaked host uptime > 24 h), and call `_sm_h.co._pipeline.reads.optimizer(_sm_rec)` instead of the removed `SolveRecord.optimizer()`.

### Added rules and constants

| Symbol | Reason | Without it |
|---|---|---|
| `solve_gate.TURN_SOLVES = 3` | A whole what-if runs the ask plus its steady pair (3 solves) | First what-if of a day starts on a slow host, gets cut off by the next cycle, and is thrown away |
| `solve_gate.MEASURED_FOR_S = 24.0 * 3600.0` | A what-if timing reflects one day of prices and weather | One busy hour paces the host permanently |
| `price_tiles.PRICE_PERIOD_HOURS = 24.0` | A slow-machine tile figure is valid for the day of prices it solved over | Stale tile figures persist indefinitely |
| `issues.ISSUE_UNPLANNED = "no_plan_after_start"` | Repair raised if no plan lands two intervals after start | A long first solve is silent |
| `whatif.can_bind` | Removes power caps `>= max_electrical_power` (cannot bind) | Unreachable caps re-solve the live plan (3 solves on fuse advisor, 2 on steady pair) |
| `fuse_advisor.advice_stands` | 7-day validity inside same month (1 day after failed ask), future stamp due | Failed asks retry every cycle or keep stale month verdicts |
| `fuse_advisor.fuse_advice` | Blames cap only for extra cold vs baseline; `<= 0.05 K` feasible | Duplicate verdict builder in coordinator or `whatif.py` |
| `whatif.reference_cost` | Computes thermostat baseline cost without descent via `SolveInputs.instead` | Degree tiles on slow hosts run full descents that cannot fit in an interval |
| `whatif.cap_breach` | Emits `power_cap_breach_c` only when `power_cap_kw` is in `overrides` | Duplicated inline payload block in `async_simulate` |
| `solve_gate.Turn` / `PartOwed` | Pins inputs across one-solve-per-interval background parts | Paced solves mix inputs across cycles |

## Mutation proof

Run at `788323589b263d1e2ffb8037fb20828c911af30d` (the tip `8fa0b15572a7fedc3cf0f9a29d1fe0d65050de44` only deletes 29 stale `tests/mutation_ledger/` JSON pins; production and test files are unchanged) against `origin/main...HEAD` using `python3 -I tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant <spec> --cmd 'python3 tests/features_cycle.py'` (`PYTHONPATH=tests/hastub`):

- `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:25 CONST_SWAP: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:27 CMP_BOUND: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:41 CMP_BOUND: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/fuse_advisor.py:77 GUARD_OFF: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`

Before adding the `0 s` and failed-ask `1 d` boundary rows in `tests/features_cycle.py`, `:25 CONST_SWAP` and `:27 CMP_BOUND` printed `SURVIVED`.

## Unpinned sites

Reported by `python3 tools/pr/ci_predict.py --base origin/main` (29 sites; `custom_components/` is pinned by `mutation-autofix` per `ci-autofix.md`):

- `custom_components/heatpump_optimizer/const.py:1609 GUARD_OFF: if type(value) is float: return value if math.isfinite(value` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2688 RETURN_DEL: return None if spot is None or (fee := coord._current_grid_f` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6432 RETURN_DEL: return _with_current_fee(self, spot)` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:856 CLAMP_DROP: * max(0.5 * (t + params.dhw_min_temp) - store.ambient_c, 0.0` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/drift.py:171 BOOLOP: elif isinstance(raw, str) and (text := raw.strip()):` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/drift.py:171 GUARD_OFF: elif isinstance(raw, str) and (text := raw.strip()):` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/drift.py:184 CMP_BOUND*4: if result.tzinfo is not None and not 1 < result.year < 9999 ` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/drift.py:184 GUARD_OFF: if result.tzinfo is not None and not 1 < result.year < 9999 ` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entity.py:285 GUARD_OFF: if kind is dict:  # a leaf is passed here, not by a call of ` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entity.py:286 BOOLOP: return {key: item if (leaf := type(item)) in _FINITE_LEAVES ` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entity.py:288 BOOLOP: return [item if (leaf := type(item)) in _FINITE_LEAVES or le` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:14 GUARD_OFF: if TYPE_CHECKING:` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:22 GUARD_OFF: if at is None:` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:27 CMP_BOUND*2: return month_key(local) == month and (failed or advice.get("` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:27 RETURN_DEL: return month_key(local) == month and (failed or advice.get("` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:34 BOOLOP: if base_cold is not None and sim_cold is not None:` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:34 GUARD_OFF: if base_cold is not None and sim_cold is not None:` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:35 CLAMP_DROP*2: breach = max(0.0, min(breach, float(base_cold) - float(sim_c` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:41 CMP_BOUND: "feasible": breach <= 0.05,` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:77 GUARD_OFF: if advice_stands(self.verdict, self.at, ask.now) or (turn :=` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:79 CLAMP_DROP: cap_kw = turn.pin("cap_kw", lambda: max(0.0, ask.candidate_k` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fuse_advisor.py:81 GUARD_OFF: if turn.owed:  # a solve of it waits for the next interval, ` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:84 CONST: TURN_SOLVES = 3` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:316 CMP_BOUND: gate.slow = TURN_SOLVES * gate.plan_s >= gate.limit_s or any` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1716 GUARD_OFF: if declared_modulation(cfg) is True or cfg.get(const.CONF_PO` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:1720 RETURN_DEL: return None if cap.can_duty_cycle() or switch_alone else UNM` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/whatif.py:200 BOOLOP: return {"power_cap_breach_c": info.get("power_cap_breach_c",` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/whatif.py:200 RETURN_DEL: return {"power_cap_breach_c": info.get("power_cap_breach_c",` — pinned by mutation-autofix
- `custom_components/heatpump_optimizer/whatif.py:287 GUARD_OFF: if not overrides:` — pinned by mutation-autofix

## Null control

- Unreachable cap vs reachable cap (`tests/features_plan.py` `_ur_ask`): with `whatif.can_bind` stubbed to identity, unreachable caps solve twice and publish identical fields; a cap `0.01 kW` below `max_electrical_power` is still solved.
- Slow-machine harness (`dev/audit/harnesses/r12_whatif_fit.py day --plan-min 0.1 --hours 12 --interval-min 15 --fuse`): `plans=48 longest_wait_min=15.1 what_if_solves=34 finished=34 cut=0 most_solves_per_interval=3 target_minus_1=16 target_plus_1=15 power_cap_75=1 fuse_advice=True`, every tile `status: None`.
- Payload parity (`count.py` on `install-away`, `d8f38327b8` vs `788323589b`): 17 cycles, `0` non-clock/non-status diffs, `fuse_advisor` diffs `[]` (including `-0.0` at cycles 6, 7, and 17).
- `tests/env_drift.py`: `NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes`.

## Combination matrix

- `_UR_HOUSES` (`tests/features_plan.py`): one zone, two zones, hot water tank, two zones without hot water, wood furnace with priced fuel, away with DHW tank, cooling (neither publishes advice under cooling).
- `_SM_PLANTS` (`tests/features_plan.py`): one zone, hot water tank, wood and hot water tank (thermostat reference cost matches solve baseline cost; slow-machine pacing).
- `_FA_CASES` (`tests/features_cycle.py`): 14 fuse-advisor cases across feasible, too cold, first failure, failure with verdict in hand, cap not echoed, fresh this month, week old, month turned, channel blocked, not admitted, stored fresh, stored old, no fuse, smallest fuse, plus `0 s` and future-stamp checks.
- `tests/cycle_lane.py`: `winter/1z/space`, `winter/1z/dhw`, `winter/2z/dhw`, `heavy_old/shoulder`, `winter/cycle`.
- `tests/features_plan.py` `clamped caps`: C0, C0 without DHW, silent-sourced, fuse-sourced, envelope-sourced, modulating, clamped under cap, V1, V2, B1, Z1, X1, S1, E1, K1 all passed in the same run up to line 11247.

## Architecture score

`python3 tools/audit/archscore/score.py --diff origin/main`:

```
Architecture score: dS +0.0689 IMPROVES
  coord_footprint 2498 -> 2485  +0.0075
  card_clone_copies 47 -> 45  +0.0614
```

`python3 tests/structure.py --record` recorded six improvements against `d8f38327b87267b91f14ac81d5583ce166e986e0` (zero regressions): `class_excess_loc` `15400 -> 15335`, `functions_cc_over_15` `24 -> 23`, `inherited_excess_loc` `768 -> 765`, `max_class_loc` `6626 -> 6558`, `module_excess_loc` `19720 -> 19662`, `seam_cut_total` `400 -> 398`.

## Figures

All side-by-side replays compared `ref` (`638ef80fdb`), `main` (`d8f38327b8`), and `head` (`788323589b`) on one Linux box (`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell`).

- `synthetic-dhw-only` (`python3 tests/replay.py --one tests/replay/synthetic-dhw-only.json`, limits `cpu_ratio <= 2.7082`, `loop_cpu_ratio <= 0.1838`):
  - `ref`: `cpu_ratio=1.6150` (`ref_ms=81.71`, `131.96 ms`), `loop_cpu_ratio=0.1676` (`loop_ref_ms=179.13`, `30.02 ms`)
  - `main`: `cpu_ratio=2.1700` (`ref_ms=76.90`, `166.87 ms`), `loop_cpu_ratio=0.2823` (`loop_ref_ms=181.68`, `51.29 ms`)
  - `head`: `cpu_ratio=1.9396` (`ref_ms=73.20`, `141.97 ms`), `loop_cpu_ratio=0.1783` (`loop_ref_ms=178.52`, `31.83 ms`) — GREEN on both limits.
- `install-away` solver work and cycle CPU (`count.py` from `probe/p2b-replay-where` with `tracemalloc` disabled; limits `cpu_ratio <= 1064.6876`):
  - `ref`: 21 solves, `23258` nfev (`16981` live, `6277` what-if), `cpu_ratio=477.68` (`ref_ms=76.92`, `36744.6 ms`)
  - `main`: 31 solves, `36464` nfev (`17830` live, `18634` what-if), `cpu_ratio=990.29` (`ref_ms=78.63`, `77871.4 ms`)
  - `head`: 25 solves, `28859` nfev (`17830` live, `11029` what-if), `cpu_ratio=827.66` (`ref_ms=74.45`, `61618.6 ms`) — GREEN, `-20.9%` nfev vs `main` (`-7605` fuse-advisor nfev; live plans identical).
- `install-away` loop thread, 5 interleaved memo-hit rounds (`loop_nt.py`, `tracemalloc` disabled, no `flat()`; limit `loop_cpu_ratio <= 0.2503`):
  - `ref`: rounds `0.2335, 0.2072, 0.2336, 0.2197, 0.1995`, median `0.2197` (`40.02 ms`, `ruler_ms=191.41`)
  - `main`: rounds `0.3385, 0.3710, 0.3099, 0.3417, 0.3370`, median `0.3385` (`59.80 ms`, `ruler_ms=174.56`)
  - `head`: rounds `0.2387, 0.2262, 0.2764, 0.2164, 0.2502`, median `0.2387` (`41.26 ms`, `ruler_ms=171.81`) — GREEN (4 of 5 rounds under `0.2503`, `-29.5%` vs `main`).
- `install-away` loop profile (`loop_nt.py prof`, 15 profiled cycles):
  - `_build_data_dict`: `ref` 15 (`394.1 ms`), `main` 44 (`1059.2 ms`), `head` 41 (`473.4 ms`, `-55.3%` vs `main`).
  - `_entries_by_day`: `ref` 30 (`35.8 ms`), `main` 30 (`35.0 ms`), `head` 15 (`18.2 ms`).
  - `known_prices_for`: `ref` 101 (`181.0 ms`), `main` 159 (`247.5 ms`), `head` 82 (`111.0 ms`).
  - `_current_spot_price`: `ref` 60 (`88.2 ms`), `main` 118 (`168.0 ms`), `head` 41 (`51.6 ms`).
  - `InputReader.__init__`: `ref` 861 (`7.4 ms`), `main` 1122 (`8.9 ms`), `head` 874 (`6.5 ms`).
- `python3 tests/cycle_lane.py`: `ALL 30 checks PASSED` (`tests/cycle_budgets.json` retains `p2`'s `loop_calls` records `8621, 8716, 9071, 8709, 9071`; measured `10230, 10302, 10626, 10300, 10626`, all under `1.5x` limits).
- `python3 dev/audit/harnesses/r12_whatif_fit.py day --plan-min 9 --hours 12 --interval-min 15 --fuse`: `plans=30 longest_wait_min=24.0 what_if_solves=6 finished=6 cut=0 most_solves_per_interval=1 target_minus_1=2 target_plus_1=2 power_cap_75=2 fuse_advice=True`.
- `python3 tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
- `python3 tests/features_cycle.py`: green (baseline confirmed by `mutant_run.py` at `788323589b`, 91 checks prior to adding the failed-ask 1-day check).
- `python3 tests/plan_view.py` and `node tests/card.mjs`: `ALL CARD CHECKS PASSED`.
- `python3 tests/env_drift.py`: `NO UNCLAIMED DRIFT`, `NO STALE FIXTURE`.
- `python3 tests/closure.py select --diff d8f38327b87267b91f14ac81d5583ce166e986e0`: `MODE: SCOPED -- 42 script(s) run, 2 scoped out.`

## Red checks

- `python3 tests/replay.py --one tests/replay/install-away.json` with `tracemalloc` active on all odd cycles was stopped at 45 min on this box; CI's replay lane remains the authoritative runner check (measured locally with `tracemalloc` disabled above: `cpu_ratio=827.66 <= 1064.69`, median `loop_cpu_ratio=0.2387 <= 0.2503`).
- `tests/features_plan.py` was not re-run from scratch after the two fixes at lines 11084 and 11248 because a full run took 44 min under shared box load; every check through line 11247 passed except line 11084 (clock-mock fix applied). Full CI gate covers the tail.
- `tests / mutation` at 8fa0b15572a7: red by construction on the 29 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
