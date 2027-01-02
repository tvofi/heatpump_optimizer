Fix review: request-changes f5163930b9d8a451659efbbb244d2d67c6adce75

Reviewer: second independent adversarial review (Antigravity, detached worktree at `f5163930b9d8a451659efbbb244d2d67c6adce75`, merge base `463533c559bff0b71d7bbfaf04ce4f56f1624565` with `origin/main` at `5d4513b465e22e06619aaa85cc5be2b5debe917a`).
Seat: no session id (Antigravity independent reviewer).
Docs: `docs/configuration.md:2149-2160` and `docs/how-it-works.md` (standby decay, defrost/marks, trust limit, swapped sensors, ceiling proof, drift alarm) | `docs/configuration.md`, `docs/how-it-works.md`, `LEARNERS`, `swapped_learners`, `StandbyDecay`, `DriftDays`, `BIAS_LAPSE_DAYS` | `docs/how-it-works.md:1614` (*"none that a stove, an open window, a boost, a fault, or leaving or coming home fell within"*) is contradicted by E6a below.

Note: `r13-rca-unsampled-figure.md` was not found in the local review directory or on `origin/main`, so it was not consulted.

## Blocking findings

### E1 — `StandbyCooling.load()` + `taught()` install an unsampled `cooling_rate` when `cooling_samples` is `None`, non-numeric, `NaN`, or negative
- **Where:** `custom_components/heatpump_optimizer/dhw_learning.py:277-284`, `custom_components/heatpump_optimizer/fabric_learning.py:701-704` (same `taught()` helper used at `thermal_learning.py:166`).
- **Defect:** `taught(count)` is `finite_float(count) != 0`, which returns `True` for `None`, `"bad"`, `float("nan")`, and `-3` (only `0` returns `False`). In `StandbyCooling.load()`, `self.apply(float(rate))` executes **before** `int(stored.get("cooling_samples", 1))` is parsed, so `None`/`"bad"`/`NaN` apply `rate=0.4` before raising into `except` (leaving `samples=0`), and `-3` applies `rate=0.4` with `max(0, -3) == 0`.
- **Repro (`logs/repro_all.py`, `E1_taught_non_numeric_and_negative`, `logs/repro_all.log`):**
  - Head (`f5163930b9`): `taught_checks={"0": false, "None": true, "bad": true, "nan": true, "-3": true}`. For `{"cooling_rate": 0.4, "cooling_samples": ...}`: `zero` -> `rate=0.1, samples=0`; `absent_legacy` -> `rate=0.4, samples=1`; `none`, `bad_str`, `nan`, `negative` -> all yield `rate=0.4, samples=0`.
  - Base (`463533c559`): `zero` -> `rate=0.1, samples=0`; `absent_legacy` and all four invalid counts yielded `rate=0.4, samples=0`. Head introduces `taught()` and fixes `absent_legacy` (`samples=1`), but leaves all four invalid counts applying `rate=0.4` with `samples=0`.
- **Required:** Distinguish an absent `cooling_samples` key (legacy `#5070` -> `1`) from a present invalid/negative/zero value; parse and validate `count >= 1` before calling `self.apply()`. (Check `thermal_learning.py:166` as well, where `_restore_solar_aperture` calls `_gives_way(..., raw_ap.get("n"))`.)

### E2 — `SnapshotRing.observe_bias()` counts `bias = float("inf")` as out-of-band after `BIAS_LAPSE_DAYS` (regression vs base)
- **Where:** `custom_components/heatpump_optimizer/snapshots.py:175-180`.
- **Defect:** Line 175 computes `silent = bias is None or not np.isfinite(bias)`, line 179 sets `self._judged_c = None if silent else bias`, and line 180 checks `if bias is None or not abs(float(bias)) > BIAS_BAND_C:` instead of `if silent or not abs(float(bias)) > BIAS_BAND_C:`. For `bias = float("inf")`, once `_silent_days >= BIAS_LAPSE_DAYS` (14), `abs(inf) > 0.5` is `True`, so `_bias_days` increments instead of resetting.
- **Repro (`logs/repro_all.py`, `E2_observe_bias_inf_not_silent`, `logs/repro_all.log`):**
  - Base (`463533c559`): `bias=inf` -> `bias_days=0`, `alarmed=false`, `changed=false`.
  - Head (`f5163930b9`): after 14 days of `bias=inf` (`silent_days=14`), `judged_c=null` yet `bias_days_after_inf_lapse=1`, `streak_started="2026-01-13"`.
