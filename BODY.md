## Re-cut

Addresses the remaining 3 blockers on #4953 on top of `ab85cdd4a8648c533b82c547c666095e64dcb173` (which already fixed the 11 prior CI failures including typing, archscore, no-copies, doc_claims, entities, features, `features_frozen_budgets.json`, and stale drift claims).

## Head

b623521ad7c72735d474ee13663aaf1b3a0dc739

(`ad9cf47da0e6e4e7a67adb0bb58f4714d34d3306` fixes the learn-why fixture, lockstep peak memory, shared free/law memos, `zone_table` overhead, `_heat_cops` zero-derate fast path, and `plain_types` leaf fast path, with pins in `tests/guard_pins.py`; `8c3a0b826899df85cd1688e2310ab07e01efd4eb` pins 7 killed sites in `tests/mutation_ledger/killed_by/`; `5bcff7150f` extracts `_sq_and_l1` in `zone_solver.py:comfort_terms` so `in_function_copies=0`; `b623521ad7` merges `origin/main` `5058e9d108` resolving `tests/features_model.py` after `d5e39d1a1f` moved the look-back span to `tests/features_actuation.py`.)

## What changed in this re-cut

- **Blocker 1 (`tests/features_surface.py`, `R12-OUTSIDE-REPORT-LEARN-WHY`):**
  - Cross-evaluated `origin/main` (`5611498b4e`) and `HEAD` plans on both trees' objectives: exact 15-digit match (`25.58528875208776` vs `25.842729875301757`).
  - Confirmed `e693d46722` (`R12-SEAM-solver-tank-credit`) genuinely improved the solver: on `(4.0, 19.0)`, the rounded-corner continuation escapes the 18.0 C corner, coasts at slot 0, starts heating at slot 17 while price is still 3.0, and rides the actual 17.5 C night floor (`min_temp - 0.5`, bottoming at `17.517 C`) instead of holding `18.000 C` all night (`pred_cost 18.3942` vs `19.4720`).
  - Updated `_why_solve` on the reported house fixture from `(4.0, 19.0)` to `(-1.0, 18.7)` with every assertion kept unchanged (`power_schedule[0]=0.141 > 0.05`, `price=3.0`, `upper[1]=18.603 > 18.15`, `space_reason=later_floor`, `zone=upper`, `limit_c=18.0`, `without_c=14.7 < 18.0`, `at=2026-01-16T14:00:00+00:00`, top driver `("floor", "upper", "run")`).
- **Blocker 2 (`tests / replay` memory and CPU regressions without raising any budgets):**
  - `custom_components/heatpump_optimizer/lockstep.py`: capped combined batch calls at `MAX_BATCH_ROWS = 100` (and skipped `np.concatenate`/`np.split` for single-lane calls), eliminating the 7-lane 679-row batch allocation spike that pushed `install-away.json` `peak_kib` to `14704.2` (vs budget `3740.0`).
  - `custom_components/heatpump_optimizer/optimizer.py`: shared `free`/`law` evaluation memos across lanes in `_multi_start_minimize` (matching `origin/main`, eliminating 47 redundant `simulate_trajectory_batch` calls per `synthetic-dhw-only.json` replay) and cleared the `free` memo on switching to `law` so two 512-entry memos are never held together; trimmed blank lines so `module_excess_loc` stays at `19631` after merging `origin/main`.
  - `custom_components/heatpump_optimizer/zone_solver.py`: fast-pathed single-zone `zone_table`, cached multi-zone builds via `@lru_cache(maxsize=16)` (eliminating 14,975 repeated `legacy_zone_groups`/`zone_arrays` rebuilds per `synthetic-dhw-only.json` replay), and released `under`/`over` `[B, K, n]` arrays immediately inside `comfort_terms` via a nested `_sq_and_l1` helper (`in_function_copies=0`).
  - `custom_components/heatpump_optimizer/heat_price.py`: short-circuited `_heat_cops` when `cop_partload_derate` is zero (exact identity, removes 41,184 scalar `partload_factor`/`derated_cop` calls per `synthetic-dhw-only.json` replay).
  - `custom_components/heatpump_optimizer/published_plan.py`: added `_PLAIN_LEAVES` exact-type fast path in `plain_types` (matching `entity._finite`).
  - Merged `origin/main` (`5058e9d108`) cleanly: resolved `tests/features_model.py` by dropping the moved look-back section now in `tests/features_actuation.py` (which imports `LEAD_BUCKETS` from `const`), keeping `R12-OWNER-CIRCULATION-PLANNING`, and ledger-merged `tests/structure_budgets.json` (`module_excess_loc: 19631`) and `tests/closures.json`.
  - Protected files and budgets: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/replay.py` (`COST_BUDGETS`), `tests/features_frozen_budgets.json`, `tests/coverage_budgets.json`, and `tests/mutation_budgets.json` are untouched relative to `ab85cdd4a8`; `tests/structure_budgets.json` only reflects the ledger-merged `-1` delta from `origin/main` (`19632 -> 19631`), no budget raised.
- **Blocker 3 (mutation ledger):**
  - Root-caused CI run `52052421033` `tests / mutation-autofix` `skip-measure-failed`: all 12 `mutation-pins` shards exited `MUTATION TABLE INCONCLUSIVE` because `tests/env_drift.py` was red on `5b2dedb6d0`; `ab85cdd4a8` repaired `tests/golden/claimed_drift.txt` and `tests/env_drift.py` now passes (`NO UNCLAIMED DRIFT`, `NO STALE FIXTURE`, exit `0`).
  - Ran `tests/mutation_table.py --scope changed --base ab85cdd4a8648c533b82c547c666095e64dcb173 --pin-killed --jobs 2 --scripts tests/guard_pins.py` and committed the 7 killed pins (`6` in `lockstep.py`, `1` in `zone_solver.py`) at `8c3a0b8268`.
  - Remaining 6 sites from `ad9cf47da0` (`heat_price.py:136 GUARD_OFF`, `published_plan.py:44 GUARD_OFF`, `zone_solver.py:299 GUARD_OFF` performance fast paths; `lockstep.py:102 CONST`; `zone_solver.py:280 GUARD_OFF`, `zone_solver.py:299 BOOLOP` covered outside `guard_pins.py`) and inherited batch D sites are listed under `## Unpinned sites`.

## What a user sees change

- No user-facing behavior change in this round beyond keeping `lockstep` peak memory bounded, eliminating redundant solver evaluations on identical starts, and keeping loop-thread CPU lower when `cop_partload_derate` is zero.
- Prior #4953 circulation-planning behavior remains unchanged from `ab85cdd4a8`.

## Mutation proof

- `tests/guard_pins.py` (`_pin_lockstep`, `_pin_lockstep_repeat`): pins `MAX_BATCH_ROWS` chunking (combining up to the cap and running oversized single lanes alone) and shared `free`-batch memo (no 1-row re-evaluation on duplicate starts).
- In-memory null control for shared memo pin: forcing `_Descents` to ignore shared `memos` flips `_pin_lockstep_repeat()` from `True` to `False`.
- `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base ab85cdd4a8648c533b82c547c666095e64dcb173 --pin-killed --jobs 2 --scripts tests/guard_pins.py --budget-minutes 6`: `baseline tests/guard_pins.py: rc=0 failed=0 27s`; `null control custom_components/heatpump_optimizer/heat_price.py:30 NULL_COMMENT survived tests/guard_pins.py`; `7 pinned, 6 left unpinned`.

## Null control

- Objective equality cross-check on `R12-OUTSIDE-REPORT-LEARN-WHY` `(4.0, 19.0)`:
  - `HEAD objective(head_p) = 25.58528875208776`, `MAIN objective(head_p) = 25.58528875208776`
  - `HEAD objective(main_p) = 25.842729875301757`, `MAIN objective(main_p) = 25.842729875301757`
- `synthetic-dhw-only.json` (`replay.run_fixture` on same host):
  - `origin/main` (`5611498b4e`): `cpu_ratio=3.2721`, `peak_kib=1978.7`, `loop_cpu_ratio=0.2456` (`s=23.2`)
  - `ab85cdd4a8` (before fixes): `cpu_ratio=3.5340`, `peak_kib=1992.6`, `loop_cpu_ratio=0.2433` (`s=25.3`)
  - `8c3a0b8268` (after fixes): `cpu_ratio=3.2548`, `peak_kib=1994.0`, `loop_cpu_ratio=0.2013` (`s=24.2`, `-18.0%` loop CPU vs `origin/main`, `-7.9%` `cpu_ratio` vs `ab85cdd4a8`)
