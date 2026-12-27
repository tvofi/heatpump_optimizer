Fixer update on top of `ab85cdd4a8648c533b82c547c666095e64dcb173` for PR #4953 (`R12-OWNER-CIRCULATION-PLANNING` Part 1). Resolves blocker 1 (`tests/features_surface.py:13278` plus related branch/merge check mismatches), resolves blocker 2 (`install-away.json` peak memory and `synthetic-dhw-only.json` CPU/loop CPU regressions), keeps `structure.py`, `typing_ruler.py`, `guard_pins.py`, `features_cycle.py`, and `archscore/gate.py` passing without raising any budget, and partially drains blocker 3 (drops 13 stale `killed_by/` pins invalidated by our edits and records 3 verified kills from shard 1/48; 474 added unpinned sites remain for sharded CI `mutation-pin`).

## Head

abcbe0a359e00bd079c3fb59a77d613e71b9fcd8

## Mutation proof

- Blocker 1 (`tests/features_surface.py`): `_why_far` uses `room=18.3` with flat 18.0 C setback (`day_start_hour=0, day_end_hour=24`) so HEAD still triggers `later_floor` with `power_schedule[0] > 0.05`, `upper_temp_trajectory[1] > 18.15`, `floor.zone == "upper"`, `floor.limit_c == 18.0`, and `floor.without_c < 18.0`; `combi store` matches the winning `judge_runs` call instead of `_why_calls[-1]`; the `two zone groups` check asserts `run_why == {}` while `nzone_active` (`2ccf35ebc5`); and four `9fd52f9c1e`-only checks brought in by `334569c3e5` without matching `ledger.py`, `zone_groups.py`, or `zone_learning.py` edits were reverted to `origin/main`. All 1357 surface checks pass.
- Blocker 2 (`solve_gate.async_what_if_cycle`, `FuseWatch.review`, `price_tiles.record`): verified directly that `FuseWatch.review` returns `False` when blocked/fresh and `True` when loaded from store or updated; `price_tiles.record` returns `False` on missing figure and `True` on fold; `async_what_if_cycle` performs 1 build with updated `next_optimization` when all extras return `True`, and 2 builds when any extra returns `False` or `None` (exception or unpatched mock) or when `extras` is empty.
- Blocker 2 (`heat_price.py`, `lockstep.py`, `optimizer.py`): `tests/guard_pins.py` (664/664, including all `_pin_lockstep*` checks) and `derated_cops` / `_heat_cops` checks pass.
- Blocker 3: `tests/mutation_table.py --scope changed --base origin/main --pin-killed --jobs 3 --no-reach-skip --shard 1/48 --scripts tests/features_cycle.py,tests/guard_pins.py` verified null control `away.py:60 NULL_COMMENT` survived both drivers (`features_cycle.py` rc=0 14s, `guard_pins.py` rc=0 34s) and pinned 3 kills (`optimizer.py:3865 CLAMP_DROP` x2 by `tests/guard_pins.py`, `zone_solver.py:202 RETURN_DEL` by `tests/features_cycle.py`).

## Null control

- Blocker 1 on `ab85cdd4a8` vs merge base `df1b732a1b`: on the original `room=19.0` two-zone 500 L fixture, base scored `obj=25.842729875301757` (`energy=19.471984172151792`, `comfort=6.370721371618264`, `power[0]=0.1202`), while HEAD scored `obj=25.58528875208776` (`energy=18.39417053872134`, `comfort=7.191106578636835`, `power[0:20]=0.0`, min upper `17.5169` above the 17.5 C night floor). Scoring base's plan under HEAD's objective reproduced `25.842729875301757` identically, confirming a strictly lower-cost coasting plan rather than an objective bug.
- Blocker 2 before fixes on `ab85cdd4a8`: CI saw `install-away.json` `peak_kib=14704.2` (budget `3740.0`) and `loop_cpu_ratio=0.3929` (budget `0.2503`), and `synthetic-dhw-only.json` `cpu_ratio=3.089` (budget `2.7082`) and `loop_cpu_ratio=0.2641` (budget `0.1838`). Local `ab85cdd4a8` reproduced `synthetic-dhw-only.json` `cpu_ratio=2.249`, `loop_cpu_ratio=0.2689` (`45.0s`), and `install-away.json` `lockstep._evaluate` peaked at `12945.7 -> 13472.4 KiB`. Local `df1b732a1b` base already had `synthetic-dhw-only.json` `loop_cpu_ratio=0.2736`.
- Blocker 2 intermediate check (`lockstep._MAX_BATCH_ROWS=97` without `run_in_order` pairing and `_Descents` release): `install-away.json` cycle 0 peaked at `3765.1 KiB` at `EVAL#300` (25.1 KiB over `3740.0`). Pairing waves in `run_in_order` alone reached `3669 KiB` at `EVAL#950`. Dropping finished `_Descents` and evaluation memos from `kept[]` brought cycle 0 peak through `EVAL#1200` down to `3445 KiB`.

