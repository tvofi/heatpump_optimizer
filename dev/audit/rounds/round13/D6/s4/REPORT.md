# D6-s4, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cells: `www/heatpump-optimizer-card.js` and `docs/ecl110.md`, steps M1 to M3.

## Method

Every unit the enumerator prints has a row in `LEDGER.tsv`. A claim's evidence is the deciding code, fetched by the command in its row, or a probe that drives production Python and the real card. `text_ledger.py check --plant` exits 0 (`check.log`).

Rows: 4146 units, 2826 claims: 2706 true, 120 false, 0 unverifiable.

## Finding D6-s4-01 (low)

heatpump-optimizer-card.js prints 110 sentences (18 keys in six languages, 2 more in German) in states production emits that refute them. `refuted_total.mjs` prints 110; with `--perturb` it prints 1.

| text key | why it is false | probe result |
|---|---|---|
| `health.learner_frozen_other` | also shown while the detector sees an open window and every input reads | `RESULT open_window_as_input=6` |
| `health.cop_reason_heat_metered` | also shown where heat is computed from a flow meter and two probes, with no heat meter | `RESULT heat_meter_named=6` |
| `health.cop_reason_no_heat_reading` | also shown on a flow-meter install that has no heat meter | `RESULT heat_meter_silent=6` |
| `health.cop_reason_draw_off_ask` | every experiment interval gets this code, also with the draw equal to the ask | `RESULT off_ask_on_ask=6` |
| `health.cop_reason_counter_rollover` | emitted for an upward jump; a counter that wraps is reported as reset | `RESULT jump_called_rollover=6` |
| `advisor.inbox_empty` | shown when the advice sources are silent; no code compares costs, and a plan pinned to the dearest hours gets it too | `RESULT refuted=6` |
| `setup.assistant_disclaimer` | with room thermometers the assistant may propose zones with day and night temperatures, and they are accepted | `RESULT comfort_proposed=6` |
| `savings.wood_note` | the note appears only on a month that states no saving | `RESULT wood_note=6` |
| `savings.hybrid_note` | the note appears only on a month that states no saving | `RESULT hybrid_note=6` |
| `receipt.covers` | the saving also subtracts the booked wood or second-source fuel cost | `RESULT covers_fuel=6` |
| `replay.no_meter` | also shown with a working power meter when the price was unknown | `RESULT no_meter_metered=6` |
| `boost.block_sub` | cooling continues where no supply switch is configured; the same row says so | `RESULT block_contradicted=6` |
| `boost.block_sub_nodhw` | as boost.block_sub, without hot water | `RESULT block_nodhw_contradicted=6` |
| `plan.history_unavailable` | also shown for 60 s after one refused request, with recorded rows loaded | `RESULT says_none_with_rows=6` |
| `whatif.cap_no_setpoint` | shown only when no setpoint is published; the cap is the constant 45 °C and stands in no relation to the setpoint | `RESULT cap_without_setpoint=6` |
| `score.part_machine` | a COP sensor with a power meter is graded without any heat reading | `RESULT graded_without_heat=1` |
| `score.reason_cop_unmeasurable` | a COP sensor beside the power meter also makes the heat pump graded | `RESULT graded_without_heat=1` |
| `whynow.explain_energy` | also pushes toward running at a positive price when the run uses surplus whose export would cost money | `RESULT energy_run_at_positive_price=6` |
| `setup.assistant_result` | the button reads "Anwenden"; the sentence says "Übernehmen" | `RESULT misnamed=2` |
| `setup.assistant_result_refused` | the button reads "Anwenden"; the sentence says "Übernehmen" | `RESULT misnamed=2` |

## Non-findings

