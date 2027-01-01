# D7-s2, audit round 13: sysid plant, learner freeze, implied order

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Steps D7.M2, D7.M3, D7.M4; nothing unfinished; exposure none.

## Method

Every harness drives production code against a house simulated by `ThermalModel` itself, so a bias is the estimator's and not a model mismatch. Presets are every answer `presets.derive` accepts: the brief's three building presets are now a product of structure, era, foundation, emitters and zoning (360).

## Coverage

| step | universe | examined | evidence |
|---|---|---|---|
| D7.M2 | 360 | 360 | All 360 presets, each driven through arm/step/identify_slab/adoption_decision in each of the 11 weather and house arms (3960 nights). The two-exponential fit runs on all 360. |
| D7.M3 | 624 | 624 | 288 state cells (16 learner groups that fold a clean cycle in five house variants, 9 signals, 2 timings) driven through real coordinator cycles, and 336 ask-site cells answered by learning_freeze.reason. |
| D7.M4 | 530 | 530 | 350 solves (50 golden scenarios x 7 arms) and 180 runtime writes (6 coordinator scenarios x 30 keys). |

C1, C2 and C3 (the round-12 remainder of M2, M3 and M4) are examined: each step ran on its whole universe.

The matrix sees a learner only where one of the five house variants makes it fold. The comfort, curve, gains, frequency, tank-draw, emitter and zone-group learners did not fold there; they are covered by their freeze asks, not by a driven cycle.

## The experiment by weather and house (M2)

Bias is fitted UA over the house's calm-air UA; `blended` is what `adopt_house` would add to the scale.

| arm | nights | fitted | admitted | bias median | min | max | outside own interval | over 10 % | blended median | blended max |
|---|---|---|---|---|---|---|---|---|---|---|
| calm | 360 | 162 | 155 | 0.00 % | -0.00 % | 0.00 % | 0 | 0 | 0.00 % | 0.00 % |
| wind3 | 360 | 169 | 122 | 8.05 % | 4.58 % | 9.00 % | 86 | 0 | 2.59 % | 5.59 % |
| wind5 | 360 | 169 | 114 | 13.62 % | 8.42 % | 15.00 % | 110 | 104 | 4.83 % | 9.55 % |
| wind10 | 360 | 165 | 100 | 30.00 % | 19.68 % | 30.00 % | 100 | 100 | 12.00 % | 20.15 % |
| rain2 | 360 | 169 | 114 | 13.62 % | 8.42 % | 15.00 % | 110 | 104 | 4.83 % | 9.55 % |
| ua07 | 360 | 81 | 58 | 0.00 % | -0.00 % | 0.00 % | 0 | 0 | 0.00 % | 0.00 % |
| ua14 | 360 | 149 | 146 | 0.00 % | -0.00 % | 0.00 % | 0 | 0 | 0.00 % | 0.00 % |
| mass07 | 360 | 156 | 114 | 0.00 % | -2.03 % | 0.63 % | 0 | 0 | 0.00 % | 0.28 % |
| mass14 | 360 | 159 | 127 | 0.02 % | -1.20 % | 1.88 % | 0 | 0 | 0.00 % | 0.46 % |
| xfer07 | 360 | 162 | 131 | 0.00 % | -1.32 % | 2.79 % | 0 | 0 | 0.00 % | 0.42 % |
| xfer14 | 360 | 168 | 98 | 0.00 % | -1.36 % | 2.06 % | 0 | 0 | 0.00 % | 0.43 % |

Arms: windN is N m/s, rain2 is 2 mm/h, uaNN the true loss over the declared one, massNN and xferNN the true slab figures over the told ones.

## Findings

### D7-s2-01 (medium, bug, N-confounded-learner): The heat-loss experiment ignores wind and rain, and its gate adopts the weather as house loss

On a 5 m/s night 114 of 360 building presets pass sysid.adoption_decision, 104 of them with a heat-loss coefficient more than 10 % above the house's own, the bar the gate states.

The planner's plant multiplies the loss by 1 + 0.03 per m/s of wind and by up to 1.15 in rain (ThermalModel.effective_heat_loss_coefficient). sysid._valve_drive steps the candidate without wind or precipitation, SysIdSample carries neither, and neither conditions_met nor hold_reason refuses a windy night. The whole weather factor therefore lands in log UA. The half-width prices the profile, prior gains, slab pair, outdoor bias and noise, never weather, so the gate admits it. adopt_house blends it into house_heat_loss_scale, which every plan multiplies by the wind factor again. The passive learner replays with _ports.weather() and holds 1.00 on the same nights, so the two writers of one scale disagree.

