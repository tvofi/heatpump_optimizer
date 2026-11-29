Fix review: blocked bc071aa672a13878f6eed52069557d91022ebf12 mutation-vacuous: inputs.py entry_reader scale=config.staleness_max_age_scale deleted survives features.py, entities.py and guard_pins.py

bus-nonce: 9722a5479d23f853997f36c1214c56cd

## Block

- The body says `inputs.entry_reader` is the one place the watchdog switch and the age scale reach an `InputReader` (D1-s2-52, ADR-001 reader arm). The committed tests pin only the switch. Mutant M10 deletes the `scale=config.staleness_max_age_scale,` line from `entry_reader`. Every reader routed through it (current state, wood, humidity, PV meter) then reads with scale 1.0 whatever the entry configures. The mutant survives the PR's block `# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---` (`ALL 16 FEATURES BLOCK PASSED`), full `tests/features.py` (`ALL 6415 FEATURE CHECKS PASSED`, rc 0), `tests/entities.py` (`ALL 2802 ENTITY CHECKS PASSED`, rc 0) and `tests/guard_pins.py` (`ALL 159 GUARD PIN CHECKS PASSED`). The mutant is not equivalent: the finder's own harness `dev/audit/rounds/round11/D1/leads/humidity_reader_settings.py` reads `config_arms_disagree=0` at the head and `config_arms_disagree=1` under M10, through its `scale_3` arm (`age 540 min production=None configured=55.0`). The check `the humidity read obeys the entry's watchdog switch (D1-s2-52)` drives only the watchdog-off arm. Owed: a committed check of the scale arm (for example the humidity read at 1.5x the scale-1 limit under `staleness_max_age_scale: 3.0`, delivered, with the default arm withheld as its null), shown failing under M10. Evidence: `ev/M10.diff`, `ev/features_full_M10.tail`, `ev/ent_M10.log`, `ev/humidity_harness_M10.txt`, `ev/humidity_harness_head.txt`.
- My driver's other survivor is M7 (`type(data) in (int, float)` -> `isinstance(data, (int, float))` alone). It is equivalent: `displace_raw` starts as `None`, and the `isinstance(raw, (bool, type(None)))` arm maps a bare `True` to `None` either way. The body's M7 reverts both arms together, and that mutant is killed (`ev/mutants_block.txt`).

## Findings

- `pump_arbiter._reader` (custom_components/heatpump_optimizer/pump_arbiter.py:740) is a second constructor that applies the watchdog switch and age scale to an `InputReader`, and it passes no clock. So the body's claim that `entry_reader` is "the one place" those options reach a reader is false at this head. The arbiter does honour both options, so nothing reads wrongly today. Without a clock it now falls back to `datetime.now(UTC)` where it used to get `dt_util.utcnow`. The next round either moves the arbiter onto `entry_reader`, where the config shape allows it, or corrects the claim. Carry: dismissed: owed by this PR's own next round, which the block above already requires
- Two figures in the body come from out-of-tree probes. `$SCRATCH/probes/current_weather_port.py` (sha1 52feb315) is the port of `D14/s2/current_weather.py`, and `$SCRATCH/probes/outdoor_companion.py` (sha1 594947b9) is the companion for the flat `D17/s2/outdoor_sensor.py`. fixer.md step 18 says a rerun instrument lands in the PR. I rebuilt both independently and their figures reproduce (Evidence). Carry: dismissed: owed by this PR's own next round under fixer.md step 18, not another stage

## Evidence

