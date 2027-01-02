# G9: pins of R13-SEAM-LEARN-EVIDENCE

Branch: `refs/heads/handoff-wip/r13-learn-evidence-pins-agy` at `e989caec4aecc641d9b666a86c6a6ccd35316c78` (base `03f78fe6c094bc634310a764eee63642e752718a`, ratchet base `33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65`).
Result: **117 of 117 sites pinned** across **111 ledger anchor files** (0 unpinned, 0 triaged equivalent, 3 minimal checks added to `tests/features_model.py` in `e95de4eaa626078aba1a27d23e3b9dc6d3b53d8c`).

## Final verification (all exit code 0)

| check | command | exit code | count line | log |
|---|---|---|---|---|
| mutation ratchet | `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` | `0` | `0 unpinned site(s) of 13731 candidate sites, 0 at the ratchet base 33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65` / `MUTATION TABLE PASSED (empty pool)` | `logs/final-max0.log` |
| structure ratchet | `python3 tests/structure.py` | `0` | `STRUCTURE RATCHET PASSED` | `logs/final-structure.log` |
| model seam suite | `python3 tests/features_model.py` | `0` | `ALL 1329 FEATURE CHECKS (MODEL SEAM) PASSED` | `logs/final-features-model.log` |

Note: `tests/typing_ruler.py` was skipped by `mutation_table.py` because `HPO_TYPING_PYTHON` is unset in the CI venv (`SKIP tests/typing_ruler.py (HPO_TYPING_PYTHON is unset, so it checks no mutant)`).

## Pins by killing script

- `tests/features_model.py`: 97 site(s)
- `tests/features_inputs.py`: 12 site(s)
- `tests/guard_pins.py`: 7 site(s)
- `tests/setup_check.py`: 1 site(s)

## Initial survivors of `tests/features_model.py` (5 total, one by one)

1. `custom_components/heatpump_optimizer/coordinator.py:3566 GUARD_OFF` (`_interval_space_power`): survived `features_model.py` shard 3/4 (`logs/fm-s3.log`), killed by existing `tests/setup_check.py` (`logs/pin5.log`, `logs/probe4.log`: `rc=1 failed=1`).
2. `custom_components/heatpump_optimizer/heat_energy.py:631 RETURN_DEL` (`HeatEnergyMeter.unplanned_charge`): survived `features_model.py` shard 1/4 (`logs/fm-s1.log`), killed by existing `tests/guard_pins.py` (`logs/pin5.log`, `logs/probe4.log`: `rc=1 failed=1`).
3. `custom_components/heatpump_optimizer/heat_energy.py:236 GUARD_OFF` (`ModeDwell.hear`): survived `features_model.py` shard 1/4 (`logs/fm-s1.log`), 10 quick scripts (`logs/probe4.log`), `guard_pins.py`/`setup_check.py` (`logs/pin5.log`), and 9 medium scripts (`logs/pin3-med.log`). Added a check in `tests/features_model.py` calling `dwell.hear(_le_at(0), _la_he.SPACE, _le_at(10))` and asserting `shares(_le_at(0), _le_at(30)) == (0.5, 0.0)` (without the clamp, the segment starts at minute 10 and `shares` returns `None`). Killed by `tests/features_model.py` in `logs/pin3-fm.log` (`RC=0`).
4. `custom_components/heatpump_optimizer/learning_freeze.py:283 CMP_BOUND` (`Stood.observe`): survived `features_model.py` shard 3/4 (`logs/fm-s3.log`), 10 quick scripts (`logs/probe4.log`), `guard_pins.py`/`setup_check.py` (`logs/pin5.log`), and 9 medium scripts (`logs/pin3-med.log`). Added a boundary check in `tests/features_model.py` (`pump_fault` spanning minutes 0..80, observed at 1519 min = 86340 s kept as null control, observed at 1520 min = 86400.0 s dropped). Killed by `tests/features_model.py` in `logs/pin3-fm.log` (`RC=0`).
5. `custom_components/heatpump_optimizer/pump_signals.py:693 GUARD_OFF` (`standing`): survived `features_model.py` shard 2/4 (`logs/fm-s2.log`), 13 fast scripts (`logs/pin-u2.log`), `guard_pins.py`/`setup_check.py` (`logs/pin5.log`), and 9 medium scripts (`logs/pin3-med.log`). Added a check in `tests/features_model.py` calling `standing(CONF_HEAT_PUMP_DUTY_ENTITY, "binary_sensor.duty", FakeState("on")) is None` with defrost-flag null control (without line 693, falls through to `_STANDING_FLAGS` and raises `KeyError`). Killed by `tests/features_model.py` in `logs/pin3-fm.log` (`RC=0`).

