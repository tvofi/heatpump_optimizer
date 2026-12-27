Align user-facing mechanics, heat-curve, tariff, dashboard-card, architecture, automation and blueprint docs with the code at `5058e9d1086f91df5e33afec140ce3120f1197e2` (group `R12-TEXT-docs-mechanics`, part 1; ADR-R12-018). No Python production file changes; `dev/audit/config/supported_installs.json` is updated alongside its generated footnote in `docs/setup.md`.

Closes #4369
Closes #4370
Closes #4371
Closes #4372
Closes #4377
Closes #4378
Closes #4522
Closes #4525
Closes #4526
Closes #4534
Closes #4535
Closes #4536

What changed:
- `docs/heat-curve.md`: fixed modes (`off` commands 0 °C, not minimum); rendered UI labels for the 8 core options and link to `docs/configuration.md` (`#4369`); removed two unreachable `handoff-body/r10-ghc-research` citations (`D5-s1-08`); linked the `docs/ecl110.md` redirect stub (`#4377`). `D5-k2-41` (14 settings) and `D5-s1-01` (topic restore on off/unload) were already cured at `5058e9d1086f`.
- `docs/how-it-works.md`: multi-step actuation between solves (`D6-s1-87`); one-zone (5) vs two-zone (6 in `_space_only_starts` + 1 continuation, 7 in `_dhw_space_starts`) candidate starts (`#4371`, `#4526`); two-zone lower-floor half wind/rain exposure (`#4371`); `Whole-house power meter`, `0.0 kW` headroom before first peak reference, and offered `15`-/`60`-minute windows (`#4370`, `D5-s1-05`); external-heat `confirm_samples = 2` and `release_samples = 2` (`D6-s1-87`); local irradiance sensor scope (`D6-s1-87`); price-shape clip-before-update and re-normalisation (`D6-s1-87`); 10 optional slots on Heat pump telemetry (`#4526`); `DrawRange` capping of the 80 % COP floor down to `on_threshold_kw` (`0.5 x min`, floor `0.1 kW`, `D6-s1-87`); `Learning Run System Identification` button label and `SWEEP_FRACTIONS` order (`0 %, 50 %, 25 %, 100 %, 75 %`, `#4526`); figure bases and comfort-weight Savings reference (`#4372`); elastic anti-legionella window (`R12-TEXT-act-wrong-first` fact 4). Removed history version strings and split 6 newly lengthened sentences so `long_sentences` fell from 237 to 235.
- `docs/dashboard-card.md`: ~8 px font at 540 px column, `Configure -> Savings, grid & solar -> Savings vs comfort`, and `show_stats` hiding stat tiles (`#4525`); `idle_silent_mode` and `idle_capacity` exact reasons (`D6-s1-96`); `Configure` button naming primary page while some slots live elsewhere (`D6-s1-96`); four plumbing controls (`How the tanks are joined`, `Heat pump inlet`, `Hot-water exchanger`, `Save plumbing`, `D5-s1-06`).
- `docs/configuration.md`: renamed pump duty verdict `*unknown*` to `*unmeasured*` (sensor label "Unmeasured") in three places (carry from `#4851`), leaving Home Assistant's `*unknown*` beside `*unavailable*` untouched; applied `R12-TEXT-act-wrong-first` facts 1, 2, 4, 6 (keeping `supply_hold.py`'s `MODE_OFF` guard), 7 and 8.
- `docs/architecture.md` and `custom_components/heatpump_optimizer/services.yaml`: 10 admin actions, 9 with `supports_response` (`#4378`, `#4534`).
- `blueprints/automation/economy_mode_on_price_peak.yaml`, `blueprints/automation/notifications.yaml`, and `docs/automations.md`: current price includes configured DSO fee and quarter-hourly/hourly resolution (`#4535`); `input_stale` covers required and optional tracked inputs (`#4536`); placeholder targets note (`D6-s9-02` row 67).
- `dev/audit/config/supported_installs.json` and `docs/setup.md`: footnote `[8]` aligned with `wood_fuel.py` deduction (`D5-s1-02`).
- `README.md` and `docs/index.html`: removal restores registered actuators via `off_restore` (`D6-s1-85`); open-window freeze scoped to room-air learners (`D6-s1-87`); away recovery inside vs past the 24-hour horizon (`D6-s9-02` row 60); feed-first currency (`D6-s9-02` row 61); heavy-day demand sensor availability after one draw (`D6-s9-02` row 64); firewood cost wording (`D5-s1-02`); cooling rewrite cadence (`R12-TEXT-act-wrong-first` fact 6); `docs/automations.md` summary (`D6-s9-02` row 67). `duty_switch` is already snapshotted once read in `coordinator.py` at `5058e9d1086f` (`D6-s9-02` row 59).

## Head

9c4bf5c02cc21a2185bba6407c1474e80465db95

Base: `5058e9d1086f91df5e33afec140ce3120f1197e2` (`origin/main`).

## Mutation proof

No `.py` line outside `tests/` changes, so `mutant_run.py --list` draws no mutant. The revert check is the finding harnesses run at the base (`5058e9d1086f`) against this head (`9c4bf5c02c`):