- All card entity labels, settings-page names and menu paths equal the integration's own translations in six languages: 480 labels checked, 0 differ (`python3 dev/audit/rounds/round13/D6/s4/labels.py <strings.json>`)
- Every string key exists in all six languages; placeholders agree but for one unused-in-English {verdict} in Swedish, which the card supplies: 938 keys x 6; 1 placeholder difference (`python3 dev/audit/rounds/round13/D6/s4/labels.py <strings.json>`)
- The three links of docs/ecl110.md resolve to headings of docs/heat-curve.md, which names three ways: 3 of 3 anchors exist (`grep -n '^## ' docs/heat-curve.md`)
- "It only reads": the process card calls no service: 0 (`sed -n '23709,23832p' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | grep -c 'callOwn\|callService\|callWS'`)
- The hot-water band note "floored at the window minimum" holds: overlayDhwDisplay raises the lower edge to the window minimum: p.dhw_temp_lo = Math.max(p.dhw_temp_lo, W) (`sed -n '7966,7972p' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`)
- "Reloading" after assign, layout and schedule writes holds: each writes the entry options, whose listener reloads on a changed configuration: reload unless the configuration is unchanged (`sed -n '403,410p' custom_components/heatpump_optimizer/__init__.py`)
- The seven zone sentences state what their row holds (no production code publishes such rows yet, see leads): 42 checked, 0 wrong (`PYTHONPATH=tests/hastub PY=$HOME/venv-ci/bin/python3 node dev/audit/rounds/round13/D6/s4/inbox_zones.mjs`)
- In the other 15 control-name sentences per language the named button reads as the sentence says: 90 pairs, 2 misnamed (both in D6-s4-01) (`PYTHONPATH=tests/hastub PY=$HOME/venv-ci/bin/python3 node dev/audit/rounds/round13/D6/s4/control_names.mjs`)

## Leads

- custom_components/heatpump_optimizer/sensor.py `SpaceHeatingPlanSensor.extra_state_attributes`: The card reads a zones attribute of the plan sensor (group_id, verdict, call_share, target_c, min_c, heated, measured); no production code publishes it, so the zone rows of the Health and Setup views have no data.
- custom_components/heatpump_optimizer/heat_energy.py `HeatEnergyMeter._close`: The counter delta is a plain subtraction: a counter that wraps is refused as counter_reset and only an upward jump as counter_rollover.
- custom_components/heatpump_optimizer/assistant.py `with_zones / _validate_zones`: The prompt forbids proposing comfort temperatures, yet the zones item invites and accepts day_c and night_c.
- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js `STRINGS nb/da process.part.*`: Wording: the Process view calls the buffer tank Akkumulatortank (nb) and Akkumuleringstank (da) and the mixing valve Shuntventil (da); the Setup view says Buffertank and Blandeventil.

## Unfinished

- D6.M2: True rows rest on the deciding line of code read at the baseline, fetched by command; they were not each run. Translated true rows were compared with the English text by reading: long texts by the seat, short ones by helpers. The card ran on the DOM stub, not in a browser.

## Harnesses

- `dev/audit/rounds/round13/D6/s4/refuted_total.mjs`
- `dev/audit/rounds/round13/D6/s4/card_facts.mjs`
- `dev/audit/rounds/round13/D6/s4/health_texts.mjs`
- `dev/audit/rounds/round13/D6/s4/health_codes.py`
- `dev/audit/rounds/round13/D6/s4/money_texts.mjs`
- `dev/audit/rounds/round13/D6/s4/money_codes.py`
- `dev/audit/rounds/round13/D6/s4/why_texts.mjs`
- `dev/audit/rounds/round13/D6/s4/why_codes.py`
- `dev/audit/rounds/round13/D6/s4/history_note.mjs`
- `dev/audit/rounds/round13/D6/s4/inbox_zones.mjs`
- `dev/audit/rounds/round13/D6/s4/control_names.mjs`
- `dev/audit/rounds/round13/D6/s4/cop_grade.py`
- `dev/audit/rounds/round13/D6/s4/labels.py`
- `dev/audit/rounds/round13/D6/s4/dump_strings.mjs`
- `dev/audit/rounds/round13/D6/s4/build_ledger.py`

## Exposure

Read docs/ecl110.md and the headings of docs/heat-curve.md. The task text listed the known open D6 findings. Two helper searches printed file names under dev/audit/rounds/; no content of an earlier round was read.