- **Required:** Change line 180 to `if silent or not abs(float(bias)) > BIAS_BAND_C:`.

### E4 — `sysid.py` omits `cfg_min_kw` in both `probe.learned_max_kw(...)` calls (cold-start / min-edit mismatch)
- **Where:** `custom_components/heatpump_optimizer/sysid.py:1420, 1462` vs `custom_components/heatpump_optimizer/draw_range.py:528, 1388, 1490`.
- **Defect:** Head adds `cfg_min_kw` to `DrawRange.learned_max_kw()` and passes it in `diagnostics_view()` and `solve_band()`, but omits it at `sysid.py:1420` (`_probe_waits`) and `sysid.py:1462` (`armable`). On a cold start (`draw.config` is `None`, so `window_min = 0.0`) or after `min_electrical_power` increases, `_near_floor()` evaluates against `0.0` (or the old minimum) in `sysid.py`.
- **Repro (`logs/repro_all.py`, `E4_sysid_omits_cfg_min_kw`, `logs/repro_all.log`):**
  - 12 ceiling probe samples at `2.0 kW`, no ordinary samples (`draw.config=None`), `min_electrical_power=1.5`, `max_electrical_power=5.0`.
  - Base (`463533c559`): `solve_band` returns `2.0` (`measured_below_configured`); `learned_max_kw(t)` returns `2.0`.
  - Head (`f5163930b9`): `solve_band` returns `null` (`"contradicted"`), `learned_max_kw(t, 1.5)` returns `null`, yet `sysid.py:1420, 1462` call `learned_max_kw(now.timestamp())` which returns `2.0` — extending the probe wait from 7 to 30 days and skipping the ceiling probe.
- **Required:** Pass `cfg_min_kw` (`min_electrical_power`) at both `sysid.py:1420` and `sysid.py:1462`.

### E6a — `accuracy.settle_room()` keeps `DriftDays.clean_since` unbroken across any `passed=True` transient freeze, contradicting `docs/how-it-works.md:1614`
- **Where:** `custom_components/heatpump_optimizer/accuracy.py:329`, `custom_components/heatpump_optimizer/learning_freeze.py:295-300`, `custom_components/heatpump_optimizer/coordinator.py:6993`, `docs/how-it-works.md:1614`.
- **Defect:** `Stood.passed(why)` returns `True` whenever `why` is no longer standing at the cycle read — regardless of how much of the interval it occupied. `settle_room()` passes `passed or not off_plan(frozen)` to `drift.follow()`, so a 25-minute wood stove fire, pump fault, or cooling run inside a 30-minute interval that clears before the read preserves `clean_since` and lets 12-hour room promises spanning it settle as clean evidence.
- **Repro (`logs/repro_all.py`, `E6_stood_passed_and_clock_and_offline_flap`, `logs/repro_all.log`):**
  - Head (`f5163930b9`): 25-min `external_heat_source` (`00:02`–`00:27`) in a `00:00`–`00:30` interval gives `a_since=["external_heat_source"]`, `a_passed_after_25min_stove=true`, and `clean_since` remains `"2026-01-09T12:00:00+00:00"` (`a_clean_since_preserved=true`).
- **Required:** Either gate `passed` on the duration share (so only negligible blips preserve `clean_since`) or align `docs/how-it-works.md:1614` with the actual rule if any cleared event is meant to be kept.

## Non-blocking notes

