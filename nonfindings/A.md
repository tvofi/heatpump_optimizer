# D4-k2 seat A (M2, config flow) — non-findings and coverage

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree /home/user/wt, all commands from
the repository root with `PYTHONPATH=tests/hastub`. Harnesses under
`dev/audit/rounds/r12pre/D4-k2/A/` (shared driver `_drive.py`, not a harness).
No production or test file was edited; every perturbation is in memory
(`mock.patch.object` / loaded-JSON edits). `git status --short` shows only `?? dev/audit/rounds/r12pre/`.

## Coverage

| field | value |
|---|---|
| enumerator | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/pages.py --list` (every `async_step_*` of `HeatPumpOptimizerConfigFlow` and `HeatPumpOptimizerOptionsFlow`) |
| universe | 61 (21 config-flow steps, 40 options-flow steps) |
| examined | 61 (`pages.py`: `RESULT examined=61`, `not_reached=0`): 48 render a form, 13 a menu; 410 fields in all (options pages at the larger of the plain and seeded render) |
| not_reached | 0 steps. Partial within reached steps: (a) `assistant_setup`, `assistant_setup_ai_task`, options `assistant` render (1 field each) but their submit path needs a pasted AI reply / an AI Task entity, so the BFS in `shortest_path.py` skips them and `error_keys.py` reaches only `assistant_bad_format` / `assistant_no_source`; (b) the second submit of `device_prefill` / `modbus_prefill` (the preview form) needs a device in the registry that resolves, which FakeHass has none of: only the first form and `prefill_device_unreadable` path were driven; (c) no real Home Assistant frontend: rendering is inferred from schema and strings (D4.md Limits). |
| redispatched | none handed to this seat |
| cells | `config_flow.py` (all 61 steps above), `quick_setup.py` (driven through config `quick_setup` and options `quick_setup`, 13/14 fields), `prefill_offer.py` (pure logic, no fields; its UI consequence is the `device_prefill` page, driven) |

Fields per page (from `pages.py`): config user 6, user_sensors 14, quick_setup 13, device_prefill 1, temperature 7,
building_describe 6, building_extras 3, thermal 10, zones 12, dhw 12, weather_sensitivity 2, scenario_savings 8,
reauth_confirm 1, reconfigure->user 5, assistant_setup 1, assistant_setup_ai_task 1, setup_overview 0;
options comfort 20, away 5, rooms 3, hot_water 19, hot_water_tank 15, hot_water_pumps 3, tuning 11, grid 10,
grid_fees 7, grid_connection 8, solar_pv 8, scenario_savings 9, building 42 (seeded), building_preset 12,
heat_curve 12, thermal_model 13, thermal_model_zones 10, entities 18, entities_metering 24, entities_pump 19,
learning 7, learning_features 10, quick_setup 14, modbus_prefill 4, factory_reset 2, find_setting 1,
assistant 1, all_settings 0, setup_overview 0; 13 menus (init/back 7 options, submenus 3-6 each).

## Checks that held

1. **Every error key raised exists in its flow's table in strings.json and all 6 translations (F3 first half).**
   `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/error_keys.py` → `submits=1631`,
   `distinct_codes=43`, `missing=0`. Control: `--perturb-drop-string too_many_rooms` → `missing=1`.
2. **Every field on every page has a label and a data_description in strings.json and in every translation (F4).**
   `pages.py` → `f4_missing=0` over 410 fields x 7 catalogues. Control: `--perturb-drop-description price_vat` → `f4_missing=1`.
3. **Wrong physical kind typed into each numeric option is refused.**
   `PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/wrong_kind.py` over 138 NumberSelectors on
   every numeric page: above_max 138/138 and below_min 138/138 refused by the page schema (the tests/hastub
   NumberSelector enforces min/max as HA does); x1000 (W typed into a kW field) 134/138 refused, the 4
   accepted are compressor_replacement_cost 1000 SEK and scenario_currency_factor 1000 (in range by design)
   and thermal_model_zones upper/lower_floor_heat_loss, whose page default is unset so the probe is
   min x 1000 = 1.0 (harness artefact); degF into a degC field 31/32 refused (the accepted one is
   ecl110_displace_min -4, a legal offset); negative 136/138 refused (the 2 accepted are signed offsets:
   scenario_offset, ecl110_displace_min). x0.001 accepted 44: small in-range values; there is no W field,
   so kW-into-W cannot occur. No numeric option accepts a wrong-kind value that is outside its meaning.
4. **Cross-field pairs other than the compressor frequency range are validated with an error key.**
   `inverted_pairs.py` → `caught=13` of `pairs=14` (comfort band, night/day x3 schedules, day start/end x3,
   heat-pump min/max power x3 pages). night 22 / day 20 inside the band returns `night_above_day` on
   config temperature and the three options schedules (scratchpad check).
5. **Required fields on the shortest path are defaulted or pickers, except the one in A6.** `shortest_path.py`:
   name has a default, weather_entity is a picker; 4 pages to create_entry; 38 branches explored.
   `pages.py`'s `required_free_no_default=2` are `reauth` and `reauth_confirm` (tibber_token, the page's only
   purpose; off the setup path).
6. **Units on dimensioned number fields.** 49 number fields carry no unit (`pages.py numbers_without_unit=49`);
   apart from the 4 money fields in A1 they are dimensionless (COP, weights, fractions, factors, multipliers,
   QoS, phase count, rated starts) or hour-of-day sliders labelled "Day starts at" (0-23, step 1). Not a finding.
7. **Selector ranges sensible.** Every slider has both bounds (stub refuses otherwise); day_start 0-23 /
   day_end 1-24; heat-pump min 0-10 kW / max 1-20 kW; ecl110 displace ranges are disjoint (-30..0, 0..30) so
   they cannot invert.
8. **dhw_idle_min_temperature above dhw_min_temperature is saved without an error** (55 vs 40, both pages),
   but `dhw_planner.py:905` clamps the idle floor to `min(..., dhw_min_temp)`, so the plan is unaffected.
   Not a finding (no consequence to measure).
9. **Wizard pages other than zones and dhw keep options groups contiguous** (`wizard_grouping.py`: 0 splits on 8 of 10 pages).

## Leads (outside the criterion statements; no harness)

- config `quick_setup` defaults "DHW tank" to yes (`quick_setup.SHIPPED_ANSWERS`), while the full wizard's
  `dhw` page answers an untouched submit "no" (`config_flow.py:async_step_dhw`, suggested False): the same
  question has two shipped answers depending on the path (owner: config_flow.py / quick_setup.py).
- The "Quick setup (recommended)" path is 7 pages to the entry and always shows `device_prefill` and the
  `finish_setup` menu a second time, against 4 for "Finish setup now" (`shortest_path.py` printed paths).
- `device_prefill`'s DeviceSelector has no filter (config None), so it lists every device, not only the ones
  `prefill_offer.offered` qualified.

## Exposure

Read only `CLAUDE.md`, COMMON.md, D4.md, D4-criteria.md, dev/audit/README.md, the three cells, helper modules
they call (comfort_band, freq_control, currency, quiet_windows, dhw_planner, dhw_schedule), strings.json and
translations, tests/entities.py / tests/golden.py flow drivers and tests/golden/config_flow.json. No GitHub, no docs/.
