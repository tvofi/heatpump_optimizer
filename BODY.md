## Summary

Round 11 owner roster group `R11-DOCS-SCREENSHOTS` (Part 1 non-card-bundle screenshot refresh, absorbed `R11-DOCS-SUPPORTED-INSTALLS-LEVELS` supported-installs regeneration and `#4154` / `R11-SEAM-docs` carries).

### Part 1 Screenshot Pass (`docs/img/setup/**`, `docs/img/model/**` excl. `card-dhw-band-weekly.png`, `docs/img/readme/**`)
- `docs/img/setup/01-first-screen.png`: replaced (`1360x1906`, `4f46fd8be6b6` -> `d9e8987dbca5`; regenerated via `docs/img/setup/render_first_screen.mjs`: `"Setup"` -> `"setup"`).
- `docs/img/setup/02-optional-sensors.png`: replaced (`1360x4754` -> `1360x5164`, `0d3556b6640d` -> `15ab56be3a25`; re-rendered against `translations/en.json` for updated `floor_return_temp_entity`, `buffer_tank_temp_entity`, `heat_pump_mode_entity`, and `heat_pump_fault_entity` help texts).
- `docs/img/setup/03-menu.png`: current (`1360x866`, `e60fa8d50c62`, byte-identical; depicts `config.step.finish_setup`, not `options.step.init`).
- `docs/img/setup/04-quick-setup.png`: replaced (`1360x3242` -> `1360x3578`, `6756d48c2e5e` -> `1de0b9c3bc99`; re-rendered against `translations/en.json` for updated `buffer_tank`, `wood_furnace`, `wood_buffer_tank`, `wood_tank_bottom_entity`, and `upper_floor_emitter` help texts; `docs/index.html` `<img height>` updated `3242` -> `3578`).
- `docs/img/setup/05-prefill-offer.png`: current (`1360x1288`, `1387f07a106a`, byte-identical; matches `translations/en.json`).
- `docs/img/setup/06-prefill-result.png`: replaced (`1360x2464` -> `1360x2318`, `76011f5b5a4c` -> `32621eebb713`; removed stale `After saving` field not rendered by setup `async_step_device_prefill`).
- `docs/img/setup/07-wizard-temperatures.png`: replaced (`1360x2096` -> `1360x2478`, `067c664ff015` -> `a0feac6d3a88`; re-rendered against `translations/en.json` for updated `"Temperature settings"`, description, and `target_temperature`, `min_temperature`, `max_temperature` help texts).
- `docs/img/setup/08-setup-overview.png`: replaced (`1360x2018` -> `1360x1848`, `f5e1e2494381` -> `c912437fd707`; re-rendered from `topology.render_text_summary(topology.describe_setup(...))` without stray trailing backticks and matching `"System water: 500 L"` / `"- System water temperature: not configured"`; `docs/index.html` `<img height>` updated `2018` -> `1848`).
- `docs/img/model/dhw-demand-windows.svg`: current (`976a5e640fbe`, byte-identical under `tests/doc_claims.py` `check_figures`).
- `docs/img/model/dhw-store-decay.svg`: current (`e299be594d93`, byte-identical under `tests/doc_claims.py` `check_figures`).
- `docs/img/model/marginal-cop.svg`: current (`3400eb9d8adb`, byte-identical under `tests/doc_claims.py` `check_figures`).
- `docs/img/model/hydronic-coil.svg`: current (`8d7335f1a56d`, rendered pixels identical to `tests/setup_qa_render.mjs` output).
- `docs/img/model/hydronic-single-buffer.svg`: current (`230fb6e73052`, rendered pixels identical to `tests/setup_qa_render.mjs` output).
- `docs/img/model/hydronic-two-tank.svg`: current (`e4bae220207c`, rendered pixels identical to `tests/setup_qa_render.mjs` output).
- `docs/img/readme/banner.png` (`2560x640`, `cd0778aab70e`), `docs/img/readme/banner.svg` (`fb41d1e31044`): current.
- `docs/img/readme/how-it-works.png` (`2400x880`, `288bbe0e1061`), `docs/img/readme/how-it-works.svg` (`005430189595`), `docs/img/readme/how-it-works-dark.png` (`2400x880`, `86d344a9857d`), `docs/img/readme/how-it-works-dark.svg` (`a2774aa6f1c7`): current.
- `docs/img/readme/mermaid-how-the-pieces-fit.png` (`2296x830`, `20b98c412361`), `docs/img/readme/mermaid-how-the-pieces-fit-dark.png` (`2296x830`, `aa93a61d222e`), `docs/img/readme/mermaid-setup-flow.png` (`2296x6036`, `57b03429cdbe`), `docs/img/readme/mermaid-setup-flow-dark.png` (`2296x6036`, `3fd4a950793a`): current (verified by `tests/doc_claims.py` `check_readme_marketplace`).
- Card-bundle images (`docs/img/card/**`, `docs/img/model/card-dhw-band-weekly.png`) and brand assets (`docs/img/brand/**`) left untouched per split boundary.

