Design review: approve c71b3447206dcd6bce2649fb0b8984a9b2893a06

Round 3 of at most 3. I read design.md at c71b3447 from a detached worktree. I read the code at base 5c7dbfa9 and the config-flow shape at #4271's head b783d212, as the orchestrator decision of 2026-12-13 directs. Steps 1-6 run. I reran nothing, because there is no code. The vacuous probe was not run: the design ref has no code head.

## Round-2 point (1), answered

- `after` edge: named (design.md:13-16, :244). It matches the orchestrator decision of 2026-12-13 quoted in this seat's overlay: "this group goes after R11-AI-SETUP-ASSISTANT; the roster edge is applied ... its fixer starts from main once #4271 merges."
- `_SAVES` row: at b783d212, config_flow.py:4066 is `"solar_pv": _registry_save,` and :4061 is the heat_curve `partial(_registry_save, check=lambda flow, submit, stored: ...(flow.hass, ...))` form the design copies (design.md:21-26). `_PageCheck` (config_flow.py:2027 at b783d212) takes `(flow, submit, stored)`. The check stays in the PV-forecast module, takes `hass` and imports nothing from config_flow.py. `async_step_solar_pv = _registry_step("solar_pv")` (:3913) is unchanged.
- P1 is dropped. `_registry_step` and heat_curve are left to #4271.
- config_flow.py is +3 on #4271's shape. `git diff 5c7dbfa9...b783d212 --stat` (three-dot) touches config_flow.py, mutation-ledger entries and structure_budgets.json only, so coordinator.py, pv.py, const.py and replay_doc.py read as on main. The note's claim holds.
- Payment (P2, P3):
  - P2 moves the step-0 meter overwrite, the baseline default and the summary out of `_pv_forecast` (coordinator.py:9525-9549 at the base) into a pure pv.py function. These are the PV model's rules.
  - P3: `_pv_production` is written at coordinator.py:3964, :9532 and :9537, and read only inside `_pv_forecast` (:9538, :9540, :9547-9548). Outside custom_components it appears only in doc_claims.py:5163's regex. No diagnostics, sensor or www reader exists. Making it a local deletes a redundant attribute.
  - The note books `Architecture score: dS +0.0196 IMPROVES` for both.

## Owner ruling 2026-12-13 ("it can only go somewhere else if architecturally sound")

- Nothing leaves config_flow.py or const.py. The save check is new code, and it is placed in its owner, the PV-forecast module, which owns the attribute contract. The key and its `INPUT_MAX_AGE_MINUTES` entry stay in const.py (:327 table; the per-key additions sit at :1825, beside `CONF_PV_PRODUCTION_ENTITY`'s 30 min).
- The `DEFAULT_PV_*` move is refused as made only to fit (design.md:50-52). That refusal is correct.
- The only move is P2, coordinator.py to pv.py: the concern's owner, dS reads no worse (+0.0196), and the PV rules sit with the PV model, which is sounder. P3 is a deletion, not a move.
- No budget raise is planned. The fallback (design.md:47-49) stops before pushing and lists P2, P3 and the const.py payments tried, each with its dS, under `decision: orchestrator (mandate)` for mandate 6893738184 (scope all). The overlay rules that correct.

## Checked and holding

- Seam (step 1): no new coordinator method. `_pv_forecast` stays the only caller. The irradiance path, solar gain and snow damping code are unchanged. The symbols the note cites resolve at the base: `log_held` (log_latch.py:28), `utc_step_starts` (drift.py:76), `POWER_UNIT_TO_KW` incl. `mW` (const.py:214-218), `ENERGY_UNIT_TO_KWH` (const.py:264), `ATTRIBUTE_SHAPES`/`clean_value`/`sanitise`/`mapped_entities` (replay_doc.py:318/234/370/498), `entry_config._entities` (:91), `entry_reader`/`InputReader` (inputs.py:1084/1101).
- Lazy reader: the guard_pins.py:6076-6083 stub host has `_pv_config`, `_pv_measured_production`, `_baseline_house_load` and `_opt_config`, and no `hass` or `_config`. With the zero-argument factory and keyword-optional grid parameters, it and `_inp_pv` (:5752-5758) run unchanged.
- Shape vs finding (step 2): every behaviour changed is the brief's requirement. P2 and P3 change no behaviour with the key unset, because `peak_kw <= 0` still returns zeros before the meter is read.
- Sibling sites (step 3): `forecast_production_kw`, `_pv_forecast`, `_pv_summary`, `_pv_production` and `surplus_kw(` all sit in coordinator.py and pv.py. The `"solar_pv"` rows at b783d212 are the page row (:1583), the fields (:1916-1921) and the `_SAVES` row (:4066), all covered. `doc_claims.py:5163` and the three `_pv_forecast` killed_by entries are re-pointed and re-earned (design.md:216-219). The D12 matrix (design.md:192-211) has a row for every cell the brief lists, plus snow, `peak_kw` 0, the meter with `peak_kw` 0 and the stub host. Battery and third-party provider are stated as no cell. The `objective.json` registration is owed, with an enumerate check.
- Evidence (step 4): every feature row's failing test fails today, because the key is not read. The null control is every golden byte-identical with no claim line, plus a new scenario that sets the key and is recorded under claim-files.md. The mutation targets include the factory-call mutant against guard_pins.py:6079 and the dropped `check=` against config_flow_steps.py. Translations: en, fi, sv, de, da, nb is the full shipped set.
- Sibling designs (step 5): open design refs touching pv.py, `_pv_forecast`, solar_pv or replay_doc.py:
  - R11-AI-SETUP-ASSISTANT (c2f7dd7b) marks `pv_system_efficiency` as a suggest row. It is sequenced before this group and does not touch the new row.
  - R11-OUTSIDE-SETTINGS-FIND (8896db90, approved) indexes `_OPTION_FIELDS` and picks up the new row through the registry.
  - R11-PRE-PRODUCT-READS and R11-SEAM-money hit only in passing (rolling grid; a replay_doc.py comment repoint). Neither claims this seam.
- Cost (step 6): 4 production modules edited, one new module, strings and six translations. That fits L.

## Decisions open

- None blocking. The ordering is settled by the orchestrator decision quoted above. The reporter's sensor shape is a question through the orchestrator, carried at design.md:258-259. If the answer fits no accepted spelling, the note is revised before the fixer builds the parser.

## Notes for the fixer (carried, not revise points)

- design.md:40-46: both dS figures read +0.0196, the second measured with a stub PV-forecast module. Re-run `tools/audit/archscore/` before and after on the real module and state its dS in the body. A worse reading is CLAUDE.md rule 2's stop, not a push. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR (item r3a)
- design.md:54-55: the merge of 5c7dbfa9+b783d212 reads `class_excess_loc` 3 over before this group's change. Re-measure from main after #4271 merges, and book this group's numbers as deltas from there. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR (item r3b)
- design.md:79-82: the new list key holds entity ids. Confirm diagnostics' `_without_private_ids` treats a tuple-valued `*_entities` key as it treats `room_temperature_entities`, and pin it in tests/replay.py or the diagnostics test. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR (item r3c)
- r2a, r2b, g1-g6 stay bound as the note lists (design.md:249-255). Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR
