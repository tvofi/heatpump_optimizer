# D4-k2-B (D4 step M2, config flow strings): non-findings and coverage

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree /home/user/wt. Every command
runs from /home/user/wt. Harnesses are in dev/audit/rounds/r12pre/D4-k2/B/:
`inventory.py` (every held check), `f3_range_bounds.py` (B1), `f4_help_anchors.py` (B2).
Counts only, so contention does not affect them (load1 0.06-0.20, thread_factor 0.99-1.00, swapins 0).

Inventory command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/B/inventory.py`

## Checks that held

| check | number (every catalogue: strings.json, da, de, en, fi, nb, sv) |
|---|---|
| F3 key existence: error/abort codes the package can deliver that appear in neither the config nor the options error/abort table | `E_error_keys_missing=0` in all 7, over `E_error_keys_enumerated=53` statically enumerated codes |
| F3 reverse: every key in config.error (28), options.error (69), config.abort (3) and options.abort (3) has a producer in the package | 0 orphans. The codes the AST enumerator did not reach (mapping-table producers: comfort_band, hybrid_source `_LAYOUT_REFUSALS`, assistant_flow `_ERROR_KEYS`/`TRANSPORT_ERROR_KEYS`, scenario_offer, `ERROR_STORED_VALUE_OUT_OF_RANGE`) were each confirmed by `grep -rlw <key> custom_components/heatpump_optimizer --include=*.py`. `already_configured` is Home Assistant's own `_abort_if_unique_id_configured` reason |
| F3 per-flow: codes raised by the config-flow class (and ConfigAssistantMixin) are in config.error | config-flow error sites at config_flow.py:2730-3363, plus assistant_flow.py:616-697 and scenario_offer's config step, deliver price_entity_required, tibber_token_required, invalid_tibber_token, cannot_connect, comfort_band.errors codes, min_power_above_max, dhw spec codes, dhw_min_too_close, prefill_device_unreadable, `_prefill_errors` codes, heat_curve_entity_in_use, scenario_*, assistant_bad_format/too_many/ai_task_*, stored_value_out_of_range. All are in config.error in all 7. See lead L1 for the one code that is not, which is unreachable |
| F3 content, wide rule: English error texts with no digit, no quoted example and no remediation verb | 14 of 69 distinct keys (tibber_token_required, price_entity_required, silent_mode_window_too_short, min_above_target, max_below_target, night_above_day, day_window_empty, comfort_outside_band, scenario_entity_not_price, cop_map_ragged, cop_map_axis_order, grid_fee_rules_negative, hybrid_needs_valve, pv_forecast_unreadable). Each one names its field or the relation to restore ("required when", "must each increase", "must be zero or above", "above the target temperature"). F3 fails only a text that names neither, so none of these fails. The texts that name a range but no bound are finding B1 |
| F3 numbers across languages: numbers in English error/abort texts that are missing from a translation | 0 in all 5 non-English catalogues (scratch probe over every leaf. Error/abort leaves: 0) |
| F4 presence: config/options fields (data keys, sections included) without a data_description | `F4_no_description=0` of `F4_fields=536` in all 7 |
| F4 tautology: a data_description equal to its own label | 0 in all 7 |
| Parity: leaves missing or extra against strings.json | `P_missing=0`, `P_extra_orphan=0` of `P_leaves=2095` in all 7 (en.json is byte-identical to strings.json) |
| Parity: {placeholder} multiset mismatches | `P_placeholder_mismatch=0` in all 7 |
| Untranslated values: non-English values byte-identical to English | da 9, de 5, fi 7, nb 8, sv 7. Every one is a proper name, a year range, a loan word or a cognate: Tibber, Open-Meteo, 1960–1980, 1980–2005, Göteborg Energi product name, "Legionella", "Tank", "Weekend" (da), "Auto". None is untranslated prose |
| menu_options: menu entries the code builds (`_MENU_NODES` menus with Back, config finish_setup, config building) without a label | `M_menu_label_missing=0` of `M_menu_entries=54` in all 7 |
| services.yaml: fields without a selector | `S_no_selector=0` of `S_fields=99` over `S_services=18` |
| services in the catalogues: service/field without name+description, orphan services/fields | `S_text_missing_or_orphan=0` in all 7 |
| icons.json services | `I_service_icon_missing=0`, `I_service_icon_orphan=0` (18/18) |
| icons.json entity translation keys against strings.json entity section | `I_entity_icon_missing=0`, `I_entity_icon_orphan=0` of `I_entity_keys=91` |
| exceptions: literal `translation_key=` beside `translation_domain=` without a message | `X_message_missing=0` of `X_literal_exception_keys=32` in all 7. The 6 f-string families (windows_*, simulate_plan_*, quiet_windows_overlap_*, comfort_band_*, manual_plan_*, system_identification_not_armed_*) each have their suffix set present in strings.json exceptions. Suffixes were checked by hand against dhw_schedule.DHWWindowError reasons, manual_plan.ManualPlanError reasons and sysid.ArmCause keys |
| help range vs selector range: a numeric range a field's help states that lies outside its NumberSelector min/max | 1 regex hit of 116 directly NumberSelector rows (heat_curve_persistent_min_dwell_minutes, "2 to 3 h" against a 15..360 min selector). A unit mismatch makes it a false positive (hours against minutes), so it is not a finding |

## Disproved or dropped leads

- **L1, not a finding: `partload_derate_above_limit` is absent from config.error.** It is produced by
  `config_flow:_partload_errors`, which `_prefill_errors` reaches from the config flow's
  `async_step_device_prefill` (config_flow.py:2900). Driven directly,
  `_prefill_errors({min:1,max:5}, {derate:0.9})` returns `{'base': 'partload_derate_above_limit'}`.
  In the config flow, though, no step stores `CONF_HEAT_PUMP_COP_PARTLOAD_DERATE`, the default is 0.0
  (const.py:1471), and `thermal_model.partload_derate_limit` is positive or infinite, so the branch cannot fire.
  The number would not move under a user-reachable perturbation, so it is dropped.
  Lead (outside these cells, owner D3/D11): the detector `tests/entities.py:_p6_arm_e` counts dict-literal
  codes only under the key `"base"` (tests/entities.py:5662-5666). A `{CONF_*: "<code>"}` return such as
  `_partload_errors`'s is not counted, so if that branch became reachable the P6 E check would stay green.
- Help in the room_source section for slot B restates the label in every language, English included
  (e.g. "Thermal-to-electrical multiplier for slot B"). Whether a text explains enough is a judgement,
  not a count, so this is not a separate finding. It is noted in the B2 fix.
- sv price_prior_enabled "13:00" against "kl. 13" and hybrid_two_tank "4-way" against a spelled-out word showed up
  in the raw numeric parity probe. Both are equivalent wording, and B2's harness normalises clock times.

## Coverage

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| F3 key existence (codes the package can deliver) | `inventory.py` E arm (AST) + grep of every table key | 53 enumerated codes + 103 table entries (28+69+3+3) | all | 0 |
| F3 content (range refusals) | `f3_range_bounds.py --list` | 28 cells | 28 | 0 |
| F3 content (all error texts, wide rule) | config.error ∪ options.error distinct keys | 69 keys x 7 catalogues | 69 x 7 | 0 |
| F4 data_description presence | `inventory.py` F4 arm | 536 fields x 7 catalogues = 3752 | 3752 | 0 |
| F4 help numeric parity | `f4_help_anchors.py --list` | 2680 cells (536 x 5) | 2680 | 0 |
| Translation parity (leaves, placeholders, identical) | `inventory.py` P arm | 2095 leaves x 7 catalogues | all | 0 |
| menu_options | `inventory.py` M arm | 54 entries x 7 | all | 0 |
| services.yaml + catalogue services | `inventory.py` S arm | 18 services, 99 fields x 7 | all | 0 |
| icons.json | `inventory.py` I arm | 18 services + 91 entity keys | all | 0 |
| exceptions | `inventory.py` X arm + 6 dynamic families | 32 literal keys + 6 families (38 suffixes) | all | 0 |

The entity translation-key universe is taken from the strings.json entity section (91 keys). A static
AST walk of the platform files did not resolve keys passed by constructor or description. Checking those
against the code's built entities by driving `async_setup_entry` was not done, so it is not_reached for
the code-to-strings direction. tests/entities.py P6 P already covers it.

Not done: rendering the config flow in a real Home Assistant frontend, because none exists locally
(D4.md "Limits"). Errors that carry placeholders are assumed to render with the flow's
description_placeholders, as the existing dhw_window_too_short text already does.

DX0 count: 0
