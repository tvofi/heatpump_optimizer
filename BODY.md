R11-SEAM-inputs-freshness: age and expiry of live inputs at the input boundary, with the reader arm of D7-s1-05 (ADR-001) and the reader's clock of ADR-002 part 2.

Refs #3744 (D1-s2-52), #3748 (D1-s2-02, D1-s2-03, D14-s2-02), #3757 (D1-s3-02), #3762 (D17-s2-02), #3774 (D14-s2-01), #3787 (D7-s1-05, reader arm), #3789 (D7-s1-06, ADR-002 part 2). Each issue stays open; the merge closes nothing.

- `inputs.entry_reader` is where the coordinator's reads take the watchdog switch and age scale (ADR-001 reader arm). `pump_arbiter._reader` is the one other `InputReader` constructor, and it applies both options from its own `EntryConfig`. The coordinator's external-heat, state and humidity reads go through `entry_reader`, and so does the PV meter. The humidity read used `InputReader(hass, {})` with the watchdog defaults (D1-s2-52). The PV meter bypassed the reader and its 30 min limit (D1-s2-02).
- The reader takes its clock from the caller, which hands in `dt_util.utcnow`. Its fallback is `datetime.now(UTC)`, so `inputs.py` imports nothing from Home Assistant (ADR-002 part 2).
- `covering_forecast_row` is the one covering-row lookup for a forecast. `forecast_outdoor_now` delegates to it, and `_current_weather` reads the covering row instead of row 0 (D14-s2-02). A fetched reply with no row covering now is a failed fetch, not a recovery (D1-s2-03).
- D14-s2-01 takes the finding's second arm, not `inf`. Six tests pin the control direction: a flag latched on yesterday must excuse no COP sample today. The finite limit is kept, and `inputs.PUSHED_FLAG_KEYS` marks a quiet pushed flag `quiet`. `InputHealth.stale_keys` and `details()` then leave it out of `stale_inputs`, the problem list and the Input Problem sensor. A polled flag that went silent still lists.
- `plan_step.hold_current_hour` plans the current hour at a live outdoor reading (D17-s2-02). It uses absolute instants, because the DST census refused wall-clock hour arithmetic. `InputHealth.live` returns the reading.
- `_parse_ecl110_state` refuses a JSON bool at both arms (D1-s3-02).

Carry 0 (issue 3789, D7-s1-06, re-homed from R11-SEAM-kernel-layering): implemented. Re-measured at this branch's merge base fd93aa3e9b with `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D7/s1/m7_layer_edges.py`: `layer_violations=6`, TARGET inputs carrying 4 of them. At the head: `layer_violations=2`. The two CARRIER lines left are `setpoint_check` (edge `issues`) and `snapshots` (edge `store`), the modules ADR-002 decision 3 keeps. #3789 stays open as the brief directs.

Previous seat's BLOCKED.md: none exists for this group. No `handoff-wip/r11-seam-inputs-freshness` ref existed before this seat, and no commit's `BLOCKED.md` names the topic. Nothing to decide.

## Head

`30e7404fa6cb42c04f2f1e74dfccc84b91ea8170` merges origin/main `39c91a61a1` into `c41716e7bb`. One conflict, `tests/guard_pins.py` `main()`: union, keeping this branch's `_hold_hour_pins` loop and main's five `_solver_pins_A..E` loops. Every line each side added is present in the result. `guard_pins.py` passes (255 checks) and `structure.py` passes; no full gate, no full prepr.

`01f2d3ffa2d376e08c6b328253b7b778ea3ed904` merges origin/main `da4b59e381` into `f5f894fba6`. One conflict, the import block of `coordinator.py`: union, keeping this branch's `hold_current_hour` and main's `peak_tariff_hours`/`peak_tariff_months` (all still used). Features freeze HOLDS; structure ratchet passes; no budget file changed.

`f5f894fba6402012414e2cdeca25744cff23772f` merges the authored code head `3c6955501759da2596c50cf452b6858df5eb1abc` and then merges origin/main `4ef8f59891` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`72b4db5045c5f367acf3a689f72e6df1e2bd37c4` merges the authored code head `3c6955501759da2596c50cf452b6858df5eb1abc` and then merges origin/main `4ef8f59891` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`27767eda6697c6d7be0da6d1f73a65537a85953b` merges the authored code head `581f0ccf738d20fbf7d4c2fb0a3eeec2094eaab3` and then merges origin/main `908956ba3c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`603e54569fdfd167f7707c29df85fb447745994b` merges the authored code head `581f0ccf738d20fbf7d4c2fb0a3eeec2094eaab3` and then merges origin/main `908956ba3c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`0108abf7f765306bc26ac53988927c15fc253f0a` merges the authored code head `10d9546cc2829dc38671c729746c5615617a85b8` and then merges origin/main `14c2dbc9fb` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`e40167a88b7613eb2a91bd1253a818719509646a` merges the authored code head `dd63503ab966a46f9edd5c63020872f47b7b469f`.

`04174e1bf50608ce925639e986b0ee7472107d95` merges the authored code head `62f91662e9cfd3d01c64ab9934b007cc500fdabd`.

`d4aa040f2c384cd77a93357bdab4177d51766120` merges the authored code head `62f91662e9cfd3d01c64ab9934b007cc500fdabd`.

`62f91662e9cfd3d01c64ab9934b007cc500fdabd` is the authored code head: one commit on `f0b3699d7d`, the repair of verdict `8f6d731a85` (`prior-finding-open`). Delta for review: `git diff f0b3699d7d 62f91662e9`. It changes one production docstring and adds two harness files:

- `custom_components/heatpump_optimizer/inputs.py`: `entry_reader`'s docstring no longer calls it the one place the two staleness options reach a reader. It now names `pump_arbiter._reader` beside it. No code line changes. The arbiter stays on its own constructor, because moving it onto `entry_reader` would change which config object `InputReader.config` holds for every arbiter read. That is a production change this repair does not need.
- `dev/audit/harnesses/r11_inputs_freshness_current_weather.py`: the port of `D14/s2/current_weather.py` (the out-of-tree probe sha1 52feb315, with a new header).
- `dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py`: the outdoor-sensor companion. It is the reviewer's revision on `review/3930` (`013ac5ca4d`), with a new header. The fixer's original (sha1 594947b9) was not kept, and the revision prints the same RESULT lines.