## All runs and logs

- `logs/fm-base.log`: initial `tests/features_model.py` whole baseline (`RC=0`, `ALL 1326 FEATURE CHECKS (MODEL SEAM) PASSED`, 1556s).
- `logs/fm-s1.log`: `mutation_table.py --pin-killed --base origin/main --shard 1/4 --jobs 4 --scripts tests/features_model.py` (`RC=1`, 28 pinned, 2 survived).
- `logs/fm-s2.log`: `mutation_table.py --pin-killed --base origin/main --shard 2/4 --jobs 2 --scripts tests/features_model.py` (`RC=1`, 27 pinned, 1 survived).
- `logs/fm-s3.log`: `mutation_table.py --pin-killed --base origin/main --shard 3/4 --jobs 4 --scripts tests/features_model.py` (`RC=1`, 29 pinned, 2 survived).
- `logs/fm-s4a.log`: `mutation_table.py --pin-killed --base origin/main --shard 4/8 --jobs 2 --scripts tests/features_model.py` (`RC=0`, 14 pinned, 0 survived).
- `logs/fm-s4b.log`: `mutation_table.py --pin-killed --base origin/main --shard 8/8 --jobs 4 --scripts tests/features_model.py` (`RC=0`, 14 pinned, 0 survived).
- `logs/pin-u2.log`: `mutation_table.py --pin-killed --base origin/main --shard 2/2 --jobs 2 --scripts <13 fast scripts>` (`RC=1`, 18 pinned by `tests/features_inputs.py` and `tests/guard_pins.py`, 38 survived; faster driver kept on overlaps).
- `logs/probe4.log`: discovery probe of 4 survivors across 10 fast drivers (`coordinator.py:3566` -> `setup_check.py`, `heat_energy.py:631` -> `guard_pins.py`).
- `logs/pin5.log`: `mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts tests/guard_pins.py,tests/setup_check.py` (`RC=1`, 2 pinned, 3 survived).
- `logs/pin3-med.log`: `mutation_table.py --pin-killed --base origin/main --jobs 4 --scripts <9 medium scripts>` (`RC=1`, 0 pinned, 3 survived).
- `logs/pin3-fm.log`: `mutation_table.py --pin-killed --base origin/main --jobs 3 --scripts tests/features_model.py` (`RC=0`, 3 pinned, 0 survived).
- `logs/final-max0.log`, `logs/final-structure.log`, `logs/final-features-model.log`: final gate runs after committing all 111 ledger files and `tests/features_model.py` checks.

## Killed sites (all 111 ledger anchor files, 117 sites)

