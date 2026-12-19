# A05 (D5-s4) summary: custom_components/heatpump_optimizer/ learner_progress..pv_forecast

units=794 rowed=794 (29 files). `text_ledger.py check --dim D5 --plant`: units=794 rows=794 claims=794
unrowed=0 orphan=0 malformed=0, plant_refused=1 (the per-seat null control).

## Verdict counts
true=767, false=15, stale=3, unverifiable=9 (all rows kind `claim`).

## Findings: 9 (all low, hygiene, one per file), in $OUT/A05/findings.jsonl
- A05-1 process_worker.py C1: the docstring says "One-shot interpreter", but one worker answered 3 of 3 jobs (it is persistent).
- A05-2 prefill_offer.py C1: the docstring says the generated rows print "six and two tabled roles"; measure_prefill_corpus.py prints 8,2.
- A05-3 narrative.py C1: the comment says "These two carry no energy"; build() keeps 8 codes at 0 kWh.
- A05-4 legionella.py C1: the docstring says "three repair notices" and "one coordinator fact through a callable"; the module raises 9 issue keys and takes 2 callables.
- A05-5 open_meteo.py C2: SolarDiagnostics names `OpenMeteoClient` (the class is OpenMeteoSolar) and says the module loads "with const.py alone" (it does not: it needs drift and replay_doc).
- A05-6 payload.py C1: the waiting_for comment lists colder|darker|sunnier|boost. The code returns 3 values not on that list (boost_space, ventilation, <problem>:<key>) and never returns "boost".
- A05-7 pump_mode.py C2: the docstring disputes a comment in `_commanded_power` that no longer exists (found=0).
- A05-8 pump_signals.py C1: the mode_source comment names 3 of the 5 values read() returns.
- A05-9 learning_freeze.py C1: the docstring says "nine reasons"; `_shared` returns 12 codes from 7 branches. The tail comments also leave out frost_hold.

Every harness moved under its perturbation, and each has a null control that reads clean (both readings are quoted in the finding).

## Other false/stale/unverifiable rows (ledger only, not filed)
- learner_progress `pauses` docstring: it claims to be "the census of every reason", but it leaves out away, hybrid_*, room_source*, unplanned_charge, supply_held, frost_hold, pump_offline and pump_cooling. Its behaviour (these keep counting) holds.
- legionella `ceiling_notice` comment: it says "pair" for a 3-tuple.
- open_meteo: the `forecast_days` comment says "Two days" next to the value "3".
- payload: `DisinfectView.view` does not exist (it is DisinfectionSwitch.view). The IDLE_REASONS comment leaves out REASON_BLOCK.
- pump_mode: the `key` comment talks of a "future writer". Writers exist, and they send the option label, not the key.
- presets: the upper_area_ratio comment says "single-storey leaves this at 0", but the default and the config fallback are 0.5.
- Unverifiable: external API or hardware facts (Open-Meteo labelling, Tuya dp numbers, GCHV registers, the external gen_gchv_package.py, the Nord Pool 13:00 publication time, the reference integration's cloud/MQTT behaviour).

## Non-findings (checked, held)
- ledger.month_hours: 743.0 for March 2026 and 745.0 for October 2026 (Europe/Stockholm); pro_rata_factor(1 Feb) = 28.0. Run with PYTHONPATH=tests/hastub, importing ledger.
- presets _GRADE_SLOPE comment: 100/(1+1.5**1.5) = 35.25, inside 30-40. The radiator figures 0.002*25 = 50 W/m² and 3/0.05 = 60 K hold. Timber slab over crawlspace derives the same slow mass (0.010) as crawlspace.
- name_match THRESHOLD/MARGIN: measure_prefill_corpus.py prints "the grid picks threshold 0.60 at margin 0.08; the module ships 0.60 / 0.08", with 0 wrong out of 20. QUALIFYING_MINIMUM=1 equals the smallest hand fallback.
- pump_signals "functions_cc_over_25 sits at zero headroom": tests/structure.py prints `ok functions_cc_over_25 6 <= 6`.
- log_latch "48 a day": DEFAULT_OPTIMIZATION_INTERVAL = 30 min. manual_plan "up to 20 hours": MANUAL_PLAN_WINDOW_HOURS = 20.
- open_meteo `_point` "about half a kilometre": MAX_COORDINATE_DECIMALS = 2, so the error is at most 0.005° ≈ 0.55 km. The 1400 ceiling is 39 above 1361.
- power_guard "external_heat's 2/2": confirm_samples = 2 and release_samples = 2 in external_heat.py.
- price_tiles STEADY_REFRESH_HOURS=6 gives 4 samples a day, as stated.
- mech.py: every backticked identifier or path in the 794 units resolves at the baseline except 3: OpenMeteoClient, DisinfectView, and the external tools/gen_gchv_package.py.
- modbus/name_match/mixing_valve/ledger/manual_plan/presets/prefill_offer "free of Home Assistant imports": grep finds no homeassistant import in any of them.

## C3-C5 (text measurements, not filed)
- mech.py flags 49 units with a sentence over 40 words. The splitter joins bullets and parentheticals, so many are artefacts; no per-file C5 finding was filed. The heaviest are pump_signals.py#0d022ae212 (115 words), price_tiles module docstring (8 sentences) and off_restore module docstring (5 sentences).
- History-dominant units are C4 candidates, judged true in content and not filed: ledger REFERENCE_BASIS, payload REASON_SCHEDULED, narrative TEMPLATES block, legionella module docstring (second paragraph), mixing_valve flow_setpoint's "The old model ..." paragraph.

## Leads (outside my cells)
- coordinator.py:3560 (`_tail_freeze` docstring) names the reason ``supply_hold``, but supply_hold.FREEZE_HELD = "supply_held". Owner: the coordinator comment seat.

## Coverage and gaps
- Examined: 794/794. not_reached: none.
- Honest caveat: the 767 `true` rows rest on reading each unit against the code it sits on, plus mech.py identifier and path resolution. They do not each have their own executed behaviour check. Executed checks cover the 9 findings and the non-findings above.
- for D6: no docs read, so no notes.
- Exposure: comments cite earlier ids (e.g. D1-s2-54, D14-s3-01, D16-s3-04, R10-*, R11-*). I read them as context only.
- DX0: one line written to $OUT/A05/DX0.txt.