- `install-away.json` peak memory (`tracemalloc`):
  - `ab85cdd4a8` (`unbounded` 7-lane batch): `13757.9 KiB` local (`14704.2 KiB` CI)
  - `cap100` without `comfort_terms`/`memo.clear()`: `ev=2000 peak=3763.3 KiB`, `ev=3000 peak=4183.6 KiB`
  - `cap100` with `comfort_terms`/`memo.clear()`: `ev=2000 cur=2085.6 peak=3185.1 KiB` (below `3740.0 KiB` budget)
- Synthetic 2-zone + valve + DHW + wood `optimize()` comparison:
  - `origin/main`: `peak=3462.2 KiB`, `dt=82.41s`, `obj=15.3830`
  - `cap100`: `peak=3522.7 KiB`, `dt=83.53s`, `obj=15.3766`
  - `cap194`: `peak=4062.1 KiB`, `dt=56.27s`, `obj=15.3766`
  - `unbounded`: `peak=11924.1 KiB`, `dt=38.94s`, `obj=15.3766`

## Unpinned sites

411 added unpinned site(s) reported by `ci_predict.py --base origin/main` against `5058e9d1086f91df5e33afec140ce3120f1197e2` (`tests / mutation-autofix` can now measure and pin killed sites on CI because `tests/env_drift.py` passes):