- Note: timezone: **E3 (`SnapshotRing` date vs `dt_util.as_local`)** — `snapshots.py:157, 173, 192` use `now.date()` while `coordinator.py:6672` and `accuracy.py:301` explicitly use `dt_util.as_local(now).date()`. In HA, `dt_util.now()` carries `DEFAULT_TIME_ZONE` so normal runtime calls match local time, but any UTC-aware caller in a non-UTC zone (e.g. `UTC+2` in `logs/repro_all.log`, `E3_utc_vs_local_drift_double_count`) counts the same closed local day `2026-01-05` twice (`bias_days=1` at `23:30 UTC`, `bias_days=2` at `00:00 UTC`, `streak_started="2026-01-04"`). Carry: R13-LEARN-EVIDENCE.
- Note: edge-case: **E6b (`Stood.observe()` clock set-back)** — `learning_freeze.py:283` clamps `ended` to `now` without clamping/dropping `began > ended`, leaving inverted span `("2026-01-10T12:00:00+00:00", "2026-01-10T11:00:00+00:00")` in `_passed` for 24h (`logs/repro_all.log`). Carry: R13-LEARN-EVIDENCE.
- Note: edge-case: **E6c (`Stood._falsifies()` offline flap window)** — Three 10-min `pump_offline` outages spaced 2h50m apart span `> FLAP_BLIND_H = 3.0 h` with gaps `<= OFFLINE_GAP_H = 3.0 h`, so the 3rd outage is treated as flapping (`c_3rd_10min_outage_blocks=false`). Carry: R13-LEARN-EVIDENCE.
- Note: edge-case: **E7a (`StandbyDecay.coarse` one-way latch; `step=0.1` bias)** — `fabric_learning.py:341` permanently latches `coarse=True` on one flat reading and `interrupt()` does not clear it. In `logs/r13_learner_laws.log`, two `step=0.1` cells fall below `0.8` (`air=20.0+-0.0 step=0.1 cadence=60min learned/true=0.787`, `air=5.0+-5.0 step=0.1 cadence=30min learned/true=0.746`); the harness only counts `step >= 0.5`. Carry: R13-LEARN-EVIDENCE.
- Note: edge-case: **E7b (`DriftDays` 12h unbroken dark span)** — Because `clean_since` resets on every sunlit tick, nights shorter than 12h settle `0` 12-hour promises (`drift_12h_settled_over_3_days_with_10h_nights={}`), causing the alarm to rely on 1h out-of-band errors only and lapse after `BIAS_LAPSE_DAYS=14` silent days outside deep winter. Matches `docs/how-it-works.md:1611-1616`. Carry: R13-LEARN-EVIDENCE.
- Note: edge-case: **E8 (`ModeDwell.observe()` desynced `read_at`/`seen_at`)** — After `hear()` at `00:05`, `observe(00:02)` sets `seen_at="00:05"` while setting `read_at="00:02"` (`logs/repro_all.log`). Carry: R13-LEARN-EVIDENCE.
- Note: conflict: `git merge-tree --write-tree origin/main f5163930b9d8a451659efbbb244d2d67c6adce75` exits `1` with conflicts in `custom_components/heatpump_optimizer/coordinator.py`, `custom_components/heatpump_optimizer/drift.py`, `tests/closures.json`, and `tests/structure_budgets.json`. See `logs/merge_tree_origin_main.log`. Carry: R13-LEARN-EVIDENCE.
- Note: metadata: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched; `dev/governance/roles/` diff is empty; `tests/structure_budgets.json` moves only downward (`class_excess_loc` 13916->13864, `coordinator_attrs` 101->100, `coordinator_multiassigned_attrs` 70->69, `max_class_loc` 5408->5350, `module_excess_loc` 16581->16534). See `logs/metadata_checks.log`. Dismissed: no raise or version touch.

## What was run
- `python3 logs/repro_all.py --base <base-tree> --head <head-tree>` -> exit `0`; output in `logs/repro_all.log`.
- `dev/audit/harnesses/r13_learner_laws.py` (normal and `--perturb`, `--rules` and `--buffer` arms) -> exit `0`, elapsed `15s`: normal `runs_without_heat=3`, `heat_without_run=24`, `buffer_step_cells_outside_20_percent=0`; `--perturb` `runs_without_heat=4`, `heat_without_run=24`, `buffer_step_cells_outside_20_percent=9`; output in `logs/r13_learner_laws.log`.
- `git merge-tree --write-tree origin/main f5163930b9d8a451659efbbb244d2d67c6adce75` -> exit `1` (4 conflicting files); output in `logs/merge_tree_origin_main.log`.
- Metadata & role-diff checks -> exit `0`; output in `logs/metadata_checks.log`.

## What was not run
- `dev/audit/harnesses/r13_learner_laws.py --drift` (4x96 MPC solves skipped to stay within local Mac budget).
- `dev/audit/harnesses/r13_learn_evidence.py` and `r13_learner_laws_null.py` (full multi-house simulations skipped locally).
- Full test scripts (`tests/features_model.py`, `tests/features.py`, etc.), full CI gate, mutation table, `env_drift.py --all`, `carry_audit.py check`, `loop_ledger.py --propose-cause`.