| anchor | script | sites | line |
|---|---|---:|---|
| `custom_components/heatpump_optimizer/coordinator.py:<module> CONST db7e2e24` | `tests/features_model.py` | 1 | `HUMIDITY_ROW_MAX_H = 1.5` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_load_accuracy GUARD_OFF 74c41c34` | `tests/features_model.py` | 1 | `if ROOM_BAND_KEYS[0] in swapped_learners(was, live):` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_humidity CMP_BOUND 09669242` | `tests/features_model.py` | 3 | `return value if value is not None and hours <= HUMIDITY_ROW_MAX_H and 0.0 <= value <= 100.0 else Non` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_humidity RETURN_DEL 09669242` | `tests/features_model.py` | 1 | `return value if value is not None and hours <= HUMIDITY_ROW_MAX_H and 0.0 <= value <= 100.0 else Non` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._interval_space_power BOOLOP 44eb9227` | `tests/features_model.py` | 1 | `return 0.0 if commanded_total <= 0.0 and draw_range.at_rest(self._accuracy.draw, mean_kw, _ctx_of(se` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._interval_space_power CMP_BOUND 44eb9227` | `tests/features_model.py` | 1 | `return 0.0 if commanded_total <= 0.0 and draw_range.at_rest(self._accuracy.draw, mean_kw, _ctx_of(se` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._interval_space_power GUARD_OFF 5a195a77` | `tests/setup_check.py` | 1 | `if heat_energy.ran_hot_water((m := heat_energy.meter_of(self)).attribution(split := (commanded_space` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy GUARD_OFF 1e5b2724` | `tests/features_inputs.py` | 1 | `if _accuracy_freeze_allows_sample(indoor_frozen, told.unplanned_charge):` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy GUARD_OFF b1df6e1a` | `tests/features_model.py` | 1 | `if self._learning_frozen(CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, evidence=learning_freeze.EXCLU` |
| `custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._resolve_away GUARD_OFF e057b99d` | `tests/features_model.py` | 1 | `if bool(written.active) != bool(resolved.active):` |
| `custom_components/heatpump_optimizer/coordinator.py:_observe_heat_energy CMP_BOUND d0fc4d32` | `tests/features_model.py` | 1 | `ran=None if (drew := cycle_draw.mean_kw(coord, coord._measured_power)) is None else drew > draw_rang` |
| `custom_components/heatpump_optimizer/coordinator.py:async_adopt_heat_loss_refit CLAMP_DROP 7f82e017` | `tests/features_model.py` | 1 | `"house_heat_loss_samples": max(1, held["house_heat_loss_samples"])}}` |
| `custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.load CLAMP_DROP 54105cec` | `tests/features_model.py` | 1 | `self.samples = max(0, int(stored.get("cooling_samples", 1)))` |
| `custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.load GUARD_OFF 6a64ede1` | `tests/features_model.py` | 1 | `if not taught(stored.get("cooling_samples")):` |
| `custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.load GUARD_OFF a3e8fb07` | `tests/features_model.py` | 1 | `if rate is None or self.superseded(stored):` |
| `custom_components/heatpump_optimizer/dhw_learning.py:StandbyCooling.superseded GUARD_OFF c7de305c` | `tests/guard_pins.py` | 1 | `if began is not None and (val := finite_float(began)) is not None and val != self.configured:` |
| `custom_components/heatpump_optimizer/draw_range.py:at_rest CMP_BOUND 0478aae5` | `tests/features_model.py` | 2 | `return draw is not None and drawn_kw <= draw.above_idle_kw() and drawn_kw < meter_on_kw(draw, params` |
| `custom_components/heatpump_optimizer/draw_range.py:at_rest RETURN_DEL 0478aae5` | `tests/features_model.py` | 1 | `return draw is not None and drawn_kw <= draw.above_idle_kw() and drawn_kw < meter_on_kw(draw, params` |
| `custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST bb88502a` | `tests/features_model.py` | 1 | `LOSS_TRUST_PER_H = 0.3` |
| `custom_components/heatpump_optimizer/fabric_learning.py:_meters_read GUARD_OFF 8f60d5dd` | `tests/features_model.py` | 1 | `if cap.heat_counter:` |
| `custom_components/heatpump_optimizer/fabric_learning.py:_meters_read RETURN_DEL 62aa8960` | `tests/features_model.py` | 1 | `return {HEAT: (CONF_HEAT_ENERGY_ENTITY, over), PUMP_COP: (over,) if cap.cop_sensor else (CONF_HEAT_E` |
| `custom_components/heatpump_optimizer/fabric_learning.py:learner_entities RETURN_DEL 02142bf7` | `tests/guard_pins.py` | 1 | `return {key: cfg.get(key) or "" for key in LEARNER_SENSORS}` |
| `custom_components/heatpump_optimizer/fabric_learning.py:loss_trust CLAMP_DROP 7b3648df` | `tests/features_model.py` | 1 | `return min(LEARNER_TRUST_REGION, LOSS_TRUST_PER_H * dt_h)` |
| `custom_components/heatpump_optimizer/fabric_learning.py:loss_trust CMP_BOUND 93987268` | `tests/features_model.py` | 1 | `if house_loss_confidence(samples) < settled:` |
| `custom_components/heatpump_optimizer/fabric_learning.py:loss_trust GUARD_OFF 93987268` | `tests/features_model.py` | 1 | `if house_loss_confidence(samples) < settled:` |
| `custom_components/heatpump_optimizer/fabric_learning.py:loss_trust RETURN_DEL 7b3648df` | `tests/features_inputs.py` | 1 | `return min(LEARNER_TRUST_REGION, LOSS_TRUST_PER_H * dt_h)` |
| `custom_components/heatpump_optimizer/fabric_learning.py:swapped_learners BOOLOP c73ab881` | `tests/features_model.py` | 1 | `replaced = {key for key in changed if was[key] and now[key]}` |
| `custom_components/heatpump_optimizer/fabric_learning.py:swapped_learners RETURN_DEL c6649eee` | `tests/guard_pins.py` | 1 | `return tuple(dict.fromkeys(key for row in LEARNERS.values() if found & set(row.fitted) for key in ro` |
| `custom_components/heatpump_optimizer/fabric_learning.py:taught RETURN_DEL 241e4ba1` | `tests/features_model.py` | 1 | `return finite_float(count) != 0` |
| `custom_components/heatpump_optimizer/heat_energy.py:<module> CONST e5375e5c` | `tests/features_model.py` | 1 | `MISSED_MAX_H = 3.0` |
| `custom_components/heatpump_optimizer/heat_energy.py:CounterDelta.observe GUARD_OFF 796c611f` | `tests/features_model.py` | 1 | `if self.last is None or self.stepped_at is None or kwh != self.last:` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._fold_dhw_step CMP_BOUND bad89dc1` | `tests/features_model.py` | 1 | `if heat_kwh > last:` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._fold_dhw_step GUARD_OFF bad89dc1` | `tests/features_model.py` | 1 | `if heat_kwh > last:` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._late_from BOOLOP 9c9abbf7` | `tests/features_inputs.py` | 1 | `return stepped if stepped is not None and _hours(at, stepped) <= self._longest_h else None` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._late_from CMP_BOUND 9c9abbf7` | `tests/features_model.py` | 1 | `return stepped if stepped is not None and _hours(at, stepped) <= self._longest_h else None` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._late_from RETURN_DEL 9c9abbf7` | `tests/features_inputs.py` | 1 | `return stepped if stepped is not None and _hours(at, stepped) <= self._longest_h else None` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._prune_dwell BOOLOP 87680a75` | `tests/features_model.py` | 1 | `if asked is not None and (keep is None or _after(keep, asked)):` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._prune_dwell GUARD_OFF 07c734ec` | `tests/features_model.py` | 1 | `if keep is not None:` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter._prune_dwell GUARD_OFF 87680a75` | `tests/features_model.py` | 1 | `if asked is not None and (keep is None or _after(keep, asked)):` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.attribution CMP_BOUND 255bd131` | `tests/features_model.py` | 1 | `sees = at is not None and self._saw_at is not None and _hours(at, self._saw_at) <= MISSED_MAX_H` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.attribution GUARD_OFF 15f1fdff` | `tests/features_model.py` | 1 | `if unplanned_charge(a, None if prev is None or now is None else now - prev, self._store_cap if capac` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.attribution RETURN_DEL 23f83672` | `tests/features_inputs.py` | 1 | `return a._replace(by=MISSED) if missed else a` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.observe_counters GUARD_OFF 6fa17f4a` | `tests/features_model.py` | 1 | `elif set_back:` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.observe_counters GUARD_OFF c8eb1900` | `tests/features_model.py` | 1 | `if self.dwell.shares(*self.cycle) is not None:` |
| `custom_components/heatpump_optimizer/heat_energy.py:HeatEnergyMeter.unplanned_charge RETURN_DEL dd30867e` | `tests/guard_pins.py` | 1 | `return self.attribution(plan_split, capacity_kwh_per_c).by == TANK` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.hear BOOLOP 6c10a6e5` | `tests/features_inputs.py` | 1 | `if changed_at is not None and _after(changed_at, at):` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.hear BOOLOP c3ba69fe` | `tests/features_model.py` | 1 | `self.segments.append(Segment(changed_at if changed_at is not None and _after(changed_at, seen) else ` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.hear GUARD_OFF 171e0fea` | `tests/features_inputs.py` | 1 | `elif self.segments[-1].duty != duty:` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.hear GUARD_OFF 6c10a6e5` | `tests/features_model.py` | 1 | `if changed_at is not None and _after(changed_at, at):` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.hear GUARD_OFF b7684eeb` | `tests/features_inputs.py` | 1 | `if not self.segments or seen is None:` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.observe BOOLOP d36b5f99` | `tests/features_model.py` | 1 | `self.segments[:-1] = [seg._replace(unread=True) if previous is not None and _after(seg.start, previo` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.observe GUARD_OFF 18d3ed96` | `tests/features_inputs.py` | 1 | `if _set_back(previous, at):` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.observe GUARD_OFF 5d5a3cef` | `tests/features_model.py` | 1 | `elif (seen := self.seen_at) is not None:` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.observe GUARD_OFF 636d248b` | `tests/features_inputs.py` | 1 | `if duty is not None and self.segments[-1].duty == duty and changed_at is not None and _after(changed` |
| `custom_components/heatpump_optimizer/heat_energy.py:ModeDwell.unseen_within GUARD_OFF dc2ef9fb` | `tests/features_model.py` | 1 | `if (seg.duty == UNSEEN or metered and seg.duty == DHW and seg.unread) and _after(until, seg.start) a` |
| `custom_components/heatpump_optimizer/heat_energy.py:unplanned_charge CMP_BOUND 827d5a61` | `tests/features_model.py` | 2 | `not a.observed and a.dhw <= 0.0 and (a.space > 0.0 if ran is None else ran)` |
| `custom_components/heatpump_optimizer/learning_freeze.py:<module> CONST 5597252a` | `tests/features_model.py` | 1 | `FLAP_BLIND_H = 3.0` |
| `custom_components/heatpump_optimizer/learning_freeze.py:<module> CONST a36ded1a` | `tests/features_model.py` | 1 | `STOOD_SHARE = 0.05` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies CLAMP_DROP 65850b1a` | `tests/features_model.py` | 2 | `stood = sum(max(0.0, utc_elapsed_seconds(ended, max(began, opened, key=utc_instant))) for began, end` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies CMP_BOUND 4906aebc` | `tests/features_model.py` | 1 | `if utc_elapsed_seconds(began, ended) > gap * 3600.0:` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies CMP_BOUND 6151efd3` | `tests/features_model.py` | 1 | `if stood <= STOOD_SHARE * utc_elapsed_seconds(now, opened):` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies CMP_BOUND c89900d2` | `tests/features_model.py` | 1 | `return utc_elapsed_seconds(run, began) <= FLAP_BLIND_H * 3600.0` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies GUARD_OFF 4906aebc` | `tests/features_model.py` | 1 | `if utc_elapsed_seconds(began, ended) > gap * 3600.0:` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies GUARD_OFF 6151efd3` | `tests/features_model.py` | 1 | `if stood <= STOOD_SHARE * utc_elapsed_seconds(now, opened):` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood._falsifies RETURN_DEL c89900d2` | `tests/features_model.py` | 1 | `return utc_elapsed_seconds(run, began) <= FLAP_BLIND_H * 3600.0` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.observe BOOLOP d521e69f` | `tests/features_model.py` | 1 | `self._passed = {why: spans for why, spans in back.items() if spans and why not in stands}` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.observe CMP_BOUND 8957faeb` | `tests/features_model.py` | 1 | `back = {why: [(began, not_ahead(ended, now) or now) for began, ended in spans if utc_elapsed_seconds` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.passed RETURN_DEL 2d87450f` | `tests/features_model.py` | 1 | `return why is not None and (why in self._seen or why in self._passed) and self._seen.get(why) != sel` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.saw CLAMP_DROP 540d5dab` | `tests/features_model.py` | 1 | `spans.append((max(began, spans[-1][1], key=utc_instant) if spans else began, ended))` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.saw GUARD_OFF b7cf50d4` | `tests/features_model.py` | 1 | `if why == REASON_DEFROSTING:` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.since BOOLOP 61ba0e80` | `tests/features_model.py` | 1 | `return frozenset(found \| {why for why in self._passed if why != REASON_DEFROSTING and self._falsifi` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.since CLAMP_DROP 5546f974` | `tests/features_model.py` | 1 | `recent = max(opened, recovering, key=utc_instant)` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.since RETURN_DEL 61ba0e80` | `tests/features_model.py` | 1 | `return frozenset(found \| {why for why in self._passed if why != REASON_DEFROSTING and self._falsifi` |
| `custom_components/heatpump_optimizer/learning_freeze.py:Stood.still RETURN_DEL 2e6820eb` | `tests/features_model.py` | 1 | `return None if self.passed(why) else why` |
| `custom_components/heatpump_optimizer/learning_freeze.py:_shared GUARD_OFF b4ece501` | `tests/features_model.py` | 1 | `if facts.defrosting and sample in _STANDING_KINDS or facts.defrosted and sample in _INSTANT_KINDS:` |
| `custom_components/heatpump_optimizer/learning_freeze.py:cop_sample RETURN_DEL 6aa5b0c3` | `tests/features_model.py` | 1 | `return Sample.METERED_SPACE_HEAT if metered else Sample.PUMP_READING` |
| `custom_components/heatpump_optimizer/learning_freeze.py:sensors_unsound BOOLOP 13fec2e5` | `tests/features_model.py` | 1 | `if facts.signals is not None and facts.signals != REASON_COOLING:` |
| `custom_components/heatpump_optimizer/learning_freeze.py:sensors_unsound GUARD_OFF 13fec2e5` | `tests/features_model.py` | 1 | `if facts.signals is not None and facts.signals != REASON_COOLING:` |
| `custom_components/heatpump_optimizer/learning_freeze.py:sensors_unsound RETURN_DEL 9352fd12` | `tests/features_model.py` | 1 | `return next((f"{facts.unusable[k]}:{k}" for k in keys if k in facts.unusable), None)` |
| `custom_components/heatpump_optimizer/learning_freeze.py:stood_of RETURN_DEL 5fce82a3` | `tests/guard_pins.py` | 1 | `return _STOOD.get(coord) or _STOOD.setdefault(coord, Stood())` |
| `custom_components/heatpump_optimizer/pump_signals.py:_duty_of GUARD_OFF dd316ff9` | `tests/features_model.py` | 1 | `if key == CONF_HEAT_PUMP_DUTY_ENTITY:` |
| `custom_components/heatpump_optimizer/pump_signals.py:_duty_of RETURN_DEL 27e44587` | `tests/features_model.py` | 1 | `return None if (mode := _mode_of(state)) is None else observed_duty_of(mode.key, True)` |
| `custom_components/heatpump_optimizer/pump_signals.py:_flag_of RETURN_DEL 27f30222` | `tests/features_model.py` | 1 | `return parse_bool(getattr(state, "state", None), strict=not is_flag_domain(entity))` |
| `custom_components/heatpump_optimizer/pump_signals.py:_left BOOLOP 06eef8e4` | `tests/features_model.py` | 1 | `return None if was == REASON_EXTERNAL_HEAT and not detecting() else was` |
| `custom_components/heatpump_optimizer/pump_signals.py:_left RETURN_DEL 06eef8e4` | `tests/features_model.py` | 1 | `return None if was == REASON_EXTERNAL_HEAT and not detecting() else was` |
| `custom_components/heatpump_optimizer/pump_signals.py:_mode_of RETURN_DEL d1099e61` | `tests/features_model.py` | 1 | `return pump_mode.capability(raw, strict=valid is not pump_mode.is_known) if valid(raw) else None` |
| `custom_components/heatpump_optimizer/pump_signals.py:_stood_since RETURN_DEL 52f8a997` | `tests/features_model.py` | 1 | `return getattr(state, "last_changed", None)` |
| `custom_components/heatpump_optimizer/pump_signals.py:detach_plant GUARD_OFF 93cd4caf` | `tests/features_model.py` | 1 | `if (unsub := _PLANT_UNSUBS.pop(entry, None)) is not None:` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing BOOLOP 2247c43f` | `tests/features_model.py` | 1 | `if key == CONF_EXTERNAL_HEAT_ENTITY and not is_flag_domain(entity):` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing BOOLOP 7c26cd06` | `tests/features_model.py` | 1 | `return FREEZE_COOLING if (mode := _mode_of(state)) is not None and mode.cooling else None` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing GUARD_OFF 2247c43f` | `tests/features_model.py` | 1 | `if key == CONF_EXTERNAL_HEAT_ENTITY and not is_flag_domain(entity):` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing GUARD_OFF 805a7301` | `tests/features_model.py` | 1 | `if key == CONF_HEAT_PUMP_MODE_ENTITY:` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing GUARD_OFF c902e7be` | `tests/features_model.py` | 1 | `if key == CONF_HEAT_PUMP_ONLINE_ENTITY:` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing GUARD_OFF dd316ff9` | `tests/features_model.py` | 1 | `if key == CONF_HEAT_PUMP_DUTY_ENTITY:` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing RETURN_DEL 2e31cd92` | `tests/features_model.py` | 1 | `return _STANDING_FLAGS[key] if flag else None` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing_now BOOLOP 5cd2ce8f` | `tests/features_inputs.py` | 1 | `return tuple(why for why, stands in found if why and stands)` |
| `custom_components/heatpump_optimizer/pump_signals.py:standing_now RETURN_DEL 5cd2ce8f` | `tests/features_model.py` | 1 | `return tuple(why for why, stands in found if why and stands)` |
| `custom_components/heatpump_optimizer/pump_signals.py:watch_plant GUARD_OFF 0d6deb5b` | `tests/features_model.py` | 1 | `if not slots or entry in _PLANT_UNSUBS:` |
| `custom_components/heatpump_optimizer/pump_signals.py:watch_plant._on_event GUARD_OFF 219eb4aa` | `tests/features_model.py` | 1 | `if (why := _left(key, entity, data, detecting)) is not None:` |
| `custom_components/heatpump_optimizer/pump_signals.py:watch_plant._on_event GUARD_OFF 290e55cf` | `tests/features_model.py` | 1 | `if key == CONF_HEAT_PUMP_DEFROST_ENTITY:` |
| `custom_components/heatpump_optimizer/pump_signals.py:watch_plant._on_event GUARD_OFF 66132d90` | `tests/features_model.py` | 1 | `if key == names_duty:` |
| `custom_components/heatpump_optimizer/thermal_learning.py:ThermalLearning.adopt_house CLAMP_DROP a6cc63bc` | `tests/guard_pins.py` | 1 | `self.house_heat_loss_samples = max(self.house_heat_loss_samples, int(20 * weight), int(weight > 0.0)` |
| `custom_components/heatpump_optimizer/thermal_learning.py:ThermalLearning.adopt_house CMP_BOUND a6cc63bc` | `tests/features_model.py` | 1 | `self.house_heat_loss_samples = max(self.house_heat_loss_samples, int(20 * weight), int(weight > 0.0)` |
| `custom_components/heatpump_optimizer/thermal_learning.py:ThermalLearning.space_evidence RETURN_DEL 705118be` | `tests/guard_pins.py` | 1 | `return learning_freeze.Evidence(unplanned_charge=(by := self._meter.attribution(split).by) == heat_e` |
| `custom_components/heatpump_optimizer/thermal_learning.py:_gives_way RETURN_DEL 941bec2f` | `tests/features_model.py` | 1 | `return not taught(samples)` |
| `custom_components/heatpump_optimizer/thermal_learning.py:_stored_learner GUARD_OFF 790a12b0` | `tests/features_model.py` | 1 | `if not taught(count):` |
| `custom_components/heatpump_optimizer/thermal_learning.py:_stored_learner RETURN_DEL 047ca2d8` | `tests/features_model.py` | 1 | `return 0` |
| `custom_components/heatpump_optimizer/zone_learning.py:<module> CONST f17ffae5` | `tests/features_model.py` | 1 | `RATIO_SETTLED_CONFIDENCE = 0.99` |
| `custom_components/heatpump_optimizer/zone_learning.py:stored_splits.split CMP_BOUND 05faee5b` | `tests/features_model.py` | 2 | `if ratio is None or count is None or not taught(count) or not 1.0 <= count <= 2**31:` |
| `custom_components/heatpump_optimizer/zone_learning.py:stored_splits.split GUARD_OFF 05faee5b` | `tests/features_inputs.py` | 1 | `if ratio is None or count is None or not taught(count) or not 1.0 <= count <= 2**31:` |
| `custom_components/heatpump_optimizer/zone_learning.py:swapped BOOLOP 0346814c` | `tests/features_model.py` | 1 | `if shared or (isinstance(was, Mapping) and sensor_changed(was.get(group), entity or ""))]` |