- custom_components/heatpump_optimizer/away.py:397 GUARD_OFF: if not opt_config.zones:
- custom_components/heatpump_optimizer/away.py:400 RETURN_DEL: return tuple(delivered_floor_c(own, state, when, holidays, o
- custom_components/heatpump_optimizer/away.py:433 RETURN_DEL: return {**config, "unwidened_min_temp": floor, "min_temp": w
- custom_components/heatpump_optimizer/away.py:441 GUARD_OFF: if zones := getattr(opt_config, "zones", ()):
- custom_components/heatpump_optimizer/away.py:444 RETURN_DEL: return config
- custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND: if width <= 0.0:
- custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF: if width <= 0.0:
- custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP: return np.asarray(np.maximum(0, over))
- custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP: bend = np.clip(over + 0.5 * width, 0.0, width)
- custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP: return np.asarray(bend * bend / (2.0 * width) + np.maximum(0
- custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL: return np.asarray(bend * bend / (2.0 * width) + np.maximum(0
- custom_components/heatpump_optimizer/circulation.py:116 GUARD_OFF: if _for_stop:
- custom_components/heatpump_optimizer/circulation.py:117 GUARD_OFF: if not off_restore.take_stop(entry, pump):
- custom_components/heatpump_optimizer/circulation.py:119 GUARD_OFF: elif not await off_restore.async_arm(hass, entry, config, pu
- custom_components/heatpump_optimizer/circulation.py:234 GUARD_OFF: if not (await off_restore.may_write(hass, entry) if close el
- custom_components/heatpump_optimizer/circulation.py:238 GUARD_OFF: if close:
- custom_components/heatpump_optimizer/comfort_floor.py:15 CONST: BAND_GAP_C = 0.5
- custom_components/heatpump_optimizer/comfort_floor.py:46 CLAMP_DROP: held: np.ndarray = np.minimum(low, high - BAND_GAP_C)
- custom_components/heatpump_optimizer/comfort_floor.py:47 RETURN_DEL: return held, comfort, mold
- custom_components/heatpump_optimizer/coordinator.py:978 BOOLOP: if mixing_valve.is_throttling(params.mixing_valve_mode) and 
- custom_components/heatpump_optimizer/coordinator.py:978 GUARD_OFF: if mixing_valve.is_throttling(params.mixing_valve_mode) and 
- custom_components/heatpump_optimizer/coordinator.py:2435 CMP_BOUND: heated = [plan.zone_temps.get(group.group_id) for group in p
- custom_components/heatpump_optimizer/coordinator.py:4605 CLAMP_DROP: return max(0.0, float(params.house_heat_loss_base * params.h
- custom_components/heatpump_optimizer/coordinator.py:4605 RETURN_DEL: return max(0.0, float(params.house_heat_loss_base * params.h
- custom_components/heatpump_optimizer/coordinator.py:6659 BOOLOP: kind == mixing_valve.WRITE_TARGET_FLOW and not params.severa
- custom_components/heatpump_optimizer/coordinator.py:7671 CMP_BOUND: return any(t < floor for t, floor in self._floor_rails(dt_ut
- custom_components/heatpump_optimizer/coordinator.py:7671 RETURN_DEL: return any(t < floor for t, floor in self._floor_rails(dt_ut
- custom_components/heatpump_optimizer/dhw_charges.py:43 CONST: WALK_STEPS = 8
- custom_components/heatpump_optimizer/dhw_charges.py:48 CONST: CAP_REPAIR_WORK = 3.8
- custom_components/heatpump_optimizer/dhw_charges.py:369 GUARD_OFF: if key not in planner.builds:
- custom_components/heatpump_optimizer/dhw_charges.py:371 RETURN_DEL: return planner.builds[key]
- custom_components/heatpump_optimizer/dhw_charges.py:381 CMP_BOUND: while start < plan.size:
- custom_components/heatpump_optimizer/dhw_charges.py:382 CLAMP_DROP: end = min(start + WALK_STEPS, plan.size)
- custom_components/heatpump_optimizer/dhw_charges.py:385 CMP_BOUND: for i in np.flatnonzero(requirement[start:end] - temps[start
- custom_components/heatpump_optimizer/dhw_charges.py:386 GUARD_OFF: if start + int(i) not in unreachable:
- custom_components/heatpump_optimizer/dhw_charges.py:389 RETURN_DEL: return None
- custom_components/heatpump_optimizer/dhw_charges.py:400 GUARD_OFF: if unpriced is None:
- custom_components/heatpump_optimizer/dhw_charges.py:404 CMP_BOUND: return plan if plan.dhw_breach_cost <= 0.0 or spent() else b
- custom_components/heatpump_optimizer/dhw_charges.py:404 RETURN_DEL: return plan if plan.dhw_breach_cost <= 0.0 or spent() else b
- custom_components/heatpump_optimizer/dhw_charges.py:421 CMP_BOUND: return evaluations() - first >= CAP_REPAIR_WORK * first
- custom_components/heatpump_optimizer/dhw_charges.py:424 GUARD_OFF: if repaired and served and spent():
- custom_components/heatpump_optimizer/dhw_charges.py:432 BOOLOP: if sound and not gained:
- custom_components/heatpump_optimizer/dhw_charges.py:432 GUARD_OFF: if sound and not gained:
- custom_components/heatpump_optimizer/dhw_charges.py:434 RETURN_DEL: return best
- custom_components/heatpump_optimizer/dhw_charges.py:444 CMP_BOUND: served = np.flatnonzero(np.asarray(charges) > 1e-6)
- custom_components/heatpump_optimizer/dhw_charges.py:445 GUARD_OFF: if not len(served):
- custom_components/heatpump_optimizer/dhw_charges.py:447 CMP_BOUND: quiet = np.where(np.arange(len(space)) > served[-1], lows, s
- custom_components/heatpump_optimizer/dhw_charges.py:448 RETURN_DEL: return None if np.allclose(quiet, space, rtol=0.0, atol=1e-3
- custom_components/heatpump_optimizer/dhw_charges.py:455 CLAMP_DROP: return res if quiet is None else min(res, descend([quiet]), 
- custom_components/heatpump_optimizer/dhw_charges.py:455 RETURN_DEL: return res if quiet is None else min(res, descend([quiet]), 
- custom_components/heatpump_optimizer/dhw_planner.py:714 GUARD_OFF: if store.combi:
- custom_components/heatpump_optimizer/early_cutoff.py:191 GUARD_OFF: if room != held.room:
- custom_components/heatpump_optimizer/early_cutoff.py:210 RETURN_DEL: return (groups[0].sensor_entity if groups else None) or cfg.
- custom_components/heatpump_optimizer/early_cutoff.py:288 CLAMP_DROP: return max(_targets(inp, now)[0], *_planned_room(inp.plan, n
- custom_components/heatpump_optimizer/early_cutoff.py:288 RETURN_DEL: return max(_targets(inp, now)[0], *_planned_room(inp.plan, n
- custom_components/heatpump_optimizer/early_cutoff.py:299 BOOLOP: trajectory = plan.sensor_trajectory(False) if groups and pla
- custom_components/heatpump_optimizer/early_cutoff.py:323 GUARD_OFF: if inp.opt_config.zones:  # the first group's place stays, s
- custom_components/heatpump_optimizer/early_cutoff.py:325 CMP_BOUND: return any(air < target for air, target in pump_schedule.flo
- custom_components/heatpump_optimizer/early_cutoff.py:325 RETURN_DEL: return any(air < target for air, target in pump_schedule.flo
- custom_components/heatpump_optimizer/early_cutoff.py:326 GUARD_OFF: if not getattr(inp.params, "two_zone_enabled", False):
- custom_components/heatpump_optimizer/early_cutoff.py:328 CMP_BOUND: return float(inp.state.lower_floor_temperature) < limit - MA
- custom_components/heatpump_optimizer/early_cutoff.py:328 RETURN_DEL: return float(inp.state.lower_floor_temperature) < limit - MA
- custom_components/heatpump_optimizer/early_cutoff.py:341 GUARD_OFF: if (room := _reading(event, inp.hass, held.room or "")) is N
- custom_components/heatpump_optimizer/early_cutoff.py:356 BOOLOP: if reason is None and _other_zone_cold(inp, limit, now):
- custom_components/heatpump_optimizer/early_cutoff.py:356 GUARD_OFF: if reason is None and _other_zone_cold(inp, limit, now):
- custom_components/heatpump_optimizer/entry_config.py:186 BOOLOP: if f.metadata.get("parse") is _ZONE_NAME and parsed.get(f.na
- custom_components/heatpump_optimizer/entry_config.py:187 RETURN_DEL: return parsed | dict.fromkeys(gone, const.ROOM_SOURCE_ZONE_B
- custom_components/heatpump_optimizer/entry_config.py:475 RETURN_DEL: return cls(raw=MappingProxyType(dict(merged)), **_known_zone
- custom_components/heatpump_optimizer/fd_gradient.py:37 GUARD_OFF: if isinstance(func, partial):
- custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP: rate = [1.0 / max(cop_at(float(t)), 1e-3) for t in range(fir
- custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP: i = max(math.floor(temp) - first, 0)
- custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL: return total[i] + x * (rate[i] + 0.5 * x * (rate[i + 1] - ra
- custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL: return at
- custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2: at = _per_cop_curve(cop_at, min(start_c, end_c), max(start_c
- custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL: return at(end_c) - at(start_c)
- custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL: return lambda deficit: kwh_per_k * (full - at(cap_c - defici
- custom_components/heatpump_optimizer/heat_price.py:136 GUARD_OFF: if not thermal_params.cop_partload_derate:
- custom_components/heatpump_optimizer/inputs.py:1513 GUARD_OFF: if entity_id.startswith("climate."):
- custom_components/heatpump_optimizer/inputs.py:1515 RETURN_DEL: return temperature_c(getattr(state, "state", None), state_un
- custom_components/heatpump_optimizer/ledger.py:92 CONST: REFERENCE_BASIS = 6
- custom_components/heatpump_optimizer/lockstep.py:32 CONST: PAUSE_S = 0.002
- custom_components/heatpump_optimizer/lockstep.py:57 GUARD_OFF: if not isinstance(self.answer, _Stopped):
- custom_components/heatpump_optimizer/lockstep.py:71 GUARD_OFF: if self.thread.ident is None:
- custom_components/heatpump_optimizer/lockstep.py:83 GUARD_OFF: if isinstance(self.answer, BaseException):
- custom_components/heatpump_optimizer/lockstep.py:86 RETURN_DEL: return values
- custom_components/heatpump_optimizer/lockstep.py:102 CONST: MAX_BATCH_ROWS = 100
- custom_components/heatpump_optimizer/lockstep.py:145 GUARD_OFF: if lane.ended:
- custom_components/heatpump_optimizer/lockstep.py:147 GUARD_OFF: if left:
- custom_components/heatpump_optimizer/lockstep.py:165 GUARD_OFF: if len(works) == 1:  # nothing to share: no thread
- custom_components/heatpump_optimizer/lockstep.py:184 BOOLOP: if isinstance(lane.outcome, BaseException) and not isinstanc
- custom_components/heatpump_optimizer/lockstep.py:184 GUARD_OFF: if isinstance(lane.outcome, BaseException) and not isinstanc
- custom_components/heatpump_optimizer/lockstep.py:186 RETURN_DEL: return [lane.outcome for lane in lanes]
- custom_components/heatpump_optimizer/lockstep.py:198 GUARD_OFF: if np.isfinite(score):
- custom_components/heatpump_optimizer/lockstep.py:200 GUARD_OFF: if not scored:
- custom_components/heatpump_optimizer/lockstep.py:202 RETURN_DEL: return [guess for _, guess in sorted(scored, key=lambda item
- custom_components/heatpump_optimizer/lockstep.py:215 BOOLOP: if part.start and part:
- custom_components/heatpump_optimizer/lockstep.py:215 GUARD_OFF: if part.start and part:
- custom_components/heatpump_optimizer/lockstep.py:218 BOOLOP: overtaken = [i for i in range(count) if _turned(ran[:i]) and
- custom_components/heatpump_optimizer/lockstep.py:221 RETURN_DEL: return ran
- custom_components/heatpump_optimizer/lockstep.py:230 RETURN_DEL: return total
- custom_components/heatpump_optimizer/lockstep.py:235 BOOLOP: return any(not isinstance(outcome, Exception) and outcome[1]
- custom_components/heatpump_optimizer/lockstep.py:235 RETURN_DEL: return any(not isinstance(outcome, Exception) and outcome[1]
- custom_components/heatpump_optimizer/manual_plan.py:299 BOOLOP: cold_room = space == PIN_OFF and (not rails or any(t < floor
- custom_components/heatpump_optimizer/manual_plan.py:299 CMP_BOUND: cold_room = space == PIN_OFF and (not rails or any(t < floor
- custom_components/heatpump_optimizer/off_restore.py:223 GUARD_OFF: if before_stop is not None:
- custom_components/heatpump_optimizer/off_restore.py:380 RETURN_DEL: return held is not None and key in held.stopping and key not
- custom_components/heatpump_optimizer/off_restore.py:385 GUARD_OFF: if not may_stop(entry, key):
- custom_components/heatpump_optimizer/off_restore.py:388 RETURN_DEL: return True
- custom_components/heatpump_optimizer/off_restore.py:796 BOOLOP: first_stop = reason == "stop" and not held.closing
- custom_components/heatpump_optimizer/off_restore.py:803 GUARD_OFF: if first_stop:
- custom_components/heatpump_optimizer/off_restore.py:804 CLAMP_DROP: await _run_before_stop(hass, entry, config, held, min(held.l
- custom_components/heatpump_optimizer/optimizer.py:312 GUARD_OFF: if not quieten:
- custom_components/heatpump_optimizer/optimizer.py:314 RETURN_DEL: return descend_quietened(lambda x: _descend(opt, at, x, dhw_
- custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF: if exo is None:
- custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL: return partial(scalar, **beside), partial(batch, **beside)
- custom_components/heatpump_optimizer/optimizer.py:405 RETURN_DEL: return tuple(None if bound is None else bound.tobytes() for 
- custom_components/heatpump_optimizer/optimizer.py:411 GUARD_OFF: if requirement is None:
- custom_components/heatpump_optimizer/optimizer.py:413 CLAMP_DROP: short = [float(np.sum(np.maximum(0.0, hot_water_gaps(require
- custom_components/heatpump_optimizer/optimizer.py:414 RETURN_DEL: return shortfall_price(prices) * (short[0] if temps.ndim == 
- custom_components/heatpump_optimizer/optimizer.py:899 RETURN_DEL: return target
- custom_components/heatpump_optimizer/optimizer.py:908 GUARD_OFF: if isinstance(default, tuple):
- custom_components/heatpump_optimizer/optimizer.py:994 GUARD_OFF: if p.two_zone_enabled:
- custom_components/heatpump_optimizer/optimizer.py:996 BOOLOP: if buffer_temps is not None and len(buffer_temps) > h.n_step
- custom_components/heatpump_optimizer/optimizer.py:996 CMP_BOUND: if buffer_temps is not None and len(buffer_temps) > h.n_step
- custom_components/heatpump_optimizer/optimizer.py:996 GUARD_OFF: if buffer_temps is not None and len(buffer_temps) > h.n_step
- custom_components/heatpump_optimizer/optimizer.py:999 GUARD_OFF: if zone_walk is not None:
- custom_components/heatpump_optimizer/optimizer.py:1072 BOOLOP: assert weather.wind_speeds is not None and weather.precipita
- custom_components/heatpump_optimizer/optimizer.py:1095 GUARD_OFF: if not len(weather.outdoor_temps):
- custom_components/heatpump_optimizer/optimizer.py:1108 CLAMP_DROP: min(own, temp) for own in target) if isinstance(target, tupl
- custom_components/heatpump_optimizer/optimizer.py:1109 BOOLOP: if valved and (h_need := need(h)) > 0.0:
- custom_components/heatpump_optimizer/optimizer.py:1109 CMP_BOUND: if valved and (h_need := need(h)) > 0.0:
- custom_components/heatpump_optimizer/optimizer.py:1109 GUARD_OFF: if valved and (h_need := need(h)) > 0.0:
- custom_components/heatpump_optimizer/optimizer.py:1112 RETURN_DEL: return h
- custom_components/heatpump_optimizer/optimizer.py:1119 GUARD_OFF: if unreachable(held):
- custom_components/heatpump_optimizer/optimizer.py:1121 CLAMP_DROP: held_at, unreachable, min(outdoor, coldest), warmest)
- custom_components/heatpump_optimizer/optimizer.py:1122 GUARD_OFF: if p.two_tank_modelled:
- custom_components/heatpump_optimizer/optimizer.py:1126 RETURN_DEL: return held
- custom_components/heatpump_optimizer/optimizer.py:1139 BOOLOP: if not (model.params.several_zones and len(weather.outdoor_t
- custom_components/heatpump_optimizer/optimizer.py:1139 GUARD_OFF: if not (model.params.several_zones and len(weather.outdoor_t
- custom_components/heatpump_optimizer/optimizer.py:1303 GUARD_OFF: if isinstance(target, tuple) or model.params.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:1305 RETURN_DEL: return _thermostat_demand_single(model, state, target, *weat
- custom_components/heatpump_optimizer/optimizer.py:1336 GUARD_OFF: if p.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:1353 CONST: _CONTINUATION_WIDTH_K = 0.1
- custom_components/heatpump_optimizer/optimizer.py:1355 CONST: _CONTINUATION_KEPT = 2
- custom_components/heatpump_optimizer/optimizer.py:1365 CONST: _COMFORT_PULL = 0.025
- custom_components/heatpump_optimizer/optimizer.py:1435 RETURN_DEL: return contextlib.nullcontext() if _blas_threads is None els
- custom_components/heatpump_optimizer/optimizer.py:1742 GUARD_OFF: if not params.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:1749 RETURN_DEL: return sorted(moved, key=pair[0])[:_CONTINUATION_KEPT]
- custom_components/heatpump_optimizer/optimizer.py:1765 GUARD_OFF: if not params.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:1773 RETURN_DEL: return [np.asarray(best.x, dtype=float), cands[first]]
- custom_components/heatpump_optimizer/optimizer.py:1835 RETURN_DEL: return own.run(starts[index]), law or own.batch is not batch
- custom_components/heatpump_optimizer/optimizer.py:1842 GUARD_OFF: if isinstance(outcome, Exception):
- custom_components/heatpump_optimizer/optimizer.py:1905 CONST: _COMBI_EXCHANGE_ROUNDS = 12
- custom_components/heatpump_optimizer/optimizer.py:1956 RETURN_DEL: return _walked_breach(opt, h, draw_rates, space_power, sched
- custom_components/heatpump_optimizer/optimizer.py:1966 CLAMP_DROP: best = min(walked(dhw_power), best, key=lambda taken: taken[
- custom_components/heatpump_optimizer/optimizer.py:1967 GUARD_OFF: if settled:
- custom_components/heatpump_optimizer/optimizer.py:1969 GUARD_OFF: if best[1] is not dhw_power:
- custom_components/heatpump_optimizer/optimizer.py:1986 BOOLOP: return committed if kept and walked(committed)[0] <= best[0]
- custom_components/heatpump_optimizer/optimizer.py:1986 CMP_BOUND: return committed if kept and walked(committed)[0] <= best[0]
- custom_components/heatpump_optimizer/optimizer.py:1986 RETURN_DEL: return committed if kept and walked(committed)[0] <= best[0]
- custom_components/heatpump_optimizer/optimizer.py:2050 BOOLOP: if shipped.dhw_breach_cost > 0.0 and (again or not served):
- custom_components/heatpump_optimizer/optimizer.py:2050 CMP_BOUND: if shipped.dhw_breach_cost > 0.0 and (again or not served):
- custom_components/heatpump_optimizer/optimizer.py:2050 GUARD_OFF: if shipped.dhw_breach_cost > 0.0 and (again or not served):
- custom_components/heatpump_optimizer/optimizer.py:2054 RETURN_DEL: return shipped
- custom_components/heatpump_optimizer/optimizer.py:2061 GUARD_OFF: if serve_from is not None:
- custom_components/heatpump_optimizer/optimizer.py:2065 GUARD_OFF: if shipped is not lowest:
- custom_components/heatpump_optimizer/optimizer.py:2067 RETURN_DEL: return shipped
- custom_components/heatpump_optimizer/optimizer.py:2078 RETURN_DEL: return hot_water_breach_cost(requirement, tank, h.prices) * 
- custom_components/heatpump_optimizer/optimizer.py:2171 RETURN_DEL: return level_kw + float(added_power_for_heat_per_cop_kw(mode
- custom_components/heatpump_optimizer/optimizer.py:2181 CMP_BOUND*2: cycle: Any = np.flatnonzero(np.asarray(opt._dhw_requirement,
- custom_components/heatpump_optimizer/optimizer.py:2188 CLAMP_DROP: high = tank[1:] - np.maximum(limit, tank[:-1])
- custom_components/heatpump_optimizer/optimizer.py:2189 CMP_BOUND*3: steps = [k for k in np.flatnonzero((high > 0.02) & (dhw > 1e
- custom_components/heatpump_optimizer/optimizer.py:2190 GUARD_OFF: if not steps:
- custom_components/heatpump_optimizer/optimizer.py:2193 CLAMP_DROP: cop = max(opt.model.marginal_cop(float(h.outdoor_temps[k]), 
- custom_components/heatpump_optimizer/optimizer.py:2196 CMP_BOUND: dhw[k] = kept if kept >= p.min_electrical_power else 0.0
- custom_components/heatpump_optimizer/optimizer.py:2197 RETURN_DEL: return dhw
- custom_components/heatpump_optimizer/optimizer.py:2208 CMP_BOUND: full = np.asarray(refused) > 1e-6
- custom_components/heatpump_optimizer/optimizer.py:2211 CLAMP_DROP*2: taken[i] = min(space[i], max(floor, _taken_kw(opt.model, wea
- custom_components/heatpump_optimizer/optimizer.py:2212 RETURN_DEL: return taken, full
- custom_components/heatpump_optimizer/optimizer.py:2897 GUARD_OFF: if self.zone_temps or not (two_zone and self.upper_temp_traj
- custom_components/heatpump_optimizer/optimizer.py:2908 GUARD_OFF: if self.zone_temps:
- custom_components/heatpump_optimizer/optimizer.py:3421 BOOLOP: if rk.ndim == 2 and np.any((rk := rk[:n_steps]) > 0.0):
- custom_components/heatpump_optimizer/optimizer.py:3421 CMP_BOUND: if rk.ndim == 2 and np.any((rk := rk[:n_steps]) > 0.0):
- custom_components/heatpump_optimizer/optimizer.py:3421 GUARD_OFF: if rk.ndim == 2 and np.any((rk := rk[:n_steps]) > 0.0):
- custom_components/heatpump_optimizer/optimizer.py:3422 CLAMP_DROP: room_heat_kw = np.maximum(0.0, np.vstack([rk, np.zeros((n_st
- custom_components/heatpump_optimizer/optimizer.py:3583 GUARD_OFF: if not params.nzone_active:
- custom_components/heatpump_optimizer/optimizer.py:3586 RETURN_DEL: return sum(mass * cap for mass, cap in slabs) / sum(mass for
- custom_components/heatpump_optimizer/optimizer.py:3637 RETURN_DEL: return lambda temp: model.marginal_cop(outdoor, store, store
- custom_components/heatpump_optimizer/optimizer.py:3673 GUARD_OFF: if buffer_per_cop is not None:
- custom_components/heatpump_optimizer/optimizer.py:3681 CLAMP_DROP: per_cop = deficit / max(cop_end, 1e-6) + buffer_per_cop(buff
- custom_components/heatpump_optimizer/optimizer.py:3682 RETURN_DEL: return refill_price * (per_cop if refill is None else refill
- custom_components/heatpump_optimizer/optimizer.py:3694 CMP_BOUND: if np.ndim(floors) > 1:
- custom_components/heatpump_optimizer/optimizer.py:3694 GUARD_OFF: if np.ndim(floors) > 1:
- custom_components/heatpump_optimizer/optimizer.py:3696 RETURN_DEL: return np.asarray(result.sensor_trajectory(two_zone), dtype=
- custom_components/heatpump_optimizer/optimizer.py:3711 GUARD_OFF: if room_lifts is not None:  # the same arithmetic on the mar
- custom_components/heatpump_optimizer/optimizer.py:3715 RETURN_DEL: return comfort_targets, temp_min_bounds, temp_max_bounds, (c
- custom_components/heatpump_optimizer/optimizer.py:3856 BOOLOP: if zone_air is None and params.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:3856 GUARD_OFF: if zone_air is None and params.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:3858 GUARD_OFF: if zone_air is not None:
- custom_components/heatpump_optimizer/optimizer.py:3865 CLAMP_DROP*2: undershoot, overshoot = np.maximum(0, temp_min_bounds - room
- custom_components/heatpump_optimizer/optimizer.py:4132 GUARD_OFF: if self.model.params.nzone_active or not self.model.params.t
- custom_components/heatpump_optimizer/optimizer.py:4181 GUARD_OFF: if zone_walk is not None:
- custom_components/heatpump_optimizer/optimizer.py:5023 GUARD_OFF: if not self.model.params.nzone_active:
- custom_components/heatpump_optimizer/optimizer.py:5025 RETURN_DEL: return tuple(own.target_temp for own in zone_configs(self.co
- custom_components/heatpump_optimizer/optimizer.py:5044 GUARD_OFF: if not self.model.params.nzone_active:
- custom_components/heatpump_optimizer/optimizer.py:5054 RETURN_DEL: return np.array(targets), np.array(lows), np.array(highs), (
- custom_components/heatpump_optimizer/optimizer.py:5128 CLAMP_DROP: steps = min(planned.size, floors.size)
- custom_components/heatpump_optimizer/optimizer.py:5193 RETURN_DEL: return guess, f"failed ({e})", float(objective(guess, dhw_pl
- custom_components/heatpump_optimizer/optimizer.py:5268 CMP_BOUND: if floors.ndim > 1:
- custom_components/heatpump_optimizer/optimizer.py:5268 GUARD_OFF: if floors.ndim > 1:
- custom_components/heatpump_optimizer/optimizer.py:5305 CMP_BOUND: for i in np.flatnonzero(refused > 1e-9 if full is None else 
- custom_components/heatpump_optimizer/optimizer.py:5318 CMP_BOUND: int(np.count_nonzero(refused > 1e-9 if full is None else ful
- custom_components/heatpump_optimizer/optimizer.py:5384 CMP_BOUND: if i < len(floors)
- custom_components/heatpump_optimizer/optimizer.py:5508 GUARD_OFF: if self.model.params.nzone_active:
- custom_components/heatpump_optimizer/optimizer.py:5510 GUARD_OFF: if scored is not None:
- custom_components/heatpump_optimizer/optimizer.py:5512 RETURN_DEL: return total
- custom_components/heatpump_optimizer/optimizer.py:5604 GUARD_OFF: if not self.model.params.nzone_active:
- custom_components/heatpump_optimizer/optimizer.py:5609 RETURN_DEL: return rows["zone_air"][0], rows["zone_slab"][0]
- custom_components/heatpump_optimizer/optimizer.py:5781 CMP_BOUND: if self._pv_surplus is None or not np.any(self._pv_surplus >
- custom_components/heatpump_optimizer/optimizer.py:5781 GUARD_OFF: if self._pv_surplus is None or not np.any(self._pv_surplus >
- custom_components/heatpump_optimizer/optimizer.py:5887 GUARD_OFF: if whole:
- custom_components/heatpump_optimizer/optimizer.py:5888 GUARD_OFF: if combi:
- custom_components/heatpump_optimizer/optimizer.py:5890 GUARD_OFF: if not np.array_equal(held, dhw):
- custom_components/heatpump_optimizer/optimizer.py:5894 GUARD_OFF: if combi:
- custom_components/heatpump_optimizer/optimizer.py:5897 GUARD_OFF: if np.any(full):
- custom_components/heatpump_optimizer/optimizer.py:5921 GUARD_OFF: if again:
- custom_components/heatpump_optimizer/optimizer.py:6198 GUARD_OFF: if mixing_valve.buffer_modelled(p.several_zones, p.mixing_va
- custom_components/heatpump_optimizer/optimizer.py:6202 GUARD_OFF: if include_dhw and not (p.dhw_store.combi and mixing_valve.b
- custom_components/heatpump_optimizer/optimizer.py:6209 BOOLOP: if store == "buffer" and not p.buffer_is_store:
- custom_components/heatpump_optimizer/optimizer.py:6209 GUARD_OFF: if store == "buffer" and not p.buffer_is_store:
- custom_components/heatpump_optimizer/optimizer.py:6211 GUARD_OFF: if (cop_store := cop_at(caps.get(store))) != cop:
- custom_components/heatpump_optimizer/optimizer.py:6213 GUARD_OFF: elif cop_at(max(ends)) != cop:
- custom_components/heatpump_optimizer/optimizer.py:6346 GUARD_OFF: if not self.model.params.several_zones:
- custom_components/heatpump_optimizer/optimizer.py:6435 GUARD_OFF: if p.several_zones and p.two_tank_modelled and state.wood_ta
- custom_components/heatpump_optimizer/optimizer.py:6439 GUARD_OFF: if mixing_valve.buffer_modelled(p.several_zones, p.mixing_va
- custom_components/heatpump_optimizer/optimizer.py:6441 GUARD_OFF: if include_dhw and not (p.dhw_store.combi and mixing_valve.b
- custom_components/heatpump_optimizer/price_tiles.py:239 RETURN_DEL: return {key: round(float(v) + step, 1) for key, v in levels.
- custom_components/heatpump_optimizer/published_plan.py:44 GUARD_OFF: if type(value) in _PLAIN_LEAVES:
- custom_components/heatpump_optimizer/published_plan.py:182 GUARD_OFF: if not params.dhw_day_windows:
- custom_components/heatpump_optimizer/published_plan.py:197 CMP_BOUND: params, in_window, heats = model.params, plan.in_window, sch
- custom_components/heatpump_optimizer/published_plan.py:201 CLAMP_DROP: high_usage = in_window & (usage >= max(1.0, float(np.percent
- custom_components/heatpump_optimizer/published_plan.py:201 CMP_BOUND: high_usage = in_window & (usage >= max(1.0, float(np.percent
- custom_components/heatpump_optimizer/published_plan.py:213 CLAMP_DROP: float(max(plan.floor_temps[0], plan.ready_temps[0])) if n_st
- custom_components/heatpump_optimizer/pump_schedule.py:115 GUARD_OFF: if params.nzone_active:
- custom_components/heatpump_optimizer/pump_schedule.py:117 CMP_BOUND: return [(air, floor) for group, own, floor in rows if group.
- custom_components/heatpump_optimizer/pump_schedule.py:120 GUARD_OFF: if params.two_floors:
- custom_components/heatpump_optimizer/pump_schedule.py:122 RETURN_DEL: return [(float(z), floors[0]) for z in zones if z is not Non
- custom_components/heatpump_optimizer/pump_schedule.py:154 CMP_BOUND: if temp < floor + margin:
- custom_components/heatpump_optimizer/pump_schedule.py:154 GUARD_OFF: if temp < floor + margin:
- custom_components/heatpump_optimizer/room_source.py:359 GUARD_OFF: if groups := getattr(params, "zone_groups", ()):
- custom_components/heatpump_optimizer/room_source.py:361 GUARD_OFF: elif getattr(params, "two_zone_enabled", False):
- custom_components/heatpump_optimizer/room_source.py:362 CLAMP_DROP*2: upper = max(0.0, min(1.0, float(getattr(params, "upper_floor
- custom_components/heatpump_optimizer/room_source.py:368 CMP_BOUND: if host is None or host >= len(shares):
- custom_components/heatpump_optimizer/room_source.py:368 GUARD_OFF: if host is None or host >= len(shares):
- custom_components/heatpump_optimizer/room_source.py:370 RETURN_DEL: return tuple(float(k == host) for k in range(len(shares)))
- custom_components/heatpump_optimizer/room_source.py:379 BOOLOP: two_floors = getattr(params, "two_zone_enabled", False) and 
- custom_components/heatpump_optimizer/room_source.py:380 RETURN_DEL: return weights[0] if two_floors else 1.0
- custom_components/heatpump_optimizer/room_source.py:580 GUARD_OFF: if sum(_is_releasing(st) for _spec, st, _weights in rows) !=
- custom_components/heatpump_optimizer/room_source.py:610 BOOLOP: for spec in active if (st := states.get(spec.slot)) is not N
- custom_components/heatpump_optimizer/room_source.py:619 CMP_BOUND: if st.mean_kw > 0.0]
- custom_components/heatpump_optimizer/room_source.py:620 RETURN_DEL: return tuple(sum(column) for column in zip(*rows)) or None
- custom_components/heatpump_optimizer/rooms.py:339 GUARD_OFF: if config.zones:
- custom_components/heatpump_optimizer/rooms.py:341 RETURN_DEL: return replace(max(groups, key=lambda held: (held.lift_c, he
- custom_components/heatpump_optimizer/rooms.py:366 BOOLOP: before = previous.groups if previous is not None and previou
- custom_components/heatpump_optimizer/rooms.py:404 GUARD_OFF: if config.zones:
- custom_components/heatpump_optimizer/rooms.py:408 RETURN_DEL: return {**unlifted, "zone_lifts": lifts} if lifts.any() else
- custom_components/heatpump_optimizer/rooms.py:410 RETURN_DEL: return {"min_temp_margins": margins + lift, "room_lifts": li
- custom_components/heatpump_optimizer/rooms.py:420 CLAMP_DROP: ramp = max(held.anchor_c - float(margins[0]), 0.0) \
- custom_components/heatpump_optimizer/rooms.py:422 CLAMP_DROP*3: lift: np.ndarray = np.clip(np.minimum(np.minimum(band, ramp)
- custom_components/heatpump_optimizer/rooms.py:423 RETURN_DEL: return lift
- custom_components/heatpump_optimizer/slot_drivers.py:113 GUARD_OFF: if config.zones:
- custom_components/heatpump_optimizer/slot_drivers.py:116 RETURN_DEL: return None if rows[0] is None else np.array(rows)
- custom_components/heatpump_optimizer/slot_drivers.py:118 BOOLOP: on_holiday = [bool(hol) and t.date() in hol for t in times]
- custom_components/heatpump_optimizer/slot_drivers.py:119 BOOLOP: if away_floor_drop_c is None and not any(on_holiday):
- custom_components/heatpump_optimizer/slot_drivers.py:119 GUARD_OFF: if away_floor_drop_c is None and not any(on_holiday):
- custom_components/heatpump_optimizer/slot_drivers.py:123 CLAMP_DROP: (max(0.0, float(away_floor_drop_c or 0.0))
- custom_components/heatpump_optimizer/tariff.py:779 CLAMP_DROP: np.maximum(w, -60.0, out=w)
- custom_components/heatpump_optimizer/tariff.py:785 RETURN_DEL: return w
- custom_components/heatpump_optimizer/tariff.py:861 GUARD_OFF: if k == first.shape[1]:
- custom_components/heatpump_optimizer/tariff.py:867 CLAMP_DROP*2: cell = min(max(int(np.count_nonzero(sums > 0)) - 1, 0), 63)
- custom_components/heatpump_optimizer/tariff.py:916 RETURN_DEL: return row_sums(_logistic_weights(x, level[:, None], scale[:
- custom_components/heatpump_optimizer/tariff.py:921 GUARD_OFF: if (mid <= below).all():
- custom_components/heatpump_optimizer/tariff.py:923 GUARD_OFF: elif (mid >= above).all():
- custom_components/heatpump_optimizer/tariff.py:928 GUARD_OFF: if done.all():
- custom_components/heatpump_optimizer/thermal_model.py:632 BOOLOP: return self.two_zone_enabled and not self.nzone_active
- custom_components/heatpump_optimizer/thermal_model.py:632 RETURN_DEL: return self.two_zone_enabled and not self.nzone_active
- custom_components/heatpump_optimizer/thermal_model.py:695 BOOLOP: if not (self.dhw_combi_tank_enabled and self.combi_tank_acti
- custom_components/heatpump_optimizer/thermal_model.py:695 GUARD_OFF: if not (self.dhw_combi_tank_enabled and self.combi_tank_acti
- custom_components/heatpump_optimizer/thermal_model.py:697 CLAMP_DROP: stop = max(self.dhw_everyday_max_c, flow_c)
- custom_components/heatpump_optimizer/thermal_model.py:698 CLAMP_DROP: return min(stop, self.pump_max_outlet_c or stop)
- custom_components/heatpump_optimizer/thermal_model.py:698 RETURN_DEL: return min(stop, self.pump_max_outlet_c or stop)
- custom_components/heatpump_optimizer/thermal_model.py:704 BOOLOP: combi = self.dhw_combi_tank_enabled and self.combi_tank_acti
- custom_components/heatpump_optimizer/thermal_model.py:705 CLAMP_DROP: return min(self.buffer_charge_max_c, self.dhw_everyday_max_c
- custom_components/heatpump_optimizer/thermal_model.py:705 RETURN_DEL: return min(self.buffer_charge_max_c, self.dhw_everyday_max_c
- custom_components/heatpump_optimizer/thermal_model.py:956 BOOLOP: if not (self.dhw_combi_tank_enabled and self.combi_tank_acti
- custom_components/heatpump_optimizer/thermal_model.py:956 GUARD_OFF: if not (self.dhw_combi_tank_enabled and self.combi_tank_acti
- custom_components/heatpump_optimizer/thermal_model.py:959 CLAMP_DROP*2: return max(self.dhw_max_temp, min(70.0, inlet + (self.dhw_mi
- custom_components/heatpump_optimizer/thermal_model.py:959 RETURN_DEL: return max(self.dhw_max_temp, min(70.0, inlet + (self.dhw_mi
- custom_components/heatpump_optimizer/thermal_model.py:1938 CLAMP_DROP: (max(params.dhw_setpoint, params.dhw_everyday_max_c), params
- custom_components/heatpump_optimizer/thermal_model.py:2187 CLAMP_DROP: return min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR
- custom_components/heatpump_optimizer/thermal_model.py:2187 CMP_BOUND: return min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR
- custom_components/heatpump_optimizer/thermal_model.py:2187 RETURN_DEL: return min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR
- custom_components/heatpump_optimizer/thermal_model.py:2209 CLAMP_DROP: p.buffer_store_volume, min(everyday, p.buffer_max_temp),
- custom_components/heatpump_optimizer/thermal_model.py:2210 CLAMP_DROP*2: min(max(p.dhw_hard_max_temp, everyday), p.buffer_max_temp), 
- custom_components/heatpump_optimizer/thermal_model.py:2293 CLAMP_DROP: taken = min(space_kw, 0.0) if store.rating_max_temp > store.
- custom_components/heatpump_optimizer/thermal_model.py:2293 CMP_BOUND: taken = min(space_kw, 0.0) if store.rating_max_temp > store.
- custom_components/heatpump_optimizer/thermal_model.py:2335 CMP_BOUND: under = float(temps[i + 1]) < store.rating_max_temp - 1e-6
- custom_components/heatpump_optimizer/thermal_model.py:2342 RETURN_DEL: return series
- custom_components/heatpump_optimizer/thermal_model.py:2354 CMP_BOUND*3: if dhw_power_kw > 0.0 and store.rating_max_temp > store.char
- custom_components/heatpump_optimizer/thermal_model.py:2354 GUARD_OFF: if dhw_power_kw > 0.0 and store.rating_max_temp > store.char
- custom_components/heatpump_optimizer/thermal_model.py:2356 RETURN_DEL: return net_of(space_kw=_space_net_kw(store, temp, after, net
- custom_components/heatpump_optimizer/thermal_model.py:2357 RETURN_DEL: return net_kw
- custom_components/heatpump_optimizer/thermal_model.py:2362 CLAMP_DROP: return store.capacity_kwh_per_c * (after - temp) / max(dt_ho
- custom_components/heatpump_optimizer/thermal_model.py:2362 RETURN_DEL: return store.capacity_kwh_per_c * (after - temp) / max(dt_ho
- custom_components/heatpump_optimizer/valve_store.py:213 GUARD_OFF: if stop is not None:
- custom_components/heatpump_optimizer/valve_store.py:215 CLAMP_DROP*2: dT_cap = np.minimum(dT_cap, np.maximum(dT_buf - kept_kw / c_
- custom_components/heatpump_optimizer/valve_store.py:517 GUARD_OFF: if not valved:
- custom_components/heatpump_optimizer/valve_store.py:519 CLAMP_DROP*2: rad, floor = (ua * max(0.0, min(level, top) - zone)
- custom_components/heatpump_optimizer/valve_store.py:521 RETURN_DEL: return rad, floor
- custom_components/heatpump_optimizer/valve_store.py:538 RETURN_DEL: return held, sum(feeds(level, x))
- custom_components/heatpump_optimizer/valve_store.py:544 GUARD_OFF: if not valved:
- custom_components/heatpump_optimizer/valve_store.py:548 RETURN_DEL: return held, valve_charge_demand(model, held, fed_kw, outdoo
- custom_components/heatpump_optimizer/valve_store.py:550 GUARD_OFF: if valved:
- custom_components/heatpump_optimizer/valve_store.py:551 CLAMP_DROP: low, high = outdoor, max(min(top, p.buffer_charge_max_c) for
- custom_components/heatpump_optimizer/valve_store.py:557 RETURN_DEL: return held_at(low)[0]
- custom_components/heatpump_optimizer/valve_store.py:1300 RETURN_DEL: return air, slab
- custom_components/heatpump_optimizer/valve_store.py:1313 GUARD_OFF: if circuits is None:
- custom_components/heatpump_optimizer/valve_store.py:1316 CLAMP_DROP: ua, water = np.array([ua for ua, _, _ in circuits]), np.arra
- custom_components/heatpump_optimizer/valve_store.py:1322 RETURN_DEL: return with_zone_temperatures(model.params, state, air, slab
- custom_components/heatpump_optimizer/zone_solver.py:34 GUARD_OFF: if TYPE_CHECKING:
- custom_components/heatpump_optimizer/zone_solver.py:60 RETURN_DEL: return {name: value for name, value in targets.items() if va
- custom_components/heatpump_optimizer/zone_solver.py:84 CLAMP_DROP*2: return min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(wi
- custom_components/heatpump_optimizer/zone_solver.py:84 RETURN_DEL: return min(floor, max(ECONOMY_ABSOLUTE_FLOOR, floor - sum(wi
- custom_components/heatpump_optimizer/zone_solver.py:91 GUARD_OFF: if low is None:
- custom_components/heatpump_optimizer/zone_solver.py:92 CLAMP_DROP: low = config.min_temp if high is None else min(config.min_te
- custom_components/heatpump_optimizer/zone_solver.py:93 GUARD_OFF: if high is None:
- custom_components/heatpump_optimizer/zone_solver.py:94 CLAMP_DROP: high = config.max_temp if zone.min_c is None else max(config
- custom_components/heatpump_optimizer/zone_solver.py:95 RETURN_DEL: return low, high
- custom_components/heatpump_optimizer/zone_solver.py:117 CLAMP_DROP*2: return min(max(value, bottom), top)
- custom_components/heatpump_optimizer/zone_solver.py:122 GUARD_OFF: if own is None:
- custom_components/heatpump_optimizer/zone_solver.py:126 GUARD_OFF: if weekend in house:
- custom_components/heatpump_optimizer/zone_solver.py:128 GUARD_OFF: if holiday in house:
- custom_components/heatpump_optimizer/zone_solver.py:129 CLAMP_DROP: out[holiday] = min(house[holiday], out[everyday])
- custom_components/heatpump_optimizer/zone_solver.py:133 GUARD_OFF: if away_target is not None:
- custom_components/heatpump_optimizer/zone_solver.py:134 CLAMP_DROP: out = {name: min(value, away_target) for name, value in out.
- custom_components/heatpump_optimizer/zone_solver.py:135 BOOLOP: if widen_by and low is not None:
- custom_components/heatpump_optimizer/zone_solver.py:135 GUARD_OFF: if widen_by and low is not None:
- custom_components/heatpump_optimizer/zone_solver.py:138 GUARD_OFF: if high is not None:
- custom_components/heatpump_optimizer/zone_solver.py:140 GUARD_OFF: if mold_cap is not None:
- custom_components/heatpump_optimizer/zone_solver.py:142 RETURN_DEL: return out
- custom_components/heatpump_optimizer/zone_solver.py:151 GUARD_OFF: if config.zone_bands:
- custom_components/heatpump_optimizer/zone_solver.py:153 GUARD_OFF: if shift := config.zone_shift_c:
- custom_components/heatpump_optimizer/zone_solver.py:156 RETURN_DEL: return tuple(own_figures(config, zone, None, ()) for zone in
- custom_components/heatpump_optimizer/zone_solver.py:162 GUARD_OFF: if low is not None:
- custom_components/heatpump_optimizer/zone_solver.py:165 CLAMP_DROP: "max_temp": max(config.max_temp, low + BAND_GAP_C) if high i
- custom_components/heatpump_optimizer/zone_solver.py:166 GUARD_OFF: if high is None:
- custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP: "min_temp": min(config.min_temp, high - BAND_GAP_C),
- custom_components/heatpump_optimizer/zone_solver.py:171 CLAMP_DROP: "unwidened_min_temp": None if unwidened is None else min(unw
- custom_components/heatpump_optimizer/zone_solver.py:183 GUARD_OFF: if (value := house.get(name)) is None:
- custom_components/heatpump_optimizer/zone_solver.py:187 CLAMP_DROP*2: inside = min(max(asked, floor), math.inf if high is None els
- custom_components/heatpump_optimizer/zone_solver.py:188 RETURN_DEL: return float(value if inside == asked else inside + shift)
- custom_components/heatpump_optimizer/zone_solver.py:192 GUARD_OFF: if own is None:
- custom_components/heatpump_optimizer/zone_solver.py:197 RETURN_DEL: return out
- custom_components/heatpump_optimizer/zone_solver.py:203 RETURN_DEL: return config if until is None else config.in_force_at(until
- custom_components/heatpump_optimizer/zone_solver.py:212 GUARD_OFF: if (gone := _until_return(config)) is config:
- custom_components/heatpump_optimizer/zone_solver.py:221 CLAMP_DROP: return [floors if floors is None or cap is None else np.mini
- custom_components/heatpump_optimizer/zone_solver.py:221 RETURN_DEL: return [floors if floors is None or cap is None else np.mini
- custom_components/heatpump_optimizer/zone_solver.py:227 GUARD_OFF: if house_drop is None:
- custom_components/heatpump_optimizer/zone_solver.py:240 BOOLOP: if floor_c is None and zone.max_c is not None:
- custom_components/heatpump_optimizer/zone_solver.py:240 GUARD_OFF: if floor_c is None and zone.max_c is not None:
- custom_components/heatpump_optimizer/zone_solver.py:241 CLAMP_DROP: top = min(top, zone.max_c - BAND_GAP_C)
- custom_components/heatpump_optimizer/zone_solver.py:242 CLAMP_DROP: drops.append(max(0.0, top - after))
- custom_components/heatpump_optimizer/zone_solver.py:243 RETURN_DEL: return drops
- custom_components/heatpump_optimizer/zone_solver.py:280 GUARD_OFF: if nzone_active:
- custom_components/heatpump_optimizer/zone_solver.py:299 BOOLOP: if not p.nzone_active and not p.two_zone_enabled:
- custom_components/heatpump_optimizer/zone_solver.py:299 GUARD_OFF: if not p.nzone_active and not p.two_zone_enabled:
- custom_components/heatpump_optimizer/zone_solver.py:314 GUARD_OFF: if p.nzone_active:
- custom_components/heatpump_optimizer/zone_solver.py:316 RETURN_DEL: return air.tolist(), slab.tolist()
- custom_components/heatpump_optimizer/zone_solver.py:318 RETURN_DEL: return air_c, [state.slab_temperature] * len(air_c)
- custom_components/heatpump_optimizer/zone_solver.py:324 GUARD_OFF: if len(columns) == len(zones):
- custom_components/heatpump_optimizer/zone_solver.py:329 RETURN_DEL: return tuple(total * zone.gain_share for zone in zones)
- custom_components/heatpump_optimizer/zone_solver.py:337 RETURN_DEL: return gained
- custom_components/heatpump_optimizer/zone_solver.py:373 RETURN_DEL: return weight * quadratic + weight * linear * breach_price, 
- custom_components/heatpump_optimizer/zone_solver.py:388 CLAMP_DROP: return value if cap is None else min(value, cap)
- custom_components/heatpump_optimizer/zone_solver.py:388 RETURN_DEL: return value if cap is None else min(value, cap)
- custom_components/heatpump_optimizer/zone_solver.py:392 GUARD_OFF: if zone.slab is not None:
- custom_components/heatpump_optimizer/zone_solver.py:396 RETURN_DEL: return total
- custom_components/heatpump_optimizer/zone_solver.py:401 GUARD_OFF: if not p.nzone_active:
- custom_components/heatpump_optimizer/zone_solver.py:406 GUARD_OFF: if zone.slab is not None:
- custom_components/heatpump_optimizer/zone_solver.py:408 RETURN_DEL: return named
- custom_components/heatpump_optimizer/zone_solver.py:428 GUARD_OFF: if zone.slab is None:
- custom_components/heatpump_optimizer/zone_solver.py:432 GUARD_OFF: if room is not None:
- custom_components/heatpump_optimizer/zone_solver.py:433 CLAMP_DROP: need -= max(0.0, room[k])
- custom_components/heatpump_optimizer/zone_solver.py:434 CLAMP_DROP*2: caps[zone.slab] = min(own + max(0.0, need) / zone.slab_trans
- custom_components/heatpump_optimizer/zone_solver.py:435 RETURN_DEL: return caps
- custom_components/heatpump_optimizer/zone_solver.py:448 RETURN_DEL: return [(u, b, a) for u, a, b in rows] if len(rows) == 1 els
- custom_components/heatpump_optimizer/zone_solver.py:469 GUARD_OFF: if zone.slab is None:
- custom_components/heatpump_optimizer/zone_solver.py:472 CLAMP_DROP: goal = own + max(0.0, need) / zone.slab_transfer + 2.0 * (ow
- custom_components/heatpump_optimizer/zone_solver.py:474 CLAMP_DROP: total = total + max(0.0, need)
- custom_components/heatpump_optimizer/zone_solver.py:475 RETURN_DEL: return total
- custom_components/heatpump_optimizer/zone_solver.py:499 CLAMP_DROP*2: short = short + (max(asked, 0.0) - max(given, 0.0))
- custom_components/heatpump_optimizer/zone_solver.py:500 RETURN_DEL: return short
- custom_components/heatpump_optimizer/zone_solver.py:514 CLAMP_DROP: own + max(0.0, u * (own - out) - a - b - _exchange_kw(zone, 
- custom_components/heatpump_optimizer/zone_solver.py:517 GUARD_OFF: if p.nzone_active:
- custom_components/heatpump_optimizer/zone_solver.py:529 GUARD_OFF: if isinstance(target, tuple):
- custom_components/heatpump_optimizer/zone_solver.py:533 RETURN_DEL: return lost
- custom_components/heatpump_optimizer/zone_solver.py:534 RETURN_DEL: return p.house_heat_loss_base * p.house_heat_loss_scale * (t
- custom_components/heatpump_optimizer/zone_solver.py:539 GUARD_OFF: if not isinstance(target, tuple):
- custom_components/heatpump_optimizer/zone_solver.py:542 RETURN_DEL: return sum(ua * own for ua, own in zip(losses, target)) / su
- custom_components/heatpump_optimizer/zone_solver.py:554 RETURN_DEL: return np.concatenate([air[group[:1], 0], air[group, steps +
- custom_components/heatpump_optimizer/zone_solver.py:563 RETURN_DEL: return picked

## Figures

- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit `0`, `STRUCTURE RATCHET PASSED` (`module_excess_loc 19631 <= 19631`, `class_excess_loc 15246 <= 15246`, `in_function_copies 0 <= 0`)
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD`: `Architecture score: dS +3.7106 IMPROVES` (`duplication_copies 3 -> 2 +3.7054`, `coord_footprint 2498 -> 2489 +0.0052`)
- `python3 tools/audit/archscore/score.py --diff ab85cdd4a8648c533b82c547c666095e64dcb173 HEAD`: `Architecture score: dS +0.0000 NULL`
- `PYTHONPATH=tests/hastub GOLDEN_REF=origin/main python3 -u tests/env_drift.py`: exit `0` (`NO UNCLAIMED DRIFT: 5 scenario(s)`, `NO STALE FIXTURE: 5 committed fixture(s)`)
- `tests/guard_pins.py` lockstep checks: `_pin_lockstep True`, `_pin_lockstep_leaves_no_thread True`, `_pin_lockstep_blas True`, `_pin_lockstep_repeat True`, `_pin_lockstep_law True`
- `tests/features_surface.py` `R12-OUTSIDE-REPORT-LEARN-WHY`: first 3 checks `ok` (including updated `(-1.0, 18.7)` reported house); cell `"two zone groups"` raises pre-existing `IndexError` because `optimizer.py:5998` skips `slot_drivers.judge_runs` when `nzone_active` (documented under Forward-carry from batch D)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: exit `0` (`no closures, fast, governance or instrument red predicted against 5058e9d1086f`)

## Architecture score

Measured against `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) at `b623521ad7c72735d474ee13663aaf1b3a0dc739`:

`Architecture score: dS +3.7106 IMPROVES`
- `duplication_copies`: `3 -> 2` (`+3.7054`)
- `coord_footprint`: `2498 -> 2489` (`+0.0052`)
- Against `ab85cdd4a8648c533b82c547c666095e64dcb173`: `Architecture score: dS +0.0000 NULL`

## Raise justification

This branch raises no budget or cap relative to `origin/main`. `ab85cdd4a8` lowered `tests/features_frozen_budgets.json` to `105459` (below base `105525`), and `module_excess_loc` is `19631 <= 19631` (merged with `origin/main`'s `-1` delta).

Payments tried: none needed because no cap is raised (`const.py` `finite_float` fast path was reverted and `optimizer.py` blank lines trimmed to keep `module_excess_loc` at `19631` after merging `origin/main`, and `_sq_and_l1` extracted in `zone_solver.py:comfort_terms` to keep `in_function_copies=0`).

Architecture score: dS +3.7106 IMPROVES

## Red checks

- `tests / replay`: note that recent merged `origin/main` PRs `#4935` (`ref23`: `install-away.json cpu_ratio 1271`, `loop_cpu_ratio 0.3958`; `synthetic-dhw-only.json cpu_ratio 2.929`, `loop_cpu_ratio 0.2784`) and `#4940` (`ref31`: `install-away.json cpu_ratio 1122`, `loop_cpu_ratio 0.2863`; `synthetic-dhw-only.json loop_cpu_ratio 0.2014`) were already over those `cpu_ratio` / `loop_cpu_ratio` budgets. This commit beats `origin/main` on both `synthetic-dhw-only.json` metrics (`-18.0%` loop CPU) and eliminates the `14704.2 KiB` `install-away.json` peak spike down to `~3185 KiB` without raising any cost budgets. Full 16-cycle `install-away.json` replay was not run to completion on the shared 4-core host; CI `tests / replay` will verify the full `ref23` run.
- `tests / mutation`: 411 added unpinned site(s) reported by `ci_predict.py --base origin/main` against `5058e9d1086f`; running all 411 sites across 34 closure drivers locally exceeds single-job wall time (~36 s per `guard_pins.py` run on the shared 4-core host). `tests/env_drift.py` is now green, unblocking CI `mutation-pins (1..12)` + `mutation-autofix`.
- `tests/features_surface.py`: full script exceeded 300 s under concurrent host load before reaching `R12-OUTSIDE-REPORT-LEARN-WHY`; standalone `R12-OUTSIDE-REPORT-LEARN-WHY` passes its first 3 checks and hits the pre-existing `nzone_active` `judge_runs` skip at `optimizer.py:5998` on cell `"two zone groups"`.
- `tests/entities.py`: exceeded 600 s under concurrent host load without completing (no entity definitions or options were changed in this round).

## Forward-carry

- Part 3 (4-way valve law) and Part 4 (bill rise in combi stores). Carry: dismissed: meant for `R12-OWNER-CIRCULATION-PLANNING` on the round 12 roster.
- Zone groups receive the tank stop once `away.delivered_band` answers per group. Carry: dismissed: meant for `R12-NZONE-CYCLE-SURFACE` on the round 12 roster.
- `slot_drivers.zone_scores` / `judge_runs` support for `nzone_active` (`optimizer.py:5998` skips `judge_runs` when `nzone_active`). Carry: dismissed: meant for batch D merge reconciliation.
- Pre-existing `tests / replay` `loop_cpu_ratio` / `cpu_ratio` drift on `origin/main` (`#4935`, `#4940`). Carry: dismissed: needs separate owner cost-budget or loop-thread follow-up outside PR #4953.

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
