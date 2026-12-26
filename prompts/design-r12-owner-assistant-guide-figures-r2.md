## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=design-r12-owner-assistant-guide-figures model=pro
- Role/Topic: `fixer` / `design-r12-owner-assistant-guide-figures`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `4bf475e28aca9f9ab5b44169f2ce5fde7a71617b`
- Expected return ref(s): `refs/heads/handoff/design-r12-owner-assistant-guide-figures`, `refs/heads/handoff-body/design-r12-owner-assistant-guide-figures`

---

# Design Revision r2: `R12-OWNER-ASSISTANT-GUIDE-FIGURES`

Starting design ref: `refs/heads/design/r12-owner-assistant-guide-figures` (`4bf475e28aca9f9ab5b44169f2ce5fde7a71617b`)
Body ref: `refs/heads/handoff-body/design-r12-owner-assistant-guide-figures` (`9f618ae9b068096b39fdd37665e5546ea07a7cfa`)
Revise verdict: `refs/heads/design-verdict/r12-owner-assistant-guide-figures` (`358ab961`, `Design review: revise 4bf475e28aca9f9ab5b44169f2ce5fde7a71617b architecture-unsound`)
Base: `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`, `v11.3.1`), approved Part 1 `refs/heads/design/r12-owner-assistant-guide` (`697059b1e85de4443816475bd2e49aaa11990607`), Part 1a `refs/heads/handoff/r12-owner-assistant-guide-1a` (`8bc3ccc0dd890ca77448a4701cfa52f45a581b35`).

Read the full `verdict.md` on `refs/heads/design-verdict/r12-owner-assistant-guide-figures` (`358ab961`) and address ALL 5 revise points plus every note:
1. Pin `suggested_figures` to the exact `coordinator.data` schema (reading both ends from `data["pump_max_power"]`, a `SolveBand` dict; no invented `pump_min_power` key or mismatched `ModelStatusSensor` rows), add `setup_history.py` to the change set and hot files, and define the `Evidence` / `live_rows` handoff without bypassing `setup_history.py`.
2. Route take-over writes through the same cross-field `config_flow.py` validation (`_power_errors`, `_partload_errors`, `_silent_floor_errors`), clamp rounded values to widget ranges (`RANGE_HOUSE_HEAT_LOSS = (0.01, 1.0)`, `1-20 kW`, `0-10 kW`, `40-85 °C`), and set `building_preset_enabled = False` when taking over `house_heat_loss_coefficient`.
3. State explicitly that `heat_pump_max_outlet_temp` compares after `1 °C` rounding against `setup_check.SENSORS_DIFFER_K` (`1.0 °C`, matching `outlet_limit`), NOT `draw_range.AGREE_TOLERANCE`, and define behavior when `entered is None`.
4. Guard downward `heat_pump_max_power` take-over from `draw_range.learned_max_kw` so transient mild-weather caps cannot become permanent `entry.options` edits (either refuse downward offers or guard on recorded cold-weather outdoor temperature and verify winter no-setup-worse against `immersion_level_kw`).
5. Close every `class-open` gap in `design.md:17,58-71`:
   - (a) non-flow-set-point installs (`takes_ceiling` / `observe_ceiling`) — state downward offers are off there on rows `58,60,62,71`;
   - (b) exact `cop_observability` predicate excluding `COP_NO_ELECTRIC` (when heat metered without power sensor, fixing row `67` contradiction), `COP_ESTIMATED`, and `COP_SENSOR_ESTIMATE`;
   - (c) add missing D12 rows (`heat_pump_backup_heater_entity`/`heat_pump_dhw_booster_entity`, `heat_pump_defrost_entity`, `room_source_a/b`/`external_heat_entity`, `silent_mode`, `heat_pump_cop_partload_derate > 0`, `building_preset_enabled=True`, `heat_pump_max_outlet_temp=None`, `heat_pump_min_power=0`, `heat_pump_cop_map`/`flow_curve_cop_enabled`, `pump_duty_mode`, `mixing_valve_mode`, `operation_mode`, units/6 languages) and state intent on row `61` when `min_reason == "cycled"`.
6. Also incorporate the verdict's notes & routed decisions explicitly:
   - Specify HA `OptionsFlow` menu entries (confirm step) or boolean toggles instead of inline buttons inside `description_placeholders`, claim `tests/golden/config_flow.json` if schema changes, and list light/dark desktop/mobile previews + 6-language strings.
   - Cite Part 1 section 7 keeping Part 3 (`comfort_weight`) open behind its two gates (Part 2 settles ruling #3 only).
   - State the `0.35x` renovated house `n=200` convergence error (`+18.2 %` at `0.3 kW`, `+27.9 %` at `0.7 kW` gains) clearly under rule 2 as an owner decision point.
   - Extend the evidence plan with all 5 failing-test groups (a)–(e) listed in `verdict.md`.
   - Note Part 1a/1b/1c and `R12-OWNER-LEARNED-EDITS` ordering (`strings.json`/`translations/*.json` overlap with `design/r12-config-flow-input`).

Rules:
- Design note ONLY (zero production code on the design ref).
- Scan all pushed files for any absolute home directory path or local username (0 hits).
- Push revised design to `refs/heads/design/r12-owner-assistant-guide-figures` and body (with new 40-char head SHA) to `refs/heads/handoff-body/design-r12-owner-assistant-guide-figures`.
