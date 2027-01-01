# D7-s3, audit round 13: modules, dead code, duplicated rules, special cases

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Traces and mutants ran in a copy of the export without the `._` files, because tests that glob `*.py` raise UnicodeDecodeError on them; tests/entities.py ran in a second copy with a local git repository, which it needs. The box is shared and its clock read 2026-12-31. Every number is a count or a ratio; no timing is claimed.

## Exposure

The export is not identical to the pinned commit: `git hash-object` differs for comfort_band.py, defrost.py, dhw_draws.py, silent_mode.py and tank_memory.py, and each has a stray `._` file beside it. Found while explaining six red checks of tests/features.py, which D7-s3-06 rests on; the seat then read the diff of defrost.py and of no other file. Every number is the export's. Also read: round 11's D7/s3 m5_train.py, m5_mutants.json and m5_c2_mutants.json, which item C1 names (no report, no finding).

## Coverage

| step | universe | examined | not reached | redispatched |
|---|---|---|---|---|
| D7.M5 | 160 | 160 | 0 | C1 examined, C2 examined |
| D7.M6 | 160 | 160 | 0 | C3 examined |
| D7.M8 | 42 | 42 | 0 | C4 examined |
| D7.M9 | 158 | 158 | 0 | C5 examined |

- **D7.M5**: `python3 tools/audit/check_scopes.py --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D7-s3`. 34 scripts traced by function entry; every entered function deleted in at least one chunk that enters it, 4830 pinned. Of item C1's functions 196 are pinned now, 0 stay open and the rest are gone from the tree; the 18 C2 names were not in the task, so all functions of the seven groups' modules were driven. Docs and owner: m5_owner.py.
- **D7.M6**: `python3 tools/audit/check_scopes.py --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 --seat D7-s3`. m6_dead.py and m6_orphans.py read all 160 modules; m6_sentinel.py and m6_params.py run what they list.
- **D7.M8**: `python3 dev/audit/rounds/round13/D7/s3/m8_enumerate.py`. Every candidate read; the 49 numeric service fields, the card's rules and the Python pairs were then driven with the same probes (m8_ranges.py, m8_card.mjs, m8_rules.py).
- **D7.M9**: `python3 dev/audit/rounds/round13/D7/s3/m9_enumerate.py`. One verdict each in m9_ledger.py; the 24 branches a golden plan reaches were measured, the 11 ever true ablated one by one (m9_ablation.jsonl).

## Findings

### D7-s3-01 (D7.M8, medium, bug) The card limits the comfort what-if to 24 °C where the options allow 26 °C

The card's what-if slider and its 'try a degree cooler' button stop at 24 °C, while the options page and the simulate_plan service accept a day comfort temperature up to 26 °C, so for targets of 25.5 and 26 °C the button seeds another temperature than the tile it belongs to priced.

The slider's markup and the try_degree click each write 16 and 24 themselves; config_flow's COMFORT_TEMP_DAY_SELECTOR (16 to 26), which services.py reads through option_range, owns the range.

- number: 2 of 19 (comfort targets whose tile temperature is not the one seeded), `node dev/audit/rounds/round13/D7/s3/m8_card.mjs`
- hooks: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:try_degree click handler`
- perturbation: the click clamps to 26 (--perturb); observed 0 of 19
- property: a setting's range has one owner, and every surface that edits or prices it accepts that range
- seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_ranges.py`
- fix: Publish the day comfort range on the plan sensor (as dhw_min_temperature_max is) and read it in both places.

### D7-s3-02 (D7.M8, medium, bug) Turning comfort learning on replaces a configured weight below 1 with 1

With comfort learning on and no evidence recorded, a coordinator plans with weight 1.0 for every configured comfort weight below 1.0, although the options page offers 0.1 to 20; at the other end the learned weight reaches 40, twice the documented maximum.

comfort_learning clips to COMFORT_WEIGHT_MIN 1.0 and COMFORT_WEIGHT_MAX 40.0; the options table offers 0.1 to 20 and its text calls 20 the maximum. A weight of 0.1 is planned ten times as strict from the moment the switch is on.