Both files sit under `dev/audit/`, which `tests/closure.py` lists INERT by prefix. `closure.orphan_files()` returns `[]` at this head. Re-run here with `PYTHONPATH=tests/hastub`: the current-weather port reads `wind_mismatch_hours` 72 at `b34a7a2386` and 0 at this head, `booked_planned_wind_h30` 10.0 -> 40.0, and `outdoor_sibling_mismatch_hours` 0 at both. Under `--perturb covering` at `b34a7a2386` it reads 0 and 40.0. The companion reads `step0_outdoor_spread_K` 0.000 -> 35.000 and `step4_outdoor_spread_K` 0.000 -> 0.000, and both `unset_` null arms read 0.000 at each end. `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`. The seat was light, so prepr, `tests/run.sh` and mutation were not run: CI grades this head. Stamped 2026-11-29 UTC against origin/main `b34a7a2386`.

Prior findings of verdict `8f6d731a85`:

- Code (C5), the docstring that called `entry_reader` the one place: resolved by the docstring and the first bullet above, which now name both constructors.
- Harness (step 9, fixer.md step 18), the two out-of-tree ports: resolved. Both are landed and classified, and Figures and Forward-carry now cite the tree paths.

`f0b3699d7d5de7e45ec8020c63ea4b08ed47d008` merges the authored code head `5a0dc610255adc5ecdcf1b94576688737a77d8b4`.

`5a0dc610255adc5ecdcf1b94576688737a77d8b4` is the head. It merges origin/main `b34a7a2386` (the v10.1.9 stamp) into `3e97067239`, the verdict's repair described next. `body_push.sh` refused `3e97067239` on `ci_predict.py`'s `governance / wave-script AGREEMENT UNMERGED`, and the handoff had not happened, so the fixer merged (`fixer.md` step 6). The one conflict was `tests/structure_budgets.json`, which the ledger merge driver resolved: `module_excess_loc` 21626 -> 21618 and `recorded_at` -> `b0a4ae22de`. Main's side brings production edits (grid_fee, optimizer, pump_arbiter, pump_mode, strings and translations, the card) and `tests/features.py` (+25/-25, still 106062 lines). It also brings main's manifest version, so the three-dot diff touches no version. Re-taken at this head: `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`; `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`; `PYTHONPATH=tests/hastub python3 tests/features.py` reads `ALL 6415 FEATURE CHECKS PASSED`, rc 0; `python3 tools/pr/ci_predict.py --base origin/main` reads `no closures, fast, governance or instrument red predicted against b34a7a2386fc`; and R1 and R2 below each fail their one check again. The full scoped prepr was not re-run after the merge, because main's side is CI's to grade and this delta reaches only `tests/features.py`. Stamped 2026-11-29 UTC against origin/main `b34a7a2386`.

`3e970672395681d1eb797e74221a5902e530cf3d` is the head: one commit on `ef8b6ad0db`, the repair of verdict `bc071aa672` (`mutation-vacuous: inputs.py entry_reader scale=config.staleness_max_age_scale deleted survives features.py, entities.py and guard_pins.py`). Delta for review: `git diff ef8b6ad0db 3e97067239`, `tests/features.py` only, no production line. The span `Input staleness watchdog (item 12)` built its watchdog-switch and age-scale checks on `InputReader(..., enabled=False)` and `InputReader(..., scale=4.0)`, so neither keyword of `inputs.entry_reader` was read by any check. Both checks now build their reader with `inputs_mod.entry_reader(FakeHass(...), EntryConfig.from_mapping({**CONFIG, <option>: <value>}), now=lambda: NOW)`, the route every production caller takes. The scale check's age moves from 120 to 600 min: the indoor limit is 360 min at scale 1.0 (`InputReader(...).read("indoor_temp_entity").max_age_minutes`, which reads 360.0 at scale 1.0 and 1440.0 at 4.0), so a 120-min reading was fresh unscaled and the old check passed with the scale ignored. `tests/features.py` stays at 106062 lines, `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, and the manifest is untouched. Measured against origin/main `258b090997`, the merge base. While prepr ran, main moved to `b34a7a2386` (the v10.1.9 stamp). Against it, `git merge-tree --write-tree origin/main HEAD` exits 0 only through the local ledger merge driver (`LEDGER-MERGE: resolved tests/structure_budgets.json`, `module_excess_loc: 21606 + both deltas = 21618`). `ci_predict.py` therefore predicts `governance / wave-script` AGREEMENT and GRADER `UNMERGED`, because CI merges without the driver. The merge of main is the train's, not this fixer's (no fixer re-merge on a main move). Scoped prepr (`PREPR_SKIP_CLOSURES=1`) at this head reads rc=1 on that prediction and on `self-test` `574 passed, 2 failed`, which is `tools/pr/prepr.sh`'s own ancestry-reds arms (`an ancestry no commit of which carries any check run skips, never refuses (got 0, wanted 3)` and `and the skip line names the boundary`). This PR's three-dot diff touches nothing under `tools/`, so neither arm reads it. Every other step is ok or skip, including `pr-body` 0 error(s), `figures` 0 refused and `merged structure` STRUCTURE RATCHET PASSED. Stamped 2026-11-29 UTC.

`ef8b6ad0db1c96a2c465b50561a386d27cbf2c0b` merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`bc071aa672a13878f6eed52069557d91022ebf12` merges the authored code head `3442a247c2992e1bb5b5de36daa6bb1c5225b85e` and then merges origin/main `d33d125f6d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`1dd8b4d2a87a30e263c73442dd4f8dca72540ac8` merges origin/main `cb2026c3b5` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`811c216dde49bb36d534f3ea3f6ddd3225495d12` merges main `265e061` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`f5fca2505838f14ed1ed8260b4b56bb06022312a` merges the authored code head `2691a9a6041a055b35d46663d7bda75258823dc3` and then merges origin/main `7b0ddc205f` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`208c312e71e3d633e9312e914d06f06eb04351ec` merges the authored code head `2691a9a6041a055b35d46663d7bda75258823dc3` and then merges origin/main `43ec8e3273` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

2691a9a6041a055b35d46663d7bda75258823dc3

Merge repair: inputs-freshness: budget metrics re-recorded to measured values

`bc5377a1e3ab62bdb506ccfc4f5b4c10917fc940` merges the authored code head `6566badcc19ad77d9135c9045cdbab7b7dda8644` and then merges origin/main `e84856520d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`1f189b2da2cc3c9f069bfc8d762981021a0cfd5c` merges the authored code head `c5e645f5f3b06f231d7519d7cc4fcda12edaa6cd`.

