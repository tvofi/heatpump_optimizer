# D5-s7, round 13: tests/features.py

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Cell: `tests/features.py` (105,150 lines), steps M1 to M4.

## The export is not the baseline

Five production files of the export differ from the baseline commit, one behavioural edit each (see Leads). `tests/features.py` is identical. The suite was therefore run on a `git archive` of the commit. The other harnesses ran in the export; none of their checks reads the five edited lines.

## Method

1. `suite_trace.py` runs the suite once and records each check, its outcome and the lines reached.
2. `battery.py` resolves names and paths and measures sentence length for every comment unit.
3. Forty helpers read the whole file beside the code and returned candidate contradictions. The seat judged each candidate and dropped those the code did not contradict.
4. `truths.py` executes one check per surviving candidate.
5. `ledger.py` rows every unit: `LEDGER_M4.tsv` and `LEDGER_M3.tsv`.

To repeat: run 1 to 3 with `--out DIR` (the suite into `DIR/suite`), then `ledger.py --in DIR`.

## Findings

### D5-s7-01 (low, hygiene): tests/features.py: 63 comment and docstring units contradict the code (C1, C2)

63 of the 4452 comment and docstring units of tests/features.py state a count, constant, name, location, direction or return value the code they sit on or name does not have.

Code moved or changed and its comment did not: functions renamed (_simulate_step_two_zone, _substeps_and_loss), early_cutoff.py line numbers, counts of handlers and keys, docstrings listing other return values.

Corrected phrases: 0. Null control: 0 of 8.