### Carry Resolution
- **Carry 0 (`75f36180`) and Carry 3 (`1af37daf`)**: Added `k6` gate kind in `tools/audit/enumerate.py` and the `buffer-room-sensor` row in `dev/audit/config/supported_installs.json` (`ThermalParameters.buffer_room_current is not None` via `coordinator._live_sensor_fields`, `also_needs: CONF_BUFFER_ROOM_TEMP_ENTITY`), with an empty-M self-test refusal confirming fallback `buffer_room_temp` cannot pass.
- **Carry 1 (`6dd5011d`) and Carry 2 (`296550d7`, `eee44c8d`)**: Re-measured at `8f9ebc55344d`; production has no predicate gating tank standing loss on `needs hot-water tank or buffer tank`, so per the carry's rule ("enters only citing a production predicate") no row is added to `supported_installs.json` (see `## Forward-carry`).
- **Carry 4 (`820e3ccc`), Carry 6 (`d28e5b31`), Carry 8 (`aa2cdb8b`), and Carry 9 (`f33071ff`)**: Confirmed all seven `"planned"` groups merged on `origin/main` (`R11-D12-idle-floor`, `R11-D12-apply-schedule-dhw`, `R11-D12-card-buffer-label`, `R11-D12-wood-plant`, `R11-OWNER-WOOD-COST-SAVING`, `R11-D12-no-indoor-house`, `R11-D12-no-indoor-learners`), confirmed `wood_fuel.saving_includes_wood` remains live, removed all 8 `"planned"` fields and kept all four `objective.json` levels (`dhw`, `wood`, `cooling`, `rooms`) in `dev/audit/config/supported_installs.json`, and regenerated `docs/setup.md` via `python3 -I tools/audit/enumerate.py d12-installs --markdown`.
- **Carry 5 (`452440fb`)**: Updated `docs/configuration.md` (`What the control entity expects` setup pre-fill row and section 4 table row) to state `*Flow temperature*` requires a mixing valve and the two-zone model (`*Indoor temperature*` works with one zone or two), and removed the stale setup `device_prefill` `After saving` row.
- **Carry 7 (`D5-s1-01`..`04`)**: Updated `docs/configuration.md` layout catalog (`Two tanks, one 4-way valve`) to require `a wood-tank probe, top or bottom`; confirmed `docs/setup.md` (`Wood buffer tank`), `README.md` (`D5-s1-02`), and `docs/how-it-works.md` (`D5-s1-03`, `D5-s1-04`) already match production on `origin/main`.
- **Carry 10 (`58541d80`)**: Confirmed no tracked screenshot depicts `options.step.init` (`03-menu.png` depicts `config.step.finish_setup`), and updated `docs/setup.md` from `"eight"` to `"ten"` pages on the first options menu.

## Closes

n/a

## Head

`d05bfb887a2f02aa012de80729d02e7d55808e97`

## Architecture score

`Architecture score: dS +0.0000 NULL` (no production files under `custom_components/` modified).

## Mutation proof

Ran `tools/audit/seat/mutant_run.py --diff origin/main...HEAD` against `tools/audit/enumerate.py --self-test --production`:
- 18 of 19 mutants killed (all 11 production mutants in `si_gate` / imports `58`, `674`, `675`, `676`, `680`, `683`, `684`, `685`, `686`, `687`, `688`, plus 7 of 8 `si_self_test` mutants `1242`..`1247` and `1250`).
- 1 surviving mutant: `tools/audit/enumerate.py:1248 STMT_DEL  pass`, which replaces the `arm(...)` self-test assertion call inside `si_self_test` itself with `pass` (self-test statement in `tools/audit/enumerate.py`, not production `si_gate`).
- Probed 5 key mutants with `mutant_run.py --diff origin/main...HEAD --probe --cmd "python3 -I tools/audit/enumerate.py --self-test --production"` (`58 LINE_REVERT`, `674 GUARD_OFF`, `687 RETURN_DEL`, `688 RETURN_DEL`, `1250 CONST_SWAP`): all 5 returned `PROOF` (exit `0`), green on HEAD and on an inert appended comment edit.