- Number: 104 count, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py run --arms wind5 --out "$TMPDIR/m2.jsonl" && PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py summary "$TMPDIR/m2.jsonl"`
- Metric: Presets whose fit adoption_decision admits with |fitted UA / true calm-air UA - 1| > 10 %, one simulated night per preset.
- Perturbation: --told-wind: sysid._candidate_model is given the night's own weather factor (in memory): 0
- Null control: 0. calm air: 155 admitted, largest bias 0.00 %; the passive learner reads 0.9989 / 0.9994 / 0.9997 at 0 / 5 / 10 m/s (m3_learner_freeze.py wind)
- Cells 114, range 8.42..15.0, largest dropped 15.0
- Property: Every writer of house_heat_loss_scale attributes to it only the loss left after the model's own wind and rain terms, or refuses the interval.
- Seams: `grep -nE 'simulate_step\(|_valve_drive\(|SysIdSample\(' custom_components/heatpump_optimizer/sysid.py`
- Fix scope: sysid.py: carry the interval's wind and rain on SysIdSample and step the candidate and the sizing plant with them (coordinator._current_weather is already the learners' port); price the forecast's error in the told half-width, or refuse a windy night.

### D7-s2-02 (medium, bug, N-confounded-learner): A moderately open window is learnt as house heat loss: the detector never trips, the scale rises 17 %

Eight hours of an opening that raises the house's loss by 75 % or 120 % trips the ventilation detector in 0 of 8 runs; all 16 intervals are folded and the learned heat-loss scale rises by 0.17, which takes about 45 h to come back.

_async_learn_house feeds vent_cusum and folds the same residual. The CUSUM forgives 0.08 K per sample and needs 1.2 K, against a reference that itself follows the residual. At x1.75 the residual is about 0.12 K per half hour, so the statistic peaks at 0.23 of 1.2; at x2.2 it peaks near 1.0. Each fold moves the scale by up to 1 % and nothing takes back the folds made while the statistic was building, so even a detected opening (x2.8, tripped at cycle 7) leaves +0.07.

- Number: 0.1704 ratio, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_open_window.py responds`
- Metric: Learned house scale after 16 open-window cycles minus before, mean over 4 seeds, true loss x1.75 while open.
- Perturbation: --drift 0.0: vent_cusum.drift 0.08 -> 0.0 (const VENT_CUSUM_DRIFT_C): 0.0479
- Null control: 0.0028. window closed (x1.00), same seeds: no trip and no move. With the heat not reacting to the room (arm fixed) x1.75 moves +0.1706 ratio
- Cells 20, range 0.0299..0.1708, largest dropped 0.1078
- Property: An interval whose residual the open-window detector is accumulating leaves no lasting change in a persisted learner, whether or not the detector later trips.
- Seams: `grep -nE 'vent_cusum|vent_only|_apply_house_scale\(' custom_components/heatpump_optimizer/thermal_learning.py`
- Fix scope: thermal_learning.py: hold a fold back while the ventilation statistic is above zero and commit or drop it when the statistic clears or trips; the detector's constants stay a separate question.

### D7-s2-03 (low, bug, N-duplicated-rule): The learner freeze reads its signals at the cycle instant, so a defrost that ended mid-interval is folded

A defrost standing at the cycle is refused by 14 of 16 learner state groups that fold the same ten minutes of defrost when it ended before the cycle, although the coordinator's DefrostWindow recorded it.

_freeze_facts builds defrosting, signals, external_heat and unusable from the current reading; only the tail departures and the circulation pump carry interval memory. The COP fold patches this for itself in the frost band (window.any_defrost) and the emitter learner too; the house-loss, split, aperture, tank, buffer and accuracy folds do not. External heat, cooling, offline and fault behave alike.

- Number: 14 count, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_learner_freeze.py matrix`
- Metric: Learner state groups that fold a cycle whose defrost ended before it but refuse one whose defrost stands at it.
- Perturbation: --interval-defrost: _freeze_facts also answers defrosting when the open DefrostWindow holds one: 2
- Null control: 0.9989. the bounded cost: 600 frost cycles read a house scale of 0.8978 ratio with every defrost mid-interval and 0.9397 ratio with every one at the cycle; at random phase 0.8971 ratio, and refusing every defrost interval gives 0.8851 ratio, so refusing more does not by itself centre the scale
- Property: Whether a learner folds an interval depends on what happened in the interval, not on where in it the event fell.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_ask_sites.py`
- Fix scope: coordinator._freeze_facts: take defrosting from the interval's DefrostWindow (peeked before _record_accuracy closes it), one owner for the rule the COP and emitter folds restate; decide with the loop harness whether these intervals are refused or folded against the learned derate.

## Open window by size (D7-s2-02)