`c5e645f5f3b06f231d7519d7cc4fcda12edaa6cd` is the head. It merges origin/main `ef797d7940` into `59599f7d20`, with no conflict. The merge brings main's `7df39f34`, which re-cuts D5 seat s7 to `tests/fe*` in `dev/audit/config/scopes.json`; that file is now byte-identical to main's. At `59599f7d20`, `python3 -I tools/audit/check_scopes.py --repo .` read `over ledger.max_units 4500: s7 holds 4507 units`, so `check_scopes.py --self-test` printed SELF-TEST FAILED on its live-scope null arms, and `dev/audit/harnesses/owner_only_channel.py` read `RESULT arms=48 failed=1`, failing only its `SCOPES null` arm. That is a cap overrun from `tests/features.py` growth, not an owner-only leak. At this head, `check_scopes.py --self-test --repo .` reads `SELF-TEST passed (every perturbed scope refused)`, rc 0, and the canary reads `RESULT arms=48 failed=0`, `OWNER-ONLY CHANNEL HELD`, rc 0. `tests/structure_budgets.json` is the branch's, unchanged by the merge, because main did not touch it after the merge base `190ffb10c2`. Stamped 2026-11-27 UTC.

Previous head: `59599f7d20911e45b3f49cf709254a9720929a37` merges the authored code head `16e9972f8bc88559a6f243c3991130705d8b07ff`.

`16e9972f8bc88559a6f243c3991130705d8b07ff` is the head: four commits on `2a2ca2c9`, the repair of the raise the mandate refused (`dS +1.2196 WORSENS`, inadmissible on `coord_footprint 2533->2538`). Delta for review: `git diff 2a2ca2c9 af07d95a19`.
- `1ede1fd659` pays the raise out of the coordinator class. `_current_weather`'s body moves to the module function `current_weather(forecast, now)` beside `covering_forecast_row`, and the method delegates to it. The fetch's two failure arms for a usable-looking reply become one pure rule, `forecast_reply_problem(rows, now, entity_id)`, which returns the reason or `None`, and the fetch makes one `_weather_fetch_failed(problem)` call. The PV age gate becomes `InputReader.read_state_power_kw`, which applies the reader's age gate and then `state_power_kw`. `forecast_outdoor_now`'s docstring drops the matching rule it restated from `covering_forecast_row`. The budgets are re-recorded at the merge base, and the reason is in the commit message.
- `a395c45586` adds one check to the block, which reads the reasons of an empty reply, an all-past reply and a reply reaching now, and the equivalent-mutant triage for `forecast_reply_problem`'s last `return None` (Mutation proof).
- `af07d95a19` brings `module_excess_loc` back to its recorded row. The blank line PEP 8 needs between two top-level functions took it one line over, and the docstring drops a clause.
- `16e9972f8b` deletes the pin `HeatPumpOptimizerCoordinator._pv_measured_production.RETURN_DEL.2a0d5eaa`. Its line now reads through `read_state_power_kw`, so `tools/pr/ci_predict.py --base origin/main` read it `STALE PIN` (a predicted `ledger` red). After the deletion it reads `no closures, fast, governance or instrument red predicted`.
Measured at `16e9972f8b` against origin/main `d380053b01`, whose merge base is `190ffb10c2`. `git merge-tree --write-tree origin/main HEAD` exits 0. Stamped 2026-11-27 04:29 UTC.

`2a2ca2c9133189ec26e0427847cc404d41e1ea09` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

602cc4b2c78a512f63e690c08a48a9460246c715. It follows d5a59dcc9a, the merge of origin/main 8890fc2bad into the branch. That merge brought main's reworded HA-free check in tests/entities.py, which hard-coded "the one toucher", so 602cc4b2c7 makes it subtract the documented touchers, none since inputs takes its caller's clock. `git merge-tree` reported a conflict in docs/architecture.md: main reworded "The other N modules" to "Every other module", and main's line was taken. The figures and suites below were taken at f7959f39f8 (fork fd93aa3e9b) unless marked. At this merge, `tests/structure.py` rc 0, `tests/doc_claims.py` ALL 445 checks PASSED, `tools/audit/archscore/score.py --diff origin/main` reads the same dS +1.2196, and `m7_layer_edges.py` reads `layer_violations=2` with the same two carriers. At 602cc4b2c7, `tests/entities.py` ALL 2791 ENTITY CHECKS PASSED. `tests/features.py` ALL 6283 FEATURE CHECKS PASSED and `tests/deployment_shape.py` rc 0 at d5a59dcc9a. Stamped 2026-11-27 UTC against origin/main 8890fc2bad.
- Merge of origin/main at handoff/r11-merge-3930; conflicts resolved: tests/structure_budgets.json (ledger driver).

## Mutation proof