## Null control

- Screenshot pass: unchanged tracked PNGs and SVGs (`03-menu.png`, `05-prefill-offer.png`, model SVGs, README figures) were left byte-identical (`current`).
- Supported installs D12 matrix & null-control plan-published: `tests/doc_claims.py` (`check_supported_installs`) verified every enumerated D12 install (`si_installs`) publishes a plan, `si_plan_published(..., broken=True)` reads false on solve failure, a flipped cell or flipped production gate (`_power_switch`) reddens `si_block_drift`, and `tools/audit/enumerate.py --self-test --production` (`63 arms`) verified `k6` returns `True` at `"0.0"` °C and `False` when `"unavailable"` or unconfigured `{}` while refusing `buffer_room_temp` fallback under empty-M.
- Reader docs (`452440fb`): `docs/configuration.md:595` (`What that set-point entity expects`) and translation strings matching `modbus_prefill.py` / `config_flow.py` left untouched.
- Note on D5-s1 baseline scripts at `8f9ebc55344d` / `d05bfb887a`: `page_names.py` exits `0` (`missing_pages=0`), `fee_refusal.py` exits `0` (`refused_rules=3`), `two_tank_gate.py` is an immutable baseline harness that exits `0` printing its hardcoded regex mismatches (`setup_md_mismatch=3`, `configuration_md_mismatch=1`) even though `docs/setup.md:212` (`either probe below it`) and `docs/configuration.md:1616` (`top or bottom`) match `two_tank_modelled`, and `control_paths.py` exits `1` (`StopIteration` at line 33) because `README.md` already replaced `"ECL110 control"` and `"three control paths"` on `origin/main`. Note also that `tests/entities.py` (`recorded: 2481.5s`) hit the 10-minute command timeout past check line 3124 (all entity/sensor/docs/service sections passed with zero failures; full completion runs in CI).

## Figures

- `python3 -I tests/doc_claims.py`: `ALL 473 checks PASSED` (exit `0`)
- `python3 -I tools/audit/enumerate.py --self-test`: `SELF-TEST passed (167 arms)` (exit `0`)
- `python3 -I tools/audit/enumerate.py --self-test --production`: `SELF-TEST passed (63 arms)` (exit `0`)
- `python3 -I tools/audit/enumerate.py d12-installs`: exited `0` (20 rows x 10 columns, matches `docs/setup.md`)
- `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16592`, `coordinator_attrs=133`, `seam_cut_total=415`, `dead_methods=0`, exit `0`)
- `python3 -I tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL` (exit `0`)
- `python3 -I tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8f9ebc55344d (a data-file read is not seen)` (exit `0`)
- `node tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0` (exit `0`)
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (exit `0`)
- `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)` (exit `0`)
- `node tools/site/build_docs.mjs`: `built 9 page(s)`, `RESULT: PASS` (exit `0`)
- `python3 dev/audit/rounds/round11/D5/s1/page_names.py`: `RESULT missing_pages=0 pages` (exit `0`)
- `python3 dev/audit/rounds/round11/D5/s1/fee_refusal.py`: `RESULT refused_rules=3 rules` (exit `0`)

## Red checks

none

## Unpinned sites

n/a: `tools/pr/ci_predict.py --base origin/main` reports 0 unpinned sites. The lone non-production mutant survivor in `tools/audit/enumerate.py:1248 STMT_DEL  pass` is an assertion line inside `si_self_test` itself rather than production code (`si_gate`), and all 11 production mutants in `tools/audit/enumerate.py` were killed.

## Forward-carry

- Carry 1 (`6dd5011d`) and Carry 2 (`296550d7`, body item `eee44c8d`, tank standing loss by surroundings): Carry: dismissed: no production predicate gates tank standing loss on `needs hot-water tank or buffer tank` (`ThermalModel` applies `buffer_room_temp`/`tank_room_temp` regardless of tank toggles, `battery.buffer_tank` requires a mixing valve, and `tank_room_temperature` has no `when=` gate), so per Carry 1 ("enters only citing a production predicate") no synthetic row is added to `dev/audit/config/supported_installs.json` or `dev/programme/rosters/wave-r11-groups.json`.

## Friction

none

## Contribution licence

- [x] I agree to the licence terms in [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) covering my contributions.
Third-party: none