| loss while open | detected | intervals folded of 16 | scale moved | hours to recover |
|---|---|---|---|---|
| x1.00 | 0 of 4 | 16.0 | +0.0028 | 0.0 |
| x1.40 | 0 of 4 | 16.0 | +0.1098 | 42.1 |
| x1.75 | 0 of 4 | 16.0 | +0.1704 | 46.1 |
| x2.20 | 0 of 4 | 16.0 | +0.1707 | 44.6 |
| x2.80 | 4 of 4 | 7.2 | +0.0740 | 35.0 |
| x4.60 | 4 of 4 | 3.0 | +0.0300 | 0.0 |

## Non-findings

- identify_slab is unbiased on every preset it can run on in calm air, and the gate admits nothing biased: 162 fitted, 155 admitted, |bias| max 0.00 %; the other nights abort by name before the step (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py run --arms calm`)
- A house whose true loss is 0.7 or 1.4 of the declared one is fitted without bias: admitted 58 / 146, over 10 %: 0 / 0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py run --arms ua07,ua14`)
- A slab mass or transfer 0.7 or 1.4 of the told one is priced by the interval: mass07: 114 admitted, bias -2.03..0.63 %, outside own interval 0; mass14: 127 admitted, bias -1.20..1.88 %, outside own interval 0; xfer07: 131 admitted, bias -1.32..2.79 %, outside own interval 0; xfer14: 98 admitted, bias -1.36..2.06 %, outside own interval 0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py run --arms mass07,mass14,xfer07,xfer14`)
- A free two-exponential read of a full step response gives the same UA; read over the experiment's 2 h step it is unbounded, so the declared slab pair is what makes the experiment identifiable: long window: |bias| max 1.438 % one zone, 3.681 % two zones; 2 h window: median 460829492987.56 % (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m2_two_exponential.py`)
- The passive house-loss learner is not confounded by wind: scale 0.9989 / 0.9994 / 0.9997 at 0 / 5 / 10 m/s (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_learner_freeze.py wind`)
- Every freeze ask but the defrost derate's refuses a live external heat, pump fault, defrost, boost and tail; away refuses only the occupancy kinds, by design: 24 ask sites; 23 / 23 / 23 / 23 / 23 refuse, away 5 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_ask_sites.py`)
- A boost pressed and cancelled inside one interval is not folded: folded mid only: 0 count (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_learner_freeze.py matrix`)
- The open-window detector's heat regressor does not hide an opening: x1.75 detected 0 with and without it; scale move +0.170 in both (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_open_window.py responds --no-heat-slope`)
- A second objective, terminal-cost, trajectory or step call changes no published float of any golden solve: objective: 0 count of 50 count; terminal: 0 count of 50 count; simulate: 0 count of 50 count; step: 0 count of 50 count; planted memory detected in 30 count (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_second_call.py run`)
- The terminal cost has no implied store order beyond floating-point rounding: reversed stores move the plan in some storage scenarios, through a gap of one rounding unit that settles the solver in a near-equal plan: 8 count of 50 count scenarios get another plan; terminal gap at most 3.5e-16 relative, settled bill gap at most 0.22 % (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_second_call.py ulp`)
- A holder of the old CoordinatorContext keeps a consistent view through async_update_thermal_params and publish_config: 180 count cells, 0 count moved; an in-place edit moves 162 count (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_context_holders.py`)
- The only holders of a superseded record are LegionellaGuard and DisinfectionSwitch, on an EntryConfig whose changed keys (quiet windows, silent fraction) they never read: 5 count referrer paths, all to those two objects (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_context_holders.py`)
- A runtime parameter write leaves the live records as a reload builds them, except two_zone_enabled and dhw_enabled where the key first appears; the options write reloads the entry for those: 6 count keys differ until the reload (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m4_context_holders.py`)

## Harnesses

- `dev/audit/rounds/round13/D7/s2/enumerate_s2.py`
- `dev/audit/rounds/round13/D7/s2/m2_sysid_presets.py`
- `dev/audit/rounds/round13/D7/s2/m2_two_exponential.py`
- `dev/audit/rounds/round13/D7/s2/m3_ask_sites.py`
- `dev/audit/rounds/round13/D7/s2/m3_learner_freeze.py`
- `dev/audit/rounds/round13/D7/s2/m3_open_window.py`
- `dev/audit/rounds/round13/D7/s2/m4_context_holders.py`
- `dev/audit/rounds/round13/D7/s2/m4_second_call.py`

No timing is reported. Every run that ended printed thread_factor 1.000. The M2 sweep ran in shards; two were stopped once helper shards had covered their last cells, so those two printed no trailer, and the summary counts each (arm, preset) once. Token rows: published.