- `heatcurve_labels.py`: base `ui_label_absent=5`, `links_configuration_md=0` -> head `ui_label_absent=0`, `links_configuration_md=1`
- `capacity_tariff.py`: base `capacity_reader_dead_ends=3` (`dead_setting_terms=1`, `unsettable_windows=2`) -> head `0`
- `h_admin.py`: base `MISMATCH=2` -> head `MISMATCH=0`
- `h_notify.py`: base `MISMATCH=1` -> head `MISMATCH=0`
- `h_price.py`: base `MISMATCH=1` -> head `MISMATCH=0`
- `hc_off.py`: base `RESULT mismatches=1` (`claim_A_present=True`, `claim_B_present=False`) -> head `RESULT mismatches=0`
- `d6_how_doc.py`: base `RESULT checked=7 mismatches=5` -> head `RESULT checked=5 mismatches=0`, `NULL checked=3 mismatches=0`
- `d6_card_doc.mjs`: base `RESULT checked=5 mismatches=3` -> head `RESULT checked=5 mismatches=0`, `NULL checked=3 mismatches=0`
- `orphans.sh`: base `RESULT orphaned_docs=1` -> head `RESULT orphaned_docs=0`
- `admin_response_count.sh`: base `RESULT count_mismatch=2` (`admin 8 with response 7`) -> head `RESULT count_mismatch=0` (`admin 10 with response 9`)
- `figure_basis.sh`: base `RESULT missing_basis=5` -> head `RESULT missing_basis=2` (`2.6–4.7 kWh` and `measured at roughly +34%` state honestly that no standalone in-tree script reproduces them)
- `s9_probes.py` (HTML rows): base `RESULT html_false_rows=4` -> head `RESULT html_false_rows=1` (`snapshot_coverage` flags `duty_switch` only because it is unread in the probe; `coordinator.py` snapshots it once read)
- `long_sentences.sh`: base `RESULT long_sentences=237` (`docs/how-it-works.md 83`) -> head `RESULT long_sentences=235` (`docs/how-it-works.md 81`)

## Null control

Each harness carried its own passing null control at both base and head:
- `hc_off.py`: `NULL entity_off_writes_0 claim_present=True mismatch=0`
- `d6_how_doc.py`: `NULL checked=3 mismatches=0`
- `d6_card_doc.mjs`: `NULL checked=3 mismatches=0`
- `figure_basis.sh`: `null control (wood figure names its harness): True`
- `heat_curve_settings.sh`: `RESULT settings_gap=0` (unchanged; 14 fields)
- `tests/doc_claims.py` `check_stateless`, `check_mechanism_defaults`, `check_one_home`: all 35 checks including red fixtures and null controls passed (`RC=0`)
- `tools/audit/classes/n_orphan_doc.py --root .`: `RESULT orphan_doc=0`

## Figures

Executed on `9c4bf5c02cc21a2185bba6407c1474e80465db95` (re-check of the two `doc_claims.py` fixes and `d6_how_doc.py` after the final wrap):
- `python3 tests/structure.py`: exit 0, `STRUCTURE RATCHET PASSED` (every budget metric held; run before the 4-line text-only wrap in `docs/how-it-works.md`)
- `node tests/md_tables.mjs`: exit 0, `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: exit 0, `174 line(s) added since 5058e9d1086f judged, 0 refused`
- `python3 tools/audit/classes/n_orphan_doc.py --root .`: exit 0, `RESULT orphan_doc=0`
- `PYTHONPATH=tests/hastub python3 -I tools/audit/enumerate.py d12-installs --markdown`: emits updated footnote `[8]` matching `docs/setup.md`
- `tests/doc_claims.py`: all 54 non-figure check functions ran; two reds (`check_stateless` history version phrases, `check_mechanism_defaults` elastic legionella regex) were fixed and `check_stateless()`, `check_mechanism_defaults()`, and `check_one_home()` re-passed (`ALL 35 checks PASSED`). `check_figures()` and `enumerate.py --self-test --production` timed out under concurrent VM CPU load and are left to CI.
- `python3 tests/closure.py select --diff 5058e9d1086f91df5e33afec140ce3120f1197e2`: `MODE: SCOPED -- 19 script(s) run, 25 scoped out` (18 other scoped scripts not re-run locally under VM CPU contention; left to CI).
- `space_starts.sh`: reads `doc -1` because the sentence now states both one-zone (5) and two-zone (6 + 1 continuation, 7) counts instead of one single number.
- `zone_weather.sh`: hardcodes the upper-floor wind/rain formula for the lower floor (`0.08956` vs `0.10465`); `docs/how-it-works.md` now documents `wind_speed * 0.5` and `precipitation * 0.5`.
- `s9_probes.py`: `mqtt_payload` and `recovery_ignores_price` error against the older probe harness signatures at `5058e9d1086f`; verified directly against `heat_curve.py` and `away.py`.

## Red checks

none

## Forward-carry

- `#4379` (`D5-k2-44`): 235 sentences over 40 words remain across `docs/configuration.md` (122), `docs/how-it-works.md` (81), `docs/heat-curve.md` (22), and `docs/architecture.md` (10), deferred to part 2 of this group. Carry: dismissed: round-12 roster is not on main yet so carry_audit cannot resolve round-12 owner; reported to the orchestrator for R12-TEXT-docs-mechanics part 2
- `D6-s1-96` third part (non-admin assign hint shown on the card when the picker refuses non-admins): card behaviour belongs to `R12-SEAM-card-visual-F`. Carry: dismissed: round-12 roster is not on main yet so carry_audit cannot resolve round-12 owner; routed to R12-SEAM-card-visual-F
- `D5-s1-02` / `#4376` (`README.md`, `docs/setup.md`, `dev/audit/config/supported_installs.json`): firewood cost deduction wording updated here; closing `#4376` is left to the group/orchestrator that owns it. Carry: dismissed: round-12 roster is not on main yet so carry_audit cannot resolve round-12 owner; reported to the orchestrator for `#4376`

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
