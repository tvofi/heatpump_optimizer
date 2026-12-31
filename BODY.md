Hot water came back lukewarm after an absence, because the reheat before a stated return was estimated short.

The estimate counts what a reheat costs in three ways it did not before. A `uniform` combi store gives 0.7 of a hot-water charge to its heating part (`dhw_charge_below`), and that heat is now added with the model's own `charge_below_kw`. The power is the level the planner runs a hot-water block at, read from `dhw_charges.run_levels`: 0.8 of nameplate, the pump's minimum where that is higher, never under 0.1 kW. Before, it was full power, so a long reheat ended up to 4 C under its need. And a started reheat stays on until the return while the stated return is unchanged; a tank that warmed faster than estimated used to stop half way and start again.

`dhw_added_power_kw` was not called directly: it caps the heat at the outlet limit for one step, so a whole reheat passed to it reads as about an hour. A factor of 0.8 written in `away.py` was not used either: it misses the pump's minimum and the 0.1 kW floor, and a check kills it.

Refs #4749

## Head

29ea5a44fd0ffb1d2d9e30649e387238424d36a6

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/coordinator.py:6907 LINE_REVERT: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/away.py:312 CONST_SWAP: killed by tests/features_dhw.py, which the diff changed; green on the head and on an inert edit
```

Full power put back, by hand:

```
FAIL #4749: the reheat estimate covers the tank stepped at the plan's power, a combi store's share and exchanger counted, by at most 35 %
FAIL #4749: the estimate runs at the planner's level, also where the pump's minimum or the 0.1 kW floor sets it
```

Also by hand, each killed by `tests/features_dhw.py`: a bare factor of 0.8, 0.8 with the floor and no minimum, the lowest planned level in place of the run level, the heating part's share dropped, the 24 h limit dropped, the COP floor dropped, the guard on the missing heat off, the hold's `and` made `or`, and the start's `<=` made `<`. The script is `harness/mut3.py` on the evidence ref.

## Unpinned sites

`mutation-autofix` pins the killed ones; the killing file is named.

- `custom_components/heatpump_optimizer/away.py:303 GUARD_OFF`: `tests/features.py`, a house without hot water
- `custom_components/heatpump_optimizer/away.py:308 GUARD_OFF`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:308 CMP_BOUND`: equivalent, recorded under `tests/mutation_ledger/survivor_triage/`
- `custom_components/heatpump_optimizer/away.py:311 CLAMP_DROP`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:313 CLAMP_DROP`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:313 RETURN_DEL`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:324 BOOLOP`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:325 CMP_BOUND`: `tests/features_dhw.py`
- `custom_components/heatpump_optimizer/away.py:550 GUARD_OFF`: `tests/features_actuation.py`, which killed the same guard under its earlier wording; that pin named the old line and is deleted

## Null control

Houses with nobody away give the same published rows as main in every half hour: `present`, `null_home` (combi store) and `null_home_sep` (separate tank at -3 C). On the previous commit the two checks named under the mutation proof fail and the other seven of the block pass.

## Figures

- Closed loop, tank at the return on main, on the previous commit and now; a `uniform` store needs 51.2 C: 500 l, 3 kW, -10 C outside 44.5, 47.4 and 52.0; 500 l, 2 kW, 5 C 31.2, 49.5 and 53.0; 300 l, 1.5 kW, 5 C 26.7, 50.0 and 53.5; 200 l in silent mode at half power 30.1, 49.2 and 53.2; 300 l, 2 kW, -10 C 37.0, 47.2 and 50.7. The harness, its cases and the full tables are on `probe/pre-t-fix-r13-tank-recovery-3`.
- That last house stays 0.5 C under its need, and 0.2 C with a start 18 h before the return. The plan counts the morning's hot-water draws once the reheat has begun, though nobody is home, and the loop follows the plan.
- The estimate against the tank stepped at the planner's level, 2700 setups: 33 come more than the hour of margin late, with an estimate of 18 h or more each and by 1.3 h at most; at least 369 did with full power in the estimate. 87 more stand at the 24 h limit. The sweep is `est3.py` on the same ref.
- The check's upper bound is 35 %, against the same power; the rows lie 2 to 31 % over. `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` What is left over is the COP, taken at the reheat's end for all of it.
- Three of 56 houses of the first review are cooler at the return than on main or on the previous commit: `combi_real` 54.6 against 54.7 on main, `fast_real` 54.0 against 54.2 and `min_power` 55.2 against 55.6 on the previous commit. Each is at least 3.4 C above its need: the tank was warm earlier and coasts.
- An earlier start costs heat: 0.1 kWh less to 5.9 kWh more a run than the previous commit in these houses.
- Architecture score against the merge base: dS +0.0000. `python3 tools/audit/archscore/score.py --diff 9fdad610b6`

## Red checks

- `mutation`: predicted red until `mutation-autofix` commits the pins of the sites above. The cheaper detector exists and named them before the push: `python3 tools/pr/ci_predict.py --only mutation`, a few seconds in `prepr.sh`. The one site no check can kill is recorded as equivalent.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