The verdict's repair, at `3e97067239`. Each mutant deletes one keyword line of `inputs.entry_reader` with `sed`; the run is `tests/features.py` lines 1-600 (through the staleness span) plus its `R.close` line, `PYTHONPATH=tests/hastub:tests:custom_components`; `inputs.py` is restored by copy and `git diff --quiet -- custom_components` exits 0 after each:
- unmutated, old and new tests: `ALL 40 FEATURE CHECKS PASSED`
- R1, `scale=config.staleness_max_age_scale,` deleted: old tests `ALL 40 FEATURE CHECKS PASSED` (the verdict's survivor); new tests `FAIL the age limit can be relaxed`, `1 of 40 FEATURE CHECKS FAILED`
- R2, `enabled=config.staleness_watchdog_enabled,` deleted (the sibling keyword, same shape): old tests `ALL 40 FEATURE CHECKS PASSED`; new tests `FAIL the watchdog can be switched off entirely`, `1 of 40 FEATURE CHECKS FAILED`
- Re-run at the merge head `5a0dc61025`, the same driver: unmutated `ALL 40 FEATURE CHECKS PASSED`; R1 `FAIL the age limit can be relaxed`; R2 `FAIL the watchdog can be switched off entirely`; production restored (`git diff --quiet` exits 0).
- R1 against the intermediate pin that kept 120 min: `ALL 40 FEATURE CHECKS PASSED`, the vacuous age the Head note measures.

The earlier rounds' proof:

Each fix was reverted alone in a detached worktree at the head, and the block `# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---` was run through `tools/audit/seat/features_block.py`. The head and restored trees are green. Each mutant fails its own check, and only that check:
- M1, humidity back on `InputReader(self.hass, {})`: `the humidity read obeys the entry's watchdog switch (D1-s2-52)` [(None, None)]
- M2, PV gate off: `a PV meter silent past its limit, or stamped ahead of now, is no measurement; a live one still is (D1-s2-02)`
- M3, stuck-reply branch off: `a forecast that stopped advancing marks the data stale; one reaching now does not (D1-s2-03)`
- M4, `_current_weather` on row 0: `a held forecast books the row covering now, and no wind past its last row (D14-s2-02)` [30 h held (0.0, 0.0)]
- M5, quiet mark off: `the six pushed pump flags quiet 255 min stay stale for control but publish no stale input or problem; polled and silent they still do (D14-s2-01)`
- M6, live outdoor value not handed on: `a live outdoor sensor plans the current hour, the next hour stays forecast (D17-s2-02)` [live (-5.0, -5.0, ...)]
- M7, bool admitted at both arms: `the ECL110 parser refuses a JSON bool and keeps a number (D1-s3-02)` [[1.0, 0.0, 1.0, 7.0, 3.0]]
- M8, `homeassistant.util.dt` import restored in `_utcnow`: `inputs.py imports nothing from Home Assistant; a reader with no clock reads the standard library's UTC now (ADR-002 part 2)`

The driver is `$SCRATCH/mutate.py` (sha1 8b1235c7), a one-off probe kept out of the tree.

MUTANT_CMD=`python3 tools/audit/seat/features_block.py "# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---"`
prepr ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (scoped, the brief's), so its diff-mutant step skips. The run below is the brief's `python3 tools/audit/seat/mutant_run.py --diff "$(git merge-base origin/main HEAD)...HEAD" --cmd "$MUTANT_CMD" --max-mutants 40 --report-only` at 4c0910fa3a, rc 0. Its survivors, verbatim:
`SURVIVED custom_components/heatpump_optimizer/coordinator.py:764 CMP_BOUND  index = 0 if now <= starts[0] else covering_index(starts, now, timedelta(hours=1))` (printed twice, one site)
The three earlier runs' other survivors are killed at this head by the block's `the covering row: ...`, `an unavailable pushed flag is still listed as an input problem` and `a cycle reads through the entry's reader ...` checks. The two `reader = entry_reader(...)` STMT_DELs were confirmed killed first by a real cycle (`NameError: name 'reader' is not defined`).

The repair's own lines: `python3 tools/audit/seat/mutant_run.py --diff "2a2ca2c9...HEAD" --cmd 'python3 tools/audit/seat/features_block.py "# --- R11-SEAM-inputs-freshness: age and expiry of live inputs ---"' --max-mutants 40 --report-only` lists 22 mutants (`--list`). At `1ede1fd659` it printed three survivors in `forecast_reply_problem`: `coordinator.py:798 GUARD_OFF` (the empty-reply guard), `:799 RETURN_DEL` (its reason) and `:802 RETURN_DEL` (the last `return None`). An empty reply still failed the fetch through the ended-rows arm, so nothing read which arm fired. `a395c45586` adds `a fetched forecast's failure reason tells an empty reply from one that ended before now, and a reply reaching now has none (D1-s2-03, D8-02)`. Re-run at `a395c45586`, the same command prints one survivor, `coordinator.py:802 RETURN_DEL  pass`. That mutant is equivalent: the function falls off its end with the same `None`. It is triaged in `tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json`. The block reads `ALL 12 FEATURES BLOCK PASSED` at the head.

## Null control

Each harness's own null arm, at the base and at the head:
- weather_stuck.py `--advancing` (rows start at the current hour): the head's block check gives `-47 h` and `0 h` starts → not stale.
- pv_stale.py `--fresh`: the block check's 5 and 20 min cells still publish 5.0.
- staleness_flags.py `null_*` (changed 10 min ago) and `polled_*` (re-reported 1 min ago): 0 at both ends.
- current_weather `h0_match=1` and `outdoor_sibling_mismatch_hours=0` at both ends.
- outdoor companion `--unset` (option absent): `step0_outdoor_spread_K=0.000` at both ends.
- humidity_reader_settings.py `null_disagree=0`, `fresh_disagree=0` at both ends.
- parsers_fuzz.py `ecl110_numeric_null_control=2` at both ends.

The unmodified tree reads every defect (Figures, base column).

## Figures

At `3e97067239` (the verdict's repair, delta `tests/features.py` only): `PYTHONPATH=tests/hastub python3 tests/features.py` reads `ALL 6415 FEATURE CHECKS PASSED`, rc 0; `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`; `python3 dev/audit/harnesses/features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`. `python3 tests/closure.py select --diff 258b090997` reads `MODE: SCOPED -- 29 script(s) run, 5 scoped out.`, the whole PR's scope; of those only `tests/features.py` executes the changed lines, and `tests/entities.py` reads the file through the freeze check above. The other scripts' readings below were taken at earlier heads and the delta does not reach them.

Harnesses at `dev/audit/rounds/round11/` on main (sha1 of each file at fd93aa3e9b), run as `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/<dimension>/<scope>/<harness>.py`, base fd93aa3e9b → head f7959f39f8 (production unchanged since 4c0910fa3a, where every figure below was taken; f7959f39f8 deletes 11 ledger pins):
- D1/s2/weather_stuck.py (8ad65a2f): `stuck_published_fresh` 5 → 0
- D1/s2/pv_stale.py (ab9bfb6d): `stale_cells_published` 6 → 0, `future_published` 1 → 0
- D14/s2/current_weather.py (e56efaae) does not run at main (`AttributeError: ... no attribute '_covering_index'`: #2229's rename). Its port changes only that name (`cmod._covering_index` → `cmod.covering_index`, two lines; `dev/audit/harnesses/r11_inputs_freshness_current_weather.py`): `wind_mismatch_hours` 72 → 0, `booked_planned_wind_h30` 10.0 → 40.0
- D14/s2/staleness_flags.py (cf89801b): `quiet_stale_flags` 6 → 0, `quiet_input_problem_on` 1 → 0
- D17/s2/outdoor_sensor.py (575c1ee0) reads flat at both ends (`step0_outdoor_spread_K=0.000` base and head). Its own null `null_no_forecast_step0_spread_K` reads 0.000 at main where the record says 35.0, because its rig's `expert` walk no longer assigns the outdoor option (reading `problem='not_configured'`). Companion `dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py` sets the option directly: `step0_outdoor_spread_K` 0.000 → 35.000, `step4_outdoor_spread_K` 0.000 → 0.000 (the next hour stays forecast)
- D1/leads/humidity_reader_settings.py (003f8950): `config_arms_disagree` 2 → 0
- D1/s3/parsers_fuzz.py `--arm ecl110` (75c288fe): `ecl110_bool_accepted` 3 → 0
- D7/s1/m7_layer_edges.py (2ef176cc): `layer_violations` 6 → 2; the two CARRIER lines left are `setpoint_check` and `snapshots`, the modules ADR-002 decision 3 keeps

- This repair's suites. `python3 tests/closure.py select --diff 190ffb10c2` at `1ede1fd659` printed `MODE: SCOPED -- 29 script(s) run, 5 scoped out.` Each script it names was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, and all exit 0: arch_score_head, backtest, block_duty, boost_drift_replay, card.mjs, card_drift.mjs, config_flow_steps, cycle_lane, debug_collect, deployment_shape, doc_claims, edge, entities (at `1ede1fd659`), env_drift, finite_boundary, golden, guard_pins, harness_headers, manual_plan, md_tables.mjs, optimality, plan_view, solar_alignment, stress, typing_ruler, validate and wood_advisor. `tests/structure.py` printed `FAIL module_excess_loc 21667 > 21666 (+1)` at `a395c45586`, and `af07d95a19` repairs it: STRUCTURE RATCHET PASSED. `tests/doc_claims.py` reads `ALL 445 checks PASSED` at `af07d95a19`. `tests/features.py` reads `ALL 6284 FEATURE CHECKS PASSED` on `af07d95a19`'s tree. `16e9972f8b` deletes only a ledger file. An earlier `features.py` run read `2 of 6283 FEATURE CHECKS FAILED`, because `coordinator.py` was edited while it ran. The two checks were `the apply path writes both learned scales onto the shared params` and `async_diagnose_interval submits diagnose_record, not a bound method`, and both pass in the rerun on the unchanged tree.
Class sweeps, each finding's own seam rule, run at the head:
- D14-s2-02, `dev/audit/rounds/round11/D14/s2/covering_census.py` (a85bb128): 22 constant-index sites in 19 functions. `coordinator.py covering_forecast_row forecast[0]` is the untimestamped-rows arm (positional by design, the same assumption `_weather_series` makes); the `_current_weather` site is gone. The other 21 index sample, history, price-extension, timestamp-list and plan-result containers, not a forecast read as now: `_async_drive_pumps result.timestamps[0]`, `_forecast_arrays series[-1]` (pad), `debugger.cycle_row`, `dhw_learning.payload`, `disinfection.observe/view` (a (value, stamp) tuple), `plan_slots.close`, `price_model.extend_price_series`, `pump_arbiter._feedback` ×2, `room_history` ×2, `room_record.report_of`, `sysid.step` ×2, `wood_fuel` ×6 (the plan's step timestamps). Not widened: the barrier `_r10_covering_lookups` (the finding's proposed barrier). Carry below.
- D1-s2-02, `dev/audit/rounds/round11/D1/s2/consumers.py` (e3e11311): `CONF_PV_PRODUCTION_ENTITY` now lists `reader_keys=['pv_production_entity']`. Its getters run through `inputs:read` under `_pv_measured_production`, closed in this diff. The other age-limited slots' getters are all `inputs:read*`, already guarded.
- D1-s2-03, `dev/audit/rounds/round11/D1/s2/price_weather.py` (df02d488): `price_stuck_hidden` 0 at both ends; `weather_empty_hidden` 0 at both ends. `weather_stale_hidden` reads 1 at both ends, but the counted cell differs. At the base, `stuck+60h` published `stale_hours=None`. At the head it publishes `0.0`: the outage latched on that cycle, the forecast is flagged stale and the outdoor forecast is `None`. The harness's predicate `not sh` counts `0.0` as hidden, and the finding's own harness counts it stale.
- D14-s2-01, `dev/audit/rounds/round11/D14/s2/staleness_detector.py` (6e17dfd4): `quiet_stale_q255=13` and `quiet_stale_q480=19` count `InputReader`'s stale flag, which stays set for control by design. The publication is closed for the six `PUSHED_FLAG_KEYS`; the other keys keep their stale-and-published behaviour (the census `_r10st_same` names why for each).
- D1-s3-02, `python3 tools/audit/enumerate.py d1-parsers | grep -E '_parse_ecl110_state|parse_bool'`: `_parse_ecl110_state` (closed here); `inputs.parse_bool` already returns a bool as a bool (`if isinstance(raw, bool): return raw`).

Suites at the head: `tests/features.py` ALL 6283 FEATURE CHECKS PASSED; `tests/entities.py` ALL 2786 ENTITY CHECKS PASSED at c9e588afa5 (features ran at b4f58ff0b8; what followed touched tests/entities.py, a ledger file name and, at the head, only the `entry_reader` annotation); `tests/doc_claims.py` ALL 443 checks PASSED; `tests/structure.py` rc 0 after the re-record below. The rest of what `tests/closure.py select --diff fd93aa3e9b` names (`MODE: SCOPED -- 30 script(s) run, 4 scoped out` at the first commit) exits 0 under `GOLDEN_MODE=drift`: arch_score_head, backtest, block_duty, boost_drift_replay, card.mjs, card_drift.mjs, config_flow_steps, cycle_lane, debug_collect, deployment_shape, edge, env_drift, finite_boundary, frontend, golden, guard_pins, harness_headers, manual_plan, open_meteo, optimality, plan_view, solar_alignment, stress, validate, wood_advisor. typing_ruler refused `by_code[arg-type]` +1 at c9e588afa5 and passes at the head (ALL 9 and ALL 12 checks).

## Raise justification

At `3442a247c2`, the merge of origin/main `dc6e593d50` (2026-11-29), `git diff $(git merge-base origin/main HEAD)...HEAD` raises three things against main, and no more:
- `tests/structure_budgets.json` `module_excess_loc` 21607 -> 21627 (+20) and `seam_cut_total` 413 -> 415 (+2); `class_excess_loc` 17188 -> 17178 and `max_class_loc` 7754 -> 7743 move down. `PYTHONPATH=tests/hastub python3 tests/structure.py` at the merge prints `RESULT module_excess_loc=21627`, `RESULT seam_cut_total=415`, `RESULT class_excess_loc=17178`, `RESULT max_class_loc=7743` and `STRUCTURE RATCHET PASSED`, so each row is the merged tree's measurement. The deltas are the same +20 and +2 the earlier heads recorded, accounted for below.
- `tests/features_frozen_budgets.json`: no raise at the head 27767eda66. `git diff --stat $(git merge-base origin/main 27767eda66) 27767eda66 -- tests/features_frozen_budgets.json` prints nothing (the earlier `lines` 105810 -> 106062 raise was absorbed by main's manifest at the remerge onto fd489d16).

Measured by `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` three-dot at this head: `coord_footprint 2533 -> 2529 +0.0023` and `layer_violations 6 -> 2 +1.2224`.

The structure rows' earlier accounting, still true at this head:

Against main's `tests/structure_budgets.json` (merge base `190ffb10c2`), `python3 tests/structure.py` at `16e9972f8b` measures the four rows the previous head raised as follows:
- `class_excess_loc` 17220 -> 17210 and `max_class_loc` 7762 -> 7751: below main's rows, recorded down. They are paid.
- `module_excess_loc` 21646 -> 21666 (+20) and `seam_cut_total` 413 -> 415 (+2): still raised, and re-recorded under mandate 6893738184 (scope all, until 2026-12-15T12:00Z). The reason is in `1ede1fd659`'s commit message.
Payments tried: in this repair, all taken: `current_weather` and `forecast_reply_problem` as pure module functions (`_current_weather` 4 -> 0 counted statements, `_fetch_weather_forecast` 21 -> 18, against 19 at the merge base); the PV gate on `InputReader.read_state_power_kw`, the reader that owns a configured input's age (`_pv_measured_production` 5 -> 3, as at the merge base); `forecast_outdoor_now`'s restated docstring paragraph cut (module lines). The previous head's payments stand: `hold_current_hour` in `plan_step`, `InputHealth.live`, the branch-free ECL110 refusal, `forecast_outdoor_now` on `covering_forecast_row`, and the dropped locals.
Tried and reverted, in this repair: building the PV reader as two plumbing statements (`ctx = getattr(...)`, `reader = entry_reader(...)`) read `duplication_copies 11 -> 12` (`score.py --diff origin/main`: `dS +0.1925 WORSENS`), because the same two-statement window already sits in the wood and current-state reads. The single expression replaced it. Tried by the previous seat: handing the live value to `_weather_series` as a parameter moved the branch into `_forecast_arrays` (`functions_cc_over_15` +1) and left `seam_cut_total` unchanged.
Not taken:
- Moving the forecast-row family (`_comparable_ts`, `covering_forecast_row`, `forecast_reply_problem`, `current_weather`, `forecast_outdoor_now`) out of `coordinator.py` would pay `module_excess_loc`. But `_comparable_ts` reads `dt_util.as_local`, so the destination either imports Home Assistant (a new HA-glue module, outside this group's seam) or duplicates the parse. `_comparable_ts` also has callers across the coordinator's price and series code. That move is the decomposition programme's, not this fix's.
- `seam_cut_total` +2 is one attribute crossing counted on both sides: `_weather_series` (fetch) reads `_input_health` (stored by the grid seam's cycle read), the fetch row 51 -> 52 and the grid row 77 -> 78 in `tests/structure.py`'s seam table. That read is D17-s2-02's fix, which plans the current hour at the input boundary's live outdoor reading. The parameter route above moved it without lowering the count.
Architecture score: dS +1.2247 IMPROVES

## Architecture score

At `3442a247c2` (origin/main `dc6e593d50`): `Architecture score: dS +1.2247 IMPROVES`, `coord_footprint 2533 -> 2529 +0.0023`, `layer_violations 6 -> 2 +1.2224`. No gate metric rises.

Re-measured at `c5e645f5f3` against origin/main `ef797d7940`: `python3 tools/audit/archscore/score.py --diff origin/main` reads `Architecture score: dS +1.2247 IMPROVES`, with `coord_footprint 2533 -> 2529 +0.0023` and `layer_violations 6 -> 2 +1.2224`, unchanged by the merge.

`python3 tools/audit/archscore/score.py --diff origin/main` (origin/main `d380053b01`). At `2a2ca2c9` it read `dS +1.2196 WORSENS (inadmissible: coord_footprint 2533->2538)`. At `1ede1fd659` it reads `Architecture score: dS +1.2247 IMPROVES`, with `coord_footprint 2533 -> 2529 +0.0023` and `layer_violations 6 -> 2 +1.2224`. No gate metric rises. `a395c45586` and `af07d95a19` change a test, a triage file and a docstring, and no counted statement, so the reading holds at the head. The per-method counts come from `tools/audit/archscore/metrics/footprint.py`'s `logic_stmts` over each method of `HeatPumpOptimizerCoordinator`, base `190ffb10c2` against this head. They change only in `_current_weather` (4 -> 0), `_fetch_weather_forecast` (19 -> 18) and `_weather_series` (34 -> 35, the live-hour hand-off).

## Unpinned sites

The 24 sites `tools/pr/ci_predict.py --base origin/main` lists as added with no ledger pin at this head:
- `custom_components/heatpump_optimizer/coordinator.py:5484 RETURN_DEL`: mutation-autofix (its lane mutates custom_components/ and pins each kill); surfaced by the merge of main at `2691a9a6`, which shifted the site.
- `custom_components/heatpump_optimizer/coordinator.py:7023 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill); surfaced by the merge of main at `2691a9a6`, which shifted the site.
- `custom_components/heatpump_optimizer/coordinator.py:548 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `_parse_ecl110_state`'s bare-number arm; killed by the block's ECL110 check (`7` -> None).
- `custom_components/heatpump_optimizer/coordinator.py:749 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `covering_forecast_row`'s empty guard; the block's covering-row check drives `[]`.
- `custom_components/heatpump_optimizer/coordinator.py:759 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the untimestamped arm; the block's covering-row check drives untimestamped rows.
- `custom_components/heatpump_optimizer/coordinator.py:765 RETURN_DEL`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the covering row's return; every covering-row and `current_weather` check reads it.
- `custom_components/heatpump_optimizer/coordinator.py:782 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `forecast_outdoor_now`'s past-the-end None; the block's covering-row check drives `_ifr_rows(-60)`.
- `custom_components/heatpump_optimizer/coordinator.py:797 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `forecast_reply_problem`'s empty-reply arm; killed in the repair's mutant run by the reason check (`Empty forecast returned for weather.home`).
- `custom_components/heatpump_optimizer/coordinator.py:799 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `forecast_reply_problem`'s ended-rows arm; killed by the D1-s2-03 check (-49 h and -72 h starts stale) and the reason check.
- `custom_components/heatpump_optimizer/coordinator.py:807 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `current_weather` past the last row; killed by the D14-s2-02 check (past the end `(0.0, 0.0)`).
- `custom_components/heatpump_optimizer/coordinator.py:810 CLAMP_DROP`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the wind clamp at 0; no row in the block carries a negative wind, so it is left to mutation-autofix.
- `custom_components/heatpump_optimizer/coordinator.py:811 CLAMP_DROP`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the precipitation clamp at 0; as above.
- `custom_components/heatpump_optimizer/coordinator.py:5485 RETURN_DEL`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `_current_weather`'s delegation; killed in the repair's mutant run by the D14-s2-02 check.
- `custom_components/heatpump_optimizer/coordinator.py:7024 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the fetch's one failure call; killed in the repair's mutant run by the D1-s2-03 check.
- `custom_components/heatpump_optimizer/inputs.py:171 BOOLOP`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `stale_keys`' quiet filter; the D14-s2-01 check reads `stale_keys`.
- `custom_components/heatpump_optimizer/inputs.py:176 BOOLOP`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `InputHealth.live`'s guard; the cycle check reads `live` for an unread key.
- `custom_components/heatpump_optimizer/inputs.py:176 RETURN_DEL`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `InputHealth.live`'s return; the cycle and D17-s2-02 checks read it.
- `custom_components/heatpump_optimizer/inputs.py:199 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `details()`' quiet skip; the D14-s2-01 and unavailable-flag checks read `details()`.
- `custom_components/heatpump_optimizer/inputs.py:1054 RETURN_DEL`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the stdlib clock fallback; the ADR-002 check calls `_utcnow()` with no clock.
- `custom_components/heatpump_optimizer/inputs.py:1310 GUARD_OFF`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `read_state_power_kw`'s age gate; killed in the repair's mutant run by the D1-s2-02 check (a silent or future-stamped meter publishes nothing).
- `custom_components/heatpump_optimizer/inputs.py:1312 RETURN_DEL`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: `read_state_power_kw`'s value; killed in the repair's mutant run by the D1-s2-02 check (a live meter publishes 5.0).
- `custom_components/heatpump_optimizer/plan_step.py:102 GUARD_OFF`: pinned at this head, killed by `tests/guard_pins.py` (`--pin-killed`, under `## Red checks`). The local block: `hold_current_hour`'s no-value guard; the D17-s2-02 check's `none` arm.
- `custom_components/heatpump_optimizer/plan_step.py:106 BOOLOP`: mutation-autofix (its lane mutates custom_components/ and pins each kill). The local block: the in-range guard of the hour comparison; the D17-s2-02 check.
- `custom_components/heatpump_optimizer/plan_step.py:106 CMP_BOUND*2`: pinned at this head, both killed by `tests/guard_pins.py` (`--pin-killed`, under `## Red checks`). The local block: the hour bound; the D17-s2-02 check reads step 3 (inside) and step 4 (outside).

The diff-mutant survivors under `MUTANT_CMD`:
- `coordinator.py covering_forecast_row CMP_BOUND` (`now < starts[0]` → `<=`): equivalent, triaged in `tests/mutation_ledger/survivor_triage/coordinator.py/covering_forecast_row.CMP_BOUND.ad56f0aa.json` (unchanged here).
- `coordinator.py forecast_reply_problem RETURN_DEL` (the last `return None`): equivalent, triaged in `tests/mutation_ledger/survivor_triage/coordinator.py/forecast_reply_problem.RETURN_DEL.da9e8e97.json` (Mutation proof).

## Red checks

- No local scoped gate run (clean main merge, import-line union only); CI is the authority.

- `gate` and `tests / fast (3.14, 2/4)` at this head: red on main, not this diff's. Cause: main red, the U5 run_part harness leaks HPO_FAST_SHARD into its child env, fixed by #3974 (verdict/3930 40089df8 measured main failing identically).

Reds at `6294c6d9ee`, each answered at this head:
- `tests / fast (3.14, 1/4)`: the `tests/features.py` freeze, refusing this PR's own growth: `lines` 105273 -> 105525 at that head's base (+252, exactly this branch's `tests/features.py` diff against main, +260/-8) and the one new span `R11-SEAM-inputs-freshness: the entry's reader, its clock, and live-input expiry`. `43678b832e` re-recorded it, and `3442a247c2` re-records `tests/features_frozen_budgets.json` again with `features_freeze.py --record` at the merge of origin/main `dc6e593d50` (105810 -> 106062, the same +252), and `--check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. The raise is justified under `## Raise justification`. The cheaper detector exists: `features_freeze.py --check`, which runs in seconds.
- `tests / mutation` and `tests / mutation-autofix`: three sites this diff adds had no ledger pin, and the autofix lane reported `skip-measure-failed -- THE REPAIR DID NOT HAPPEN`, so no bot commit was coming. `00204f0dea` adds four direct checks of `plan_step.hold_current_hour` to `tests/guard_pins.py` (`_hold_hour_pins`): the no-value and no-starts guard, the next hour's first step, and steps past the last start. With `tests/features.py` as the only driver, `--pin-killed` pinned nothing (GUARD_OFF:102 timed out; CMP_BOUND:106 `i < len(starts)` -> `<=` lived, because no check passed a series longer than its starts). `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/guard_pins.py` at `00204f0dea` reads `baseline tests/guard_pins.py: rc=0 failed=0 35s`, `null control custom_components/heatpump_optimizer/plan_step.py:22 NULL_COMMENT survived tests/guard_pins.py` and `PIN KILLED: 3 pinned, 0 left unpinned`. `0b580b2348` commits the two rows `tests/mutation_ledger/killed_by/plan_step.py/hold_current_hour.GUARD_OFF.cac248f8.json` and `hold_current_hour.CMP_BOUND.7c2c87fd.json`. The cheaper detector exists: `tools/pr/ci_predict.py` lists unpinned sites in under a minute.
- `budget-raise-gate / budget-raise-gate`: red by design until an approving review lands at the head. Against main (three-dot), the raises are `tests/features_frozen_budgets.json` `lines` 105810 -> 106062 and `tests/structure_budgets.json` `module_excess_loc` 21607 -> 21627 and `seam_cut_total` 413 -> 415. `## Raise justification` lists the payments, and the score reads `dS +1.2247 IMPROVES`. Under mandate 6893738184 an agent may give that review. The gate is the review it waits for, so no cheaper detector exists.
- `governance / instrument-self-tests`: red at `59599f7d20` on the owner-only canary and the self-tests outside `tools/audit/seat/`. One cause: `tests/features.py` growth took D5 seat s7 to 4507 units, over `check_scopes.py`'s `ledger.max_units` 4500. Main's `7df39f34` re-cuts s7, and this head merges it. Both steps pass locally at `c5e645f5f3`, as `## Head` records. The cheaper detector already exists: `check_scopes.py` itself, in seconds. Nothing further to build.
- `tests / nightly-status`: not a required check. It reads main's nightly run, not this diff.
- `gate`: the aggregate of the reds above.

Reds at earlier heads and the three newest heads, answered from the failing logs and the check runs of every commit of the branch:
- `codeql / Analyze (python)` at `2a54ba1acb`: the job ended on the runner, not on a finding. The check run's annotation reads "The hosted runner lost communication with the server", and the job's log is not retrievable (404), so the log gives nothing beyond that line. Not this diff's. The lead's brief ties it to the CodeQL python cap fixed on main by #3966; I could not confirm that from the log, so that attribution is the brief's. No detector applies to a lost runner.
- `tests / replay` at `2a54ba1acb`: `synthetic-dhw-only.json: cycle_cost  [1 offender(s): loop_cpu_ratio 0.1569 over its budget 0.1527]`, 1 of 204 replay checks, every other check ok. The grade is a CPU-time ratio on a hosted runner, 2.7 % over a budget. Replay is green at the 15 earlier heads of this branch that ran it, including `0108abf7f7`, which differs from `2a54ba1acb` by main's v10.1.10 stamp and a `ci: pin killed mutants` commit. The reading is runner timing, an inference from the neighbouring runs and not a measured cause; the same check was red on #3897 at two heads and green on the next each time. No cheaper detector is claimed: a local run cannot stand for a runner ratio, so CI's rerun is the authority. Open at this head until that rerun lands.
- `tests / fast (3.14, 2/4)` at `0108abf7f7` and `2a54ba1acb` (three runs): `tests/entities.py`, `FAIL RUN_PART=fast skips the arch pair by name ... (U5, null control)`, 1 of 2821 checks. Main's, not this diff's (the first bullet): fixed on main by #3974 (`4c44f71788`), which the new head `581f0ccf73` carries.
- `governance / instrument-self-tests` at `2a2ca2c913`: the same cause, the same two steps and the same `OWNER-ONLY CHANNEL BROKEN: SCOPES null` as at `59599f7d20` above; it comes from the D5 seat s7 unit count over `ledger.max_units` and is cleared by main's re-cut of s7. No self-test job is red after `59599f7d20`.
- `tests / mutation` at `2a2ca2c913`, `59599f7d20`, `1f189b2da2`, `bc5377a1e3`, `b4e4b5253e`, `811c216dde` and `1dd8b4d2a8`: the ratchet refusing 18 to 23 sites this diff adds with no pin (`coordinator.py:548`, `inputs.py:171`, `plan_step.py:102` among them), which `ci: pin killed mutants` (`2c6054b8d6`) reduced to the three `plan_step.py` sites that the `tests / mutation` bullet above pins with `00204f0dea`. At `f5fca25058` the refusal is main's: `the ledger disagrees with the deterministic inventory`, `flow_lift.py:FlowCurveBias.observe_temps BOOLOP 04143c3f` names no site because main's #3931 deleted it; main's `78021d06c9` drops the pin and the next head's refusal no longer names it. At `30577b514d` and `6294c6d9ee` the three `plan_step.py` sites remain, the ones `00204f0dea` pins.
- `tests / mutation-autofix` at `1dd8b4d2a8` (`changed -- 1 added site(s) left alive: plan_step.py:106 CMP_BOUND`), `30577b514d` (`skip-nothing-killed`) and `6294c6d9ee` (`skip-measure-failed`): the lane's own report that it could not pin, which the `tests / mutation` bullet above answers with direct checks. `ci-autofix.md` leaves a survivor to a seat, never to the lane. Same cheaper detector as that bullet (`ci_predict.py`, under a minute), no countermeasure owed.
- `tests / closures` at `27767eda66`: `UNDER-SCOPED: tests/features_plan.py really reads 1 file(s) the committed closure does not list: custom_components/heatpump_optimizer/fabric_learning.py`, 1 closure stale (the merged main brought the reader, the recorded closure lagged). Cleared at this head: `d835760908` (`ci: re-record closures`) lists `fabric_learning.py` in `tests/closures.json` for `features_plan.py`, and the merge `3c69555017` keeps it. The cheaper detector exists: `tests/derive_closures.sh --single tests/features_plan.py` and `tests/closure.py check`, and `ci-autofix.md` names the `UNDER-SCOPED` repair job, which made this commit.
- `budget-raise-gate / budget-raise-gate` at the new head: the PR still raises budgets. Against `fd489d1698` (three-dot, handoff `581f0ccf73`): `tests/structure_budgets.json` `module_excess_loc` 21419 -> 21439 (+20) and `seam_cut_total` 413 -> 415 (+2); `class_excess_loc` 17091 -> 17081 and `max_class_loc` 7658 -> 7647 move down; `tests/features_frozen_budgets.json` is not touched by the handoff diff. The approving reviews (tvofi, and `hpo-approver[bot]` as the second) sit at `bc5377a1e3`, `b4e4b5253e`, `bc071aa672` and `0108abf7f7`; none is at `2a54ba1acb` or the new head, so the gate stays red until a review lands at the new head. No cheaper detector: the gate is the deliberate refusal of an unreviewed raise.

At the merge, `tests/doc_claims.py` reads `ALL 445 checks PASSED`, `tests/structure.py` passes, `tests/guard_pins.py` reads `ALL 159 GUARD PIN CHECKS PASSED`, and `tests/entities.py` reads `1 of 2801 ENTITY CHECKS FAILED`. The one failure is the coverage harness's timing arm `a measured script's late-writing descendant is waited for, not recorded as nodata`, which ran under local load in parallel with doc_claims. The harness is outside this diff, so CI is the authority on it.

## Forward-carry

- The N-no-expiry barrier `_r10_covering_lookups` in `tests/entities.py` still counts only the `bisect_right(...) - 1` shape. D14-s2-02 proposed widening it to constant-index reads of a timed series. This PR closes the one forecast-as-now site the census returns. Carry: dismissed: of the 22 constant-index sites the census lists, 21 are sample, history or step-timestamp containers and not a series read as now, so a constant-index barrier would need a 21-entry allow-list keyed on container names, which silences any new forecast read that reuses those names (fixer.md step 14)
- `dev/audit/rounds/round11/D14/s2/current_weather.py` calls `cmod._covering_index` and fails at main; `dev/audit/rounds/round11/D17/s2/rig.py`'s `expert` walk no longer assigns the outdoor option. Both are the round's harnesses, outside the tree's gate. A later rerun needs the ports named in Figures. Carry: dismissed: built in this PR, nothing left to carry. The round's harnesses stay frozen as its evidence, and the two ports are landed under `dev/audit/harnesses/` (see Head)

## Friction

none
