| line | phrase | what the code says |
|---|---|---|
| 2132 | returns ([buffer level per cycle], [dhw level], [observation]) | stated 3, code 4 |
| 2140 | only under a throttling valve | buffer_modelled(two-zone, no valve) is True |
| 4264 | The plan-side charge is `peak_cost` | _grid_terms calls peak_cost_smooth and peak_cost_batch only |
| 7491 | named. `_substeps_and_loss` subdivides | _substeps_and_loss defined in production: False |
| 9301 | The finite sibling control is 0. | the finite row's wanted value is 12.0 |
| 12879 | capped (`single_valve_rates` | single_valve_rates defined in production: False |
| 13782 | from the flow curve `_simulate_step_two_zone` | _simulate_step_two_zone defined in production: False |
| 13819 | building physics (`_simulate_step_two_zone` | _simulate_step_two_zone defined in production: False |
| 14195 | a monotone one. `_substeps_and_loss` | _substeps_and_loss defined in production: False |
| 14195 | the 6 kW shipped ceiling | stated 6.0, code 5.0 |
| 14913 | (before, after, entry, hass, old coordinator) | stated 5, code 4 |
| 15493 | services.yaml has promised "wider temperature swings | 'swing' absent from services.yaml |
| 16834 | `_substeps_and_loss` == 1 at every volume | _substeps_and_loss defined in production: False |
| 16839 | Positive means the model delivered heat the stores were not credited with | returns stored minus net heat in: that case is negative |
| 16973 | both paths share `_substeps_and_loss` | _substeps_and_loss defined in production: False |
| 18332 | never raised to today's own maximum | the docstring it cites says it is raised when `when` is passed |
| 18668 | a day's worth of steps apart | stated 96, code 48 |
| 18970 | one quarter at 34x its mean | stated 34.0, code 3.9 |
| 20171 | on the default 300 L tank | stated 300.0, code 200.0 |
| 24062 | at MAX_DOWN_PER_WEEK allow -6.0 K | stated 6.0, code 15.0 |
| 24191 | the replay both learners share is a module-level helper | a method of ThermalLearning |
| 27785 | like the 13 validation sites | stated 13, code 28 |
| 28389 | (eleven handle_* plus | stated 11, code 14 |
| 31275 | the five methods raising | stated 5, code 6 |
| 33890 | needs a sentence in both languages | stated 2, code 6 |
| 33985 | unbounded above as that coefficient falls | the check two lines on asserts the raw cap equals buffer_max_temp |
| 34019 | the schema minimum (0.01 kW/°C | stated 0.01, code 0.02 |
| 38559 | this helper is the 3825-3920 span | stated 3825, code 799 |
| 38653 | already returns these fourteen keys | stated 14, code 13 |
| 40477 | `self._dhw_temperature or self._current_state.dhw_temperature` | no such fallback in coordinator.py |
| 42229 | already coerce with _as_float | coordinator coerces with finite_float |
| 46579 | consecutive fallbacks on the same hass | the cap counts fallbacks for the same config entry |
| 50102 | Its snapshots carry no wood keys | snapshot keys ['baseline_kw', 'power', 'wood_heated'] |
| 52460 | around `datetime.fromisoformat` in `_async_learn_price_shape` | stated 2, code 0 |
| 58090 | and `_wind_speed_scale` are | coordinator defines _wind_speed_scale_of |
| 59949 | reads as a float or as 0 (no price known) | _current_spot_price ends `else None` |
| 62232 | and the unit families keep them out | a W sensor is of the capacity role's own family; the name keeps it out |
| 67665 | (issue target, the value the confirmed Fix writes) | returns the list of values written, no issue target |
| 69212 | the store's scrub passes them | {'c': {'4': [3.1, 1e+20]}} -> {'c': {'4': [3.1, None]}} |
| 74246 | (room_temp is in _R9P5_MEASURED | _R9P5_MEASURED holds ['drift'] |
| 78644 | an ewma it never sets | _cf_depart sets ratio_ewma 1.3 with ask 2.0, draw 2.6 |
| 81399 | ``space``/``dhw`` split the same energy as ``spot`` | space+dhw 105.0 kWh, spot 100.0 kWh |
| 83494 | `_single_zone_rates` puts `thermal_power` | _single_zone_rates defined in production: False |
| 83750 | so neither of those two predictions moves within one replay | the check under it requires the lower floor to move |
| 84294 | # 201 release: | release is lines 239-243, cited 201 |
| 84306 | # 215 disinfection hold: | _exempt is lines 246-260, cited 215 |
| 84328 | # 266 MIN_OFF boundary: | _cycle_guard is lines 303-318, cited 266 |
| 84343 | # 275 two-zone cold lower floor: | _other_zone_cold is lines 321-328, cited 275 |
| 84357 | # 275 CMP_BOUND: _other_zone_cold | _other_zone_cold is lines 321-328, cited 275 |
| 84369 | # 284 _reading: | _reading is lines 331-335, cited 284 |
| 84391 | bails in arm() (line 164) | line 164: on_unload: Callable[[Callable[[], None]], Any], |
| 84410 | # 264 CMP_BOUND, the MIN_ON bound | _cycle_guard is lines 303-318, cited 264 |
| 87605 | Tank temperatures after two clamped 5 kW steps | the first value returned is the plan's draw, kW |
| 87630 | Tank temperature where the minimum-cost LP must reach 58 C | the first value returned is the plan's draw, kW |
| 87766 | its first block, and the derated tank's temperature at the floor step | returns the whole plan and every temperature |
| 91078 | A step boundary Heating -> DHW under the hold | the plan driven is "ds--", hot water then heating |
| 93616 | one that can probe, top unlearned, arms the probe first | kind fit |
| 96197 | its window holding ``samples`` | `samples` is never read |
| 98202 | The candidate pass is not for a combi store | the pass runs on a combi store; the check asserts it |
| 100121 | 40 minutes into the second on phase | stated 2, code 1 |
| 103028 | on both solve paths; and a reference | the check asserts the DHW starts lack it |
| 103812 | (range 20-70, default 55 ceiling) | the fixture's max is 60 |
| 104062 | The nine shared reasons in today's order | stated 9, code 7 |
| 104970 | (store._unflag_numbers) | _unflag_numbers defined in production: False |

### D5-s7-02 (low, hygiene): tests/features.py: 16 check labels or messages state what the check or the code contradicts

16 R.check labels, messages or section titles of tests/features.py state a value or behaviour that the condition beside them or the production code contradicts.

A passing check prints its label as the fact it proved, so a false label reads as verified; two (38310, 38374) compare one call with itself, since _baseline_dhw_economics takes no wood argument.

Corrected phrases: 0. Null control: 0 of 8.

| line | phrase | what the code says |
|---|---|---|
| 4577 | averages into two half-windows of 4 | shifted fold 8.0, unshifted 4.0 |
| 29401 | thermal_model.py:1548 charges the tank | line 1548: cop_sees_dhw=bool(cfg.get(const.CONF_COP_SEES_DHW, heat_sees_dhw)) if cop_entity |
| 34002 | bounded at the schema's minimum transfer | stated 0.01, code 0.02 |
| 38310 | the refill coil ignores a wood-tank temperature | the function takes no wood argument; both arms are one call |
| 38374 | no refill coil: a known wood tank moves nothing | the function takes no wood argument; both arms are one call |
| 38651 | DhwPlan — 14-key return | stated 14, code 13 |
| 38678 | frozen dataclass of the 14 returned keys | stated 14, code 13 |
| 53295 | (learner_gates.py: every other learner | no learner_gates.py |
| 53463 | the seven rejecting arms below | stated 7, code 6 |
| 53794 | house learner splits the same test into two branches | one combined condition |
| 54678 | the four refusals below each assert an EMPTY day book | stated 4, code 1 |
| 57640 | the sensor publishes this as its `last_reset` | no last_reset in production |
| 61240 | Both bounds are read off the FIRST timestamp | the lower bound compares with now |
| 81224 | beside a CUSUM part-way to its alarm | the payload's CUSUM is tripped |
| 91551 | translated in every shipped language | stated 3, code 6 |
| 104003 | records the 54 degC floor | the condition asserts a 59.0 degC floor |

## Coverage

| step | universe | examined | evidence |
|---|---|---|---|
| D5.M1 | 0 | 0 | The cell is tests/features.py; the enumerator prints nothing for it (exit 0). Every handed-over item concerns documents other seats hold. |
| D5.M2 | 0 | 0 | As D5.M1: no document, heading or link row in the cell. |
| D5.M3 | 9238 | 9238 | The cell holds no document, so the universe is its string units. LEDGER_M3.tsv rows all: check labels and messages against the executed suite, the rest no-claim. rows=9238 unrowed=0. Handed-over items name documents or docstrings of files outside the cell. |
| D5.M4 | 4452 | 4452 | LEDGER_M4.tsv: true=3862 false=66 unverifiable=73 no-claim=451. Each unit was read beside its code by a helper, its names and paths resolved and its sentences measured by battery.py. 'true' adds that the next check in its code ran and passed; it does not prove every clause. Known open D5-s7-01 met (C5, three dead names). |

## Non-findings

- The suite passes at the baseline commit, but for one check that needs a .git the archive copy lacks (line 43316): `checks_run=6435 checks_failed=1`
- known open D5-s7-01 still reproduces: _seed_store (2109, 2240) and q_slab_to_lower (29551) name nothing, and sentences run over 40 words: `3 dead names; c5_units=483 of 4452; with --split 199`
- Check labels and messages: every other string inside a check belongs to one that ran and passed: `true=8079 false=16 unverifiable=1 no-claim=1142`
- Seven old method names (_learn_measured_cop, _fold_internal_gains, _track_curve_comfort, _async_load_thermal_learning, _close_fabric_interval, _reanchor_heat_loss, _async_learn_interval) are not dead: tests/harness.py maps each to its new method: `none of the seven listed`
- The six REV_* names near line 99707 resolve: dev/audit/harnesses/r11_honest_starts_runs_mutants.json, which the block cites, defines them: `none of the six listed`
- The other names and paths battery.py lists are out-of-tree probes the unit says it cites, upstream Home Assistant symbols, or formula letters: `c2_name_units=52 c2_path_units=10, 3 kept as dead`
- Facts of the same kinds, stated correctly, are not flagged: `null_contradicted=0 of 8`
- The planted comment is refused as unrowed, so the M4 ledger skips no unit: `unrowed=0 malformed=0 plant_refused=1`

## Unfinished

- D5.M4: 73 units rowed unverifiable: history, past measurements or outside facts that nothing in the tree confirms.
- D5.M4: C3 (restatement) and C4 (history share) were judged by helpers' reading only, with no executed check, so neither gives a finding. Issue and pull-request numbers were not resolved: the seat reads no GitHub.
- D5.M4: A second, blind reading of six ranges (5,406 lines) found 5 contradicted units the first had missed, beside 4 both found; the first alone had found 1. Four of the 5 are docstrings misstating a return value, so every docstring's return shape was then swept, which added 1 more. Other kinds of miss were not swept: more false units of the kinds listed likely remain among those rowed true.
- D5.M4: Handed-over items naming files other than tests/features.py were not measured; they lie outside the cell. An item that names no file is counted there too, though its part inside tests/features.py is done.
- D5.M3: Handed-over items on docs/ and on docstrings of other files were not measured; they lie outside the cell.
- D5.M1: Handed-over items on reader paths through docs/ were not measured; the cell holds no document.

## Leads

- unknown, `custom_components/heatpump_optimizer/defrost.py`, line 351: The audit export differs from the baseline commit here, so a seat measuring the export measures this edit: `if f00 == f10 == f01 == f11:` has lost its fourth term. It fails 4 features.py checks (derate, humidity bucket).
- unknown, `custom_components/heatpump_optimizer/comfort_band.py`, line 157: The audit export differs from the baseline commit here, so a seat measuring the export measures this edit: the Finnish text swaps {tap} and {needed}.
- unknown, `custom_components/heatpump_optimizer/dhw_draws.py`, line 80: The audit export differs from the baseline commit here, so a seat measuring the export measures this edit: the reset `self._open_charge_kwh = 0.0` is gone.
- unknown, `custom_components/heatpump_optimizer/silent_mode.py`, line 84: The audit export differs from the baseline commit here, so a seat measuring the export measures this edit: the day is taken from start_time.weekday(), not step.weekday().
- unknown, `custom_components/heatpump_optimizer/tank_memory.py`, line 233: The audit export differs from the baseline commit here, so a seat measuring the export measures this edit: the assumed level is params.dhw_min_temp, not store.store_temp_for_tap(params.dhw_min_temp).
- unknown, `custom_components/heatpump_optimizer/thermal_model.py`, ThermalParameters.__post_init__: Its comment says the set_thermal_parameters service calls clamp() again after attribute writes; a grep of the package finds clamp() called only from __post_init__.
- unknown, `tests/features.py`, _de_state_wood (38302), _de_coil_70 (38365): Test gap: both refill-coil checks compare _baseline_dhw_economics with itself. It takes no wood argument and the wood state built for it is never passed, so neither can fail.

## Harness numbers

- Suite: 6435 checks, 1 failed, 1259 s (provisional, thread_factor 1.00, load1 1.02).
- Suite perturbed (`plan_slots` returns nothing): 2 failed in 1542 checks, then exit stopped_by_IndexError. The unperturbed run's figures are the line above.
- Ledger without the suite's record: m4_true=0.

## Exposure

Comments of tests/features.py cite earlier finding ids, and the task's list of known open D5 findings (titles only). Most of those titles name tests/features.py without the site, so a unit here may already be counted in D5-k1-34..37, D5-k2-3..20, D5-k3-123..178 or as the one false count of D5-s7-01.