- Round: first review of this PR (packet: `Review scope: full (first round: no --reviewed-head)`).
- Head: `bc071aa672a13878f6eed52069557d91022ebf12`. Its parents are `be41977ac4` (the merge of code head `3442a247c2`) and main `d33d125f6d`, as `## Head` states. `ev/HEAD.txt`.
- Merge with main: `git merge-tree --write-tree origin/main bc071aa672` (origin/main `258b0909976b`) exits 0, with `LEDGER-MERGE: resolved tests/structure_budgets.json`. GitHub reports `mergeable_state: dirty`, but the measured merge has no conflict. `ev/merge_tree.out`, `ev/merge_tree.err`.
- Role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Mutation proof, re-run with my own driver (`ev/mutate_driver.py`, reviewer's instrument) under the PR's block command. Killed: M1 humidity on `InputReader(self.hass, {})`, M2 PV gate off, M3 ended-reply arm off, M4 `current_weather` on row 0, M5 quiet mark off, M5b quiet ignoring `source_polls`, M5c `details()` quiet skip off, M6 live outdoor not handed on, M6b hold over the whole series, M7b bool admitted at the parse, M8 HA clock import restored. Survived: M7 (equivalent, above), M9 (wood reader on `InputReader(self.hass, ctx._config)`) and M10. Full `tests/features.py` kills M9 (4 `R10-BUFFER-OPENLOOP` checks) but not M10. `ev/mutants_block.txt`, `ev/features_full_M9.tail`, `ev/features_full_M10.tail`.
- Finder's harnesses, each run from its own tree, merge base `d33d125f6d` -> head (`ev/finder_harnesses_base_head.txt`):
  - `weather_stuck.py`: `stuck_published_fresh` 5 -> 0
  - `pv_stale.py`: `stale_cells_published` 6 -> 0 and `future_published` 1 -> 0
  - `staleness_flags.py`: `quiet_stale_flags` 6 -> 0 and `quiet_input_problem_on` 1 -> 0; null and polled arms 0 at both ends
  - `humidity_reader_settings.py`: `config_arms_disagree` 2 -> 0; `null_disagree` and `fresh_disagree` 0 at both ends
  - `parsers_fuzz.py --arm ecl110`: `ecl110_bool_accepted` 3 -> 0; `ecl110_numeric_null_control` 2 at both ends
  - `outdoor_sensor.py`: flat (`step0_outdoor_spread_K=0.000`) at both ends; its null reads 0.000 at both ends
  - `current_weather.py`: `AttributeError ... _covering_index` at both ends
  
  All of these match the body.
- Rebuilt ports (`ev/ports_base_head.txt`):
  - `current_weather_port.py`, the two-name rename, sha1 52feb315, the same as the body's: `wind_mismatch_hours` 72 -> 0, `booked_planned_wind_h30` 10.0 -> 40.0, `h0_match=1` and `outdoor_sibling_mismatch_hours=0` at both ends.
  - `outdoor_companion_rev.py`, my own build, which sets the outdoor option on the walked entry: `step0_outdoor_spread_K` 0.000 -> 35.000 and `step4_outdoor_spread_K` 0.000 at both ends. The unset null arm reads 0.000 at both ends.
- Metrics at the head (`ev/metrics_head.txt`):
  - `tests/structure.py`: `RESULT module_excess_loc=21627`, `seam_cut_total=415`, `class_excess_loc=17178`, `max_class_loc=7743`, `STRUCTURE RATCHET PASSED`
  - `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; the `tests/features.py` numstat against the merge base is 260/8, which equals the +252 `lines` raise
  - `m7_layer_edges.py`: `layer_violations=2`, with carriers `setpoint_check` and `snapshots`
  - `score.py --diff d33d125f6d`: `Architecture score: dS +1.2247 IMPROVES`, `layer_violations 6 -> 2 +1.2224` and `coord_footprint 2534 -> 2530 +0.0023`. The body quotes `2533 -> 2529`: the same delta, measured against an older main.
- Nothing in `VERSION`, `RELEASE_NOTES.md`, `manifest.json`, `tests/golden/claimed_drift.txt` or `tests/golden/card_claimed_drift.txt` is in the three-dot diff.
- Class rule for D1-s2-52: every production `InputReader(` construction is `entry_reader`'s or `pump_arbiter._reader` (`grep -rn 'InputReader(' custom_components/`). Unaged `state_power_kw` reads remain at coordinator.py:8712 (an event's `new_state`), running_signal.py:94 (meter change) and quiet_windows.py:374. These are outside the PV slot the body's `consumers.py` rule names.
- No new actuator-write refusal is in the diff (step 16): `forecast_reply_problem` keeps the held forecast and marks it stale; it skips no write.
- CI: `merge_train.py classify bc071aa672 --pr 3930` printed `WAIT bc071aa672a13878f6eed52069557d91022ebf12 pending: gate red: none` (rc 3) on every poll from 07:48 to 08:10 UTC, and again at the verdict. A blocked verdict does not wait for it. `ev/log.txt`, `ev/final.txt`.