- number: 6 of 11 (configured weights not planned with), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_rules.py --no-plans`
- hooks: `coordinator:HeatPumpOptimizerCoordinator._comfort_weight`
- perturbation: COMFORT_WEIGHT_MIN is 0.1 (--perturb); observed 0 of 11
- property: a learner without evidence returns the configured value, and learns only inside the range the setting has
- seams: `grep -n 'COMFORT_WEIGHT_M\|CONF_COMFORT_WEIGHT' custom_components/heatpump_optimizer/*.py`
- fix: Take both bounds from option_range('comfort_weight'), in the learner and in the store's domain.

### D7-s3-03 (D7.M8, low, bug) The card calls a plan step running from 0.05 kW, the integration from 0.1 kW

A step planned between 0.05 and 0.1 kW is drawn and named as a run by the card, while the integration's own rule says the pump is off in it; golden plans hold such steps (5 of 1248 in the plans driven).

The card's RUNNING_KW is 0.05; Python's MIN_RUNNING_DRAW_KW is 0.1 and planned_draw_runs is documented as the plan's one running rule. The run editor, the 'next run' line and the shared-step note all use the card's.

- number: 5 of 10 (step powers judged differently), `node dev/audit/rounds/round13/D7/s3/m8_card.mjs`
- hooks: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:SlotModel.runsFrom`
- perturbation: RUNNING_KW is 0.1 (--perturb); observed 0 of 10
- property: whether a planned step runs is decided by planned_draw_runs, on every surface
- seams: `grep -n 'RUNNING_KW' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`
- fix: Read the published heat_pump_on per step, or publish the threshold.

### D7-s3-04 (D7.M8, low, bug) Two rules decide whether a metered draw is the compressor running

The start counter and the arbiter's ledger (meter_on_kw) and the heat bookkeeping (running_kw) disagree on the same reading in 38 of 200 combinations of configured minimum, learned idle draw and reading: heat is booked for a pump the counter calls stopped, and the reverse.

meter_on_kw starts from half the configured minimum power, floored at 0.1 kW; running_kw starts from a fixed 0.25 kW and does not read the minimum. With a 1.0 kW minimum a 0.4 kW reading is booked as heat and counted as off.

- number: 38 of 200 (readings judged differently), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_rules.py --no-plans`
- hooks: `draw_range:running_kw`
- perturbation: meter_on_kw starts from running_kw's own floor (--perturb); observed 3 of 200
- property: one function decides whether a metered draw is the compressor running
- seams: `grep -n 'meter_on_kw(\|running_kw(\|RUNNING_FLOOR_KW' custom_components/heatpump_optimizer/*.py`
- fix: Give running_kw the parameters and let it ask meter_on_kw; keep the standby margin in one place.

### D7-s3-05 (D7.M8, low, bug) After a reload the card calls a plan stale that the integration does not

With a 60-minute interval the card reports a plan of 100 to 170 minutes as stale once a reload has moved the next-optimization sensor's last_changed, while the integration's limit is 180 minutes.

planAge infers the interval as the sensor's state minus its last_changed, which holds only when the last change was a solve; coordinator.plan_stale_limit_minutes reads the configured interval. The user sees it when solves fail after a reload.

- number: 7 of 20 (staleness verdicts that differ), `node dev/audit/rounds/round13/D7/s3/m8_card.mjs`
- hooks: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:planAge`
- perturbation: planAge is given the configured interval (--perturb); observed 0 of 20
- property: the integration alone decides that its plan is stale
- seams: `grep -n 'PLAN_STALE' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js custom_components/heatpump_optimizer/coordinator.py`
- fix: Publish the limit or the verdict (plan_stale already exists in the payload) and drop the inference.

### D7-s3-06 (D7.M5, high, bug) A learned defrost derate reads as none where the three nearest corners are unlearned

On the export, DefrostDerate.factor() returns 1.0 for weather whose warm, humid corner alone has a learned derate: after 61 observations of 0.75 at 2 °C and 85 % it answers 1.0000 instead of 0.9053, so the plan overstates the COP in frost weather and six checks of tests/features.py are red.

_factor_uncached's short cut for uniform surroundings compares f00, f10 and f01 and not f11. Measured on the round's export, whose defrost.py differs from the pinned commit. The commit's line already compares all four corners, so this holds for the export and not for 9b111749.

- number: 372 of 5040 (weather points answered wrongly), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m5_defrost.py`
- hooks: `defrost:DefrostDerate.factor`
- perturbation: the short cut compares all four corners (--perturb); observed 0 of 5040
- property: a learned bucket changes every answer it is a corner of
- seams: `PYTHONPATH=tests/hastub python3 tests/features.py | grep FAIL`
- fix: Compare all four corners, as the pinned commit does; first settle why the export differs.

### D7-s3-07 (D7.M6, low, hygiene) Production writes state that only tests read

Twelve of the 19 watched attributes are never read by package code: the thermal model alone writes seven per-step figures, 134,939 times in seven golden captures, and nothing in the package reads one.

ThermalModel._step_*_refused, _step_dhw_floor_injected, _step_dhw_draw_kw, _last_store_below_refused and _step_house, and SystemIdentification._slab_fit_used, exist for assertions in tests. EmitterLearning._last_separable is read by neither. Four CONF_ names of const.py are likewise read by tests only. The ratchet counts none of these: it has no write-only-attribute metric.

- number: 12 count (attributes never read by the package), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_sentinel.py`
- hooks: `thermal_model:ThermalModel.__setattr__`
- perturbation: a package-named frame reads the thermal model's names after each solve (--perturb); observed 4 count
- property: an attribute production writes is read by production
- seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_dead.py --list`
- fix: Return the figures from the step (StepLedger or the like) where a test needs them, delete the rest, and add the count to tests/structure.py.

### D7-s3-08 (D7.M6, low, hygiene) Five functions take a parameter they never read

Five functions give the same answer when a parameter is an object that raises on any use, and seven call sites compute and pass one; three of them hand simulate_step a prepared house to reuse, which it ignores.

simulate_step(house), direct_limits(house), _integrate_flag_stored(now), _median(e) and _configured(cap). The house passed at optimizer.py:5893 and sysid.py:341 and :345 reads as a saved computation and saves none.

- number: 5 of 5 (parameters ignored), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_params.py`
- hooks: `thermal_model:ThermalModel.simulate_step`
- perturbation: each function touches the parameter (--perturb); observed 0 of 5
- property: a parameter a function takes changes its answer, or a protocol requires it
- seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_dead.py --list | grep '^param'`
- fix: Use the house in simulate_step or drop it with its callers' arguments; drop the other four.

### D7-s3-09 (D7.M9, low, hygiene) Three special cases have neither a general reason nor a gain

recommend_target's narrow-band and flat-price branches return the same target as the code after them (one distinct target over 75 probes, three sentences), and the two branches of _anticipatory_weights are worth 0.0167 objective of objective over the 6 count golden plans they shape, 0.0016 objective without the best one.

The valve's branches choose a sentence, not a target. The warm-start weights (0.5 kW, 1.1, 0.3, 0.6, 1.5, 8 h) only seed a descent that ends at the same plan in four of six cases.

- number: 1 count (distinct targets relative to the comfort ceiling), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m9_worth.py`
- hooks: `mixing_valve:recommend_target`
- perturbation: the narrow-band branch returns the band's floor (--perturb); observed 2 count
- property: a special case has a general reason and an objective gain, or it is removed
- seams: `python3 dev/audit/rounds/round13/D7/s3/m9_ledger.py | grep -v CELL`
- fix: Return one target with the sentence chosen beside it; remove the two warm-start branches if stress.py's evaluation counts do not rise.

### D7-s3-10 (D7.M5, medium, bug) No test reads room source B: its three sensors can be swapped with A's unnoticed

room_source._read_slot_b is entered by none of the 34 test scripts traced; with it replaced by slot A's reader every section that steps a room source stays green, so a wrong key there would feed room B's heat from room A's sensors silently.

_read_slot_a and _read_slot_b are copies that differ only in three CONF_ROOM_SOURCE_A/B keys, and the tests drive slot A alone. It is the only function of the package with a body that no script enters, beside protocol stubs, overloads, one __repr__ and the orphan of D7-s3-11.

- number: 0 count (calls of slot B's reader), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m5_slot_b.py features_inputs`
- hooks: `room_source:_read_slot_b`
- perturbation: one configured slot B is stepped after the sections (--perturb, run on features_actuation); observed 1 count
- property: each slot of a per-slot setting is driven by a test that would see another slot's key
- seams: `trace every tests/*.py with dev/audit/rounds/round13/D7/s3/m5_spans.py trace SCRIPT DIR, then python3 dev/audit/rounds/round13/D7/s3/m5_plan.py DIR none report | grep NEVER-ENTERED`
- fix: One _read_slot that takes the slot's keys from a table, and the slot A checks run over both slots.

### D7-s3-11 (D7.M6, low, hygiene) learning_freeze.space_evidence is dead and the ratchet counts it live

One module-level function of the package, learning_freeze.space_evidence, has no caller, while tests/structure.py's dead_top_level_symbols reads 0.

ThermalLearning.space_evidence took its place and passes the store's capacity, which the dead copy does not, so a caller of the old one would judge a combi store by the 200-litre threshold. The ratchet resolves by bare name, so the eleven uses of the method keep the function alive; tests/entities.py lists it as a deciding seam.

- number: 1 count (module-level functions no load resolves to), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_orphans.py`
- hooks: `learning_freeze:space_evidence`
- perturbation: each orphan is imported by another module, in memory (--perturb); observed 0 count
- property: a function is live only when a load resolves to it
- seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_orphans.py`
- fix: Delete the function and its row in tests/entities.py; resolve top-level symbols by module in the ratchet.

## Non-findings

- every package module has a paragraph or table row in docs/ or the README, and a docstring: 0 of 160 without a paragraph, 0 without a docstring; without docs/architecture.md 140 lack one (`python3 dev/audit/rounds/round13/D7/s3/m5_owner.py`)
- a public name in two modules is a module-level verb (attach, restore, view), not a second owner of a rule: 61 names, each read (`python3 dev/audit/rounds/round13/D7/s3/m5_owner.py`)
- no branch on a constant and no statement after a jump: 0 and 0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_dead.py`)
- the widened night floor is one rule in two spellings that agree: 0 of 732 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_rules.py --no-plans`)
- the overdue notice never precedes the countdown's due time with no attempt pending: 0 of 24 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_rules.py --no-plans`)
- evidence learned under a weight below 1 survives a restart, though the store's domain starts at 1: 0 of 11 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_rules.py --no-plans`)
- services.yaml, the service schemas and the options table agree on every numeric field but four: set_boost's two lengths and the wood price, which their handlers judge, and buffer_cooling_rate, whose schema takes 0.01 to 50 where the form offers 0.5 to 30: 4 count of 49 count fields differ (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_ranges.py`)
- the predictive-insight word contradicts the plan it describes in one golden plan (shoulder_two_zone), too little for a finding: 1 of 50 plans, 5 with an insight (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m9_insight.py 0/3 (and 1/3, 2/3)`)
- 155 of the 158 special-cased branches have a general reason: 3 count without (`python3 dev/audit/rounds/round13/D7/s3/m9_ledger.py`)
- the batch-size, pin and rain branches earn their place or change nothing: batchmath.py:52 +1504.4 objective when forced off, optimizer.py:2370 +0.0172, thermal_model.py:3033 is physics (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m9_ablate.py ablate ...`)
- every module has a pinning test: the deletion of at least one of its functions turns a check red (schema_lib.py holds no function): 0 of 160 without one (`python3 dev/audit/rounds/round13/D7/s3/m5_plan.py TRACES 'RESULTS*' report`)
- every function a script enters is pinned but one, lockstep._Lane._run, whose deletion hangs the script in each of the 24 chunks tried (a thread that never answers), so a gate sees it as a timeout: 4830 of 4831 entered functions pinned (per function: out/m5_verdicts.tsv) (`python3 dev/audit/rounds/round13/D7/s3/m5_plan.py TRACES 'RESULTS*' report`)
- the null child, which deletes nothing, stays green (the exception is the section on the solve worker, which the forked child restarts): 1 of 934 (`python3 dev/audit/rounds/round13/D7/s3/m5_plan.py TRACES 'RESULTS*' report`)
- tests/dst_checks.py's eight reds under a bare run are the missing HASTUB_TZ, which its header asks for: 162 of 162 pass (`HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests:tests/hastub python3 tests/dst_checks.py`)

## Tables

### M5

```
RESULT modules=160 count
RESULT modules_without_a_pinning_test=0 count
RESULT functions=4876 count
RESULT entered=4831 count
RESULT pinned=4830 count
RESULT entered_not_pinned=1 count
RESULT null_children=934 count
RESULT null_not_green=1 count
```

### M5, carried item C1

```
RESULT carried=209 count
RESULT carried_pinned=196 count
RESULT carried_open=0 count
RESULT load1=1.03 load
```

### M5, defrost

```
RESULT points_lost=372 of 5040
RESULT worst_cop_overstatement=0.231 ratio
RESULT thread_factor=1.000 ratio
RESULT load1=7.17 load
RESULT swapins=0 count
```

### M5, owners

```
RESULT modules=160 count
RESULT modules_without_doc_paragraph=0 count
RESULT modules_without_docstring=0 count
RESULT public_names_with_two_owners=61 count
RESULT thread_factor=1.000 ratio
RESULT load1=6.65 load
RESULT swapins=0 count
```

### M6

```
RESULT modules=160 count
RESULT dead_param=38 count
RESULT dead_attr=42 count
RESULT dead_field=23 count
RESULT dead_field_by_string=49 count
RESULT dead_const=11 count
RESULT dead_constant_branch=0 count
RESULT dead_after_jump=0 count
RESULT thread_factor=1.000 ratio
RESULT load1=6.22 load
RESULT swapins=0 count
```

### M6, sentinel

```
RESULT watched=19 count
RESULT never_read_by_the_package=12 count
RESULT writes_to_never_read=134942 count
RESULT thread_factor=1.000 ratio
RESULT load1=7.41 load
RESULT swapins=0 count
```

### M6, parameters

```
RESULT parameters_ignored=5 of 5
RESULT call_sites_passing_one=7 count
RESULT thread_factor=1.000 ratio
RESULT load1=7.01 load
RESULT swapins=0 count
```

### M6, orphans

```
RESULT orphan_functions=1 count
RESULT ratchet_dead_top_level_symbols=0 count
RESULT thread_factor=1.000 ratio
RESULT load1=4.14 load
RESULT swapins=0 count
```

### M8, ranges

```
RESULT card_comfort_max=24 degC
RESULT options_comfort_max=26 degC
RESULT numeric_fields=49 count
RESULT fields_disagreeing=4 count
RESULT thread_factor=1.000 ratio
RESULT load1=5.43 load
RESULT swapins=0 count
```

### M8, card

```
RESULT degree_targets_missent=2 of 19
RESULT running_powers_disagreeing=5 of 10
RESULT stale_verdicts_disagreeing=7 of 20
RESULT thread_factor=1.000 ratio
RESULT load1=4.71 load
RESULT swapins=0 count
```

### M8, rules

```
RESULT weights_losing_evidence_at_restart=0 of 11
RESULT weights_changed_by_learning_on=6 of 11
RESULT learned_weight_ceiling=40.0 weight
RESULT options_weight_ceiling=20.0 weight
RESULT metered_disagreeing=38 of 200
RESULT night_floor_disagreeing=0 of 732
RESULT legionella_overdue_before_due=0 of 24
RESULT plan_steps_card_only_running=5 of 1248
RESULT plans_with_one=3 count
RESULT thread_factor=1.000 ratio
RESULT load1=7.48 load
RESULT swapins=0 count
```

### M9, ledger

```
RESULT special_cases=158 count
RESULT without_reason_or_gain=3 count
RESULT load1=6.84 load
RESULT thread_factor=1.000 ratio
RESULT swapins=0 count
```

### M9, worth

```
RESULT warm_scenarios_shaped=6 count
RESULT warm_objective_gain=0.0167 objective
RESULT warm_gain_drop_best=0.0016 objective
RESULT null_changed=0 count
RESULT valve_reasons=3 count
RESULT valve_distinct_targets=1 count
RESULT thread_factor=1.000 ratio
RESULT load1=7.04 load
RESULT swapins=0 count
```


## Harnesses

- `dev/audit/rounds/round13/D7/s3/build_report.py`
- `dev/audit/rounds/round13/D7/s3/m5_carried.py`
- `dev/audit/rounds/round13/D7/s3/m5_defrost.py`
- `dev/audit/rounds/round13/D7/s3/m5_owner.py`
- `dev/audit/rounds/round13/D7/s3/m5_plan.py`
- `dev/audit/rounds/round13/D7/s3/m5_slot_b.py`
- `dev/audit/rounds/round13/D7/s3/m5_spans.py`
- `dev/audit/rounds/round13/D7/s3/m6_dead.py`
- `dev/audit/rounds/round13/D7/s3/m6_orphans.py`
- `dev/audit/rounds/round13/D7/s3/m6_params.py`
- `dev/audit/rounds/round13/D7/s3/m6_sentinel.py`
- `dev/audit/rounds/round13/D7/s3/m8_card.mjs`
- `dev/audit/rounds/round13/D7/s3/m8_enumerate.py`
- `dev/audit/rounds/round13/D7/s3/m8_ranges.py`
- `dev/audit/rounds/round13/D7/s3/m8_rules.py`
- `dev/audit/rounds/round13/D7/s3/m9_ablate.py`
- `dev/audit/rounds/round13/D7/s3/m9_enumerate.py`
- `dev/audit/rounds/round13/D7/s3/m9_insight.py`
- `dev/audit/rounds/round13/D7/s3/m9_ledger.py`
- `dev/audit/rounds/round13/D7/s3/m9_worth.py`

## Unfinished

None.

## Leads

- unknown `custom_components/heatpump_optimizer/comfort_band.py` `module`: the export differs from commit 9b111749 in comfort_band.py, defrost.py, dhw_draws.py, silent_mode.py and tank_memory.py; whoever prepared it should say which is meant before a judge re-measures
- unknown `custom_components/heatpump_optimizer/services.py` `SERVICE_SCHEMA_SET_THERMAL_PARAMS`: buffer_cooling_rate is accepted to 50 °C/h; the form and const.BUFFER_COOLING_RATE_MAX say 30
