# D2-s2, round 13: COP and derates (D2.M2)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Exposure: Code comments citing earlier ids (R6-D2-01, #4653, #1067) were met while reading production and tests. No earlier report, register or GitHub text was read.

## Method

Each of the 39 cells the enumerator prints for M2 was run through production code, with a perturbed arm per harness. No number is a timing.

## Coverage

| step | universe | examined | not reached | redispatched |
|---|---|---|---|---|
| D2.M2 | 39 | 39 | none | C1 examined |

cop-monotone 5, carnot-band 5, derate-unit-interval 5: h1_cop_identities.py; capacity-envelope 15: h3_capacity.py; priced-inputs-surface 9: h4_priced_inputs.py. C1 answered by running the whole step afresh. Known-open D2-s3-06 (tariff.py) is not in this step's cells and was not met.

## Findings

### D2-s2-01 (medium, bug): Defrost derate is dropped whole below the coldest learned bucket centre: the bilinear shortcut skips a corner

With only frost-band humid buckets learned, DefrostDerate.factor returns 1.0 up to 1.0 degC and the full derate at 1.0 degC, so the priced COP is up to 33.02 % too high and a humid winter_mild day's electricity is priced 4.0 to 10.5 % too low.

- Mechanism: _factor_uncached returns f00 when f00 == f10 == f01 without comparing f11. When the warmer, humid corner is the only learned one, its weight tu*hu is discarded, and the factor steps at the next temperature centre. The inferred estimator is fed only at 0 to 5 degC (in_frost_band), so its -2.5 degC neighbour is never learned and the state is its normal one. COP falls as outdoor rises through 1.0 degC (2.9749 to 2.2328).
- Symbol: `custom_components.heatpump_optimizer.defrost:DefrostDerate._factor_uncached`
- Number: 10.487 % kWh understated (worst of 6 cells); `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h2_defrost_corner.py`
- Metric: Percent by which 24 h of kWh for steady 1 kW heat at 90 %RH, priced by compute_cop, falls short of the same learner's four-corner bilinear
- Perturbation: make the shortcut compare all four corners (f11 included), or drop it: h2_defrost_corner.py --perturb, in memory; observed 0
- Null: the same learners in dry air (30 %RH) and an empty learner, both 0
- Leave-one-out: 6 cells, 3.997 to 10.487 %, 10.013 % without the largest
- Property: The defrost factor equals the bilinear interpolation of its four surrounding bucket values and is continuous in outdoor temperature and humidity for every learner state, not only an empty or single-cold-bucket one.
- Seams: `grep -nE 'f00 == f10' custom_components/heatpump_optimizer/defrost.py (one shortcut); sweep every single-bucket learner over TEMP_CENTERS and HUMIDITY_CENTERS with h1_cop_identities.py`
- Fix scope: Include f11 in the shortcut's comparison. Extend the continuity check in tests/features.py, which samples only 0 degC and 70 %RH, where both sides return 1.0, to every bucket centre.

## Priced inputs, marked

| input | control surface | mark |
|---|---|---|
| outdoor temperature, humidity | sensor or forecast | modelled term |
| flow, throttling valve | buffer temperature plus charging offset | modelled term |
| flow, direct plant | weather curve plus supply-probe bias, when flow-curve pricing is on | modelled term |
| flow, direct plant, pricing off | none | documented constant (35 °C) |
| hot-water flow | tank temperature plus charging offset | modelled term |
| compressor level | planned power through the part-load derate (0 by default) | modelled term |
| nominal COP, performance map | options page | documented constant |
| space_setpoint_unit | set-point entity; changes what is written, not the price | out of scope |
| compressor_modulation | options page; limits the planned levels, not COP | out of scope |

## Non-findings

- COP never falls as outdoor rises and never rises with flow (no derate learned): 5 climates x 18 parameter sets, 61 outdoors, 56 flows 20..75 degC: 0 violations at 1e-12. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h1_cop_identities.py`
- The batch COP equals the scalar COP bit for bit on the same grid: 0 mismatches. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h1_cop_identities.py`
- The priced COP never exceeds Carnot, learned scale 0.5 to 1.6. No band is stated in the product; the fraction at scale 1.0 is reported instead: 0 above Carnot; fraction 0.1647 to 0.4472. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h1_cop_identities.py`
- Defrost, part-load and flow-lift factors stay in [0, 1]: 0 outside, all 5 climates. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h1_cop_identities.py`
- The defrost factor is continuous over the ranges of winter_cold, summer_cool and summer_warm (the finding shows in shoulder and winter_mild): largest jump 0.0. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h1_cop_identities.py`
- The learned capacity cap allows the heat the pump delivered: 15 cells x 6 plants x 2 output shares: least ratio 1.000000000; with --perturb 0.600000000 to 0.652941176. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h3_capacity.py`
- Every capped step carries idle_capacity through tighten_caps, none under 60 % of nameplate, none under an on/off pump's minimum: 0, 0 and 0 of 2250 capped steps. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h3_capacity.py`
- With flow-curve pricing on and a supply probe, the priced flow is the supply read, in all 9 cells: flow_error_max 0 K; with --perturb 48.7 K. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h4_priced_inputs.py`
- space_setpoint_unit and compressor_modulation do not change the COP of a given draw; modulation acts on the planned levels only: differs_from_first_cell 0 in 9 of 9; levels_clamped 1 only for on_off. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h4_priced_inputs.py`
- Power for heat inverts delivered heat, and heat never falls with power, derates 0 to 0.4: inverse_error_max 7.11e-15 kW; 0 falls. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h4_priced_inputs.py`
- Without a probe or flow-curve pricing (off by default) a direct plant is priced at the 35 degC rating point: a documented constant, not a defect: COP(35)/COP(55) 1.3386 at -12, 1.5867 at 6 degC. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s2/h4_priced_inputs.py`

## Harnesses

- `dev/audit/rounds/round13/D2/s2/common_pin.py`
- `dev/audit/rounds/round13/D2/s2/h1_cop_identities.py`
- `dev/audit/rounds/round13/D2/s2/h2_defrost_corner.py`
- `dev/audit/rounds/round13/D2/s2/h3_capacity.py`
- `dev/audit/rounds/round13/D2/s2/h4_priced_inputs.py`

## Unfinished

Nothing. No leads.