## Figures

- `tests/replay.py --one tests/replay/synthetic-dhw-only.json`: `cpu_ratio=2.0378` (budget `2.7082`), `peak_kib=1996.8` (budget `2686.0`), `loop_cpu_ratio=0.1762` (budget `0.1838`), `seconds=25.6`, all counts `0`, exit `0`.
- `tests/replay.py --one tests/replay/install-away.json` (cycle 0 traced with `tracemalloc.start(1)` bounded at 420s): peak `3445 KiB` through `EVAL#1200` (`cur=1396 KiB`), below `3740.0 KiB` budget (prior local `13472.4 KiB`, CI `14704.2 KiB`); prior clean cycle-2 `loop_cpu_ratio` check measured `0.2041` (budget `0.2503`).
- `tests/features_surface.py`: `1357/1357` passed, exit `0`.
- `tests/features_cycle.py`: `99/99` passed, exit `0`.
- `tests/guard_pins.py`: `664/664` passed, exit `0`.
- `tests/typing_ruler.py`: `12/12` passed (`0` mypy errors, `0` type_ignores growth), exit `0`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`coordinator_private_reach 0 <= 0`, `functions_cc_over_15 24 <= 24`, `in_function_copies 0 <= 0`, `max_class_loc 6598 <= 6598`, `module_excess_loc 19632 <= 19632`, `seam_cut_total 400 <= 400`), exit `0`.
- `tools/audit/archscore/gate.py --base df1b732a1bc4 --head abcbe0a359e0`: `PASS: dS +3.7071 IMPROVES, no gate metric rose` (`duplication_copies 3 -> 2 +3.7054`, `coord_footprint 2498 -> 2495 +0.0017`).

## Red checks

- `tests/mutation_table.py --scope changed --base origin/main --max 0`: exits `1` with `730 unpinned site(s) against 262 at the ratchet base df1b732a1bc45d6b2878ac481414872bb517ddec, 474 of them added by this diff` (the ledger agrees with the deterministic inventory; `0` stale rows). Of the original `452` `ADDED UNPINNED` lines, `405` were already unpinned on `ab85cdd4a8` across 35 files (`optimizer.py: 125`, `zone_solver.py: 84`, `dhw_charges.py: 23`, etc.) and `47` are on lines edited in `e546590fa6`. Shard `1/48` over just `tests/features_cycle.py,tests/guard_pins.py` took ~4m45s for 11 sites (3 pinned, 8 survived to heavier drivers); pinning all 474 sites across 35 closures (`entities.py` alone is `4064.8s`, `features.py` `1436.8s`, `stress.py` `910.8s`) requires sharded CI `mutation-pin` rather than a single 4-CPU seat. No cheaper single-seat detector completes the 35-closure sweep.
- `tests/entities.py`: completed HA entity/config-flow/service/diagnostics/base-class/schedule/sensor/translation sections through line 37183 with zero non-selftest failures before hitting the 600s command ceiling inside the `pr-contract` policy-fixture tail (full `tests/entities.py` takes ~4064.8s in recorded timings).
- `tests/replay.py --one tests/replay/install-away.json`: full 16-cycle run exceeds 240s-420s per-command bounds on 4 CPUs; cycle 0 was measured through `EVAL#1200` (`peak=3445 KiB`). Full CI replay remains the authoritative full-fixture run.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
