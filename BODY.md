When the weather service stops answering, the plan goes on from the last forecast it holds. Once that forecast had ended, each step read its last row, so a last row at noon or at night stood for the whole plan, and an earlier repair dropped the wind. Now each step reads the same hour of the forecast's last whole day, for temperature, wind, rain, sun and humidity alike. A thermometer sets the level over that day's swing. A forecast shorter than a day keeps its last row. `plan_step.read_instants` owns the rule. A forecast that still covers the plan gives the same plan as before.

Measured for #4742, which stays open. On 400 made-up weather runs per kind of site, 38 of 40 cells of the demand error are better; the windy site one hour after the end is worse by under half a point.

What it trades, from the review:
- A house without a thermometer, where day and night are about equally warm, gets a demand error under one point higher. Carry: R13-INTAKE-R12-RESIDUE
- Without a thermometer, weather that turns colder in the forecast's last hours and stays cold gives a colder room than before; weather that turned mild and passes gives a warmer one. A house plans again from its measured room, which no run here does. Carry: R13-INTAKE-R12-RESIDUE
- A storm in the last day is repeated. Carry: R13-INTAKE-R12-RESIDUE

## Head

7d91f77b2e28fa633bd6153bbb264e72d1d08ebc

## Mutation proof

Judged at midnight, and a wind of 25 m/s past the end, each fail 5 checks of `tests/features_inputs.py`. So do the other 13 of the builder's 15 mutants; the review ran eight of the 15 itself. The unchanged tree passes.

Line reverts, each run with `tools/audit/seat/mutant_run.py --probe` against `tests/features_inputs.py`, green on the head and on an inert edit:
- `custom_components/heatpump_optimizer/coordinator.py:271` LINE_REVERT: killed
- `custom_components/heatpump_optimizer/coordinator.py:4854` LINE_REVERT: killed

## Null control

A forecast that has not ended: 18 of 18 set-ups (one and two zones, with hot water, with and without a thermometer) have every plan input and plan series identical at base and head. Of 77 earlier cases 56 are identical; the other 21 all have an ended forecast.

## Figures

- the tests of the rule: `python3 tests/features_inputs.py`
- the structure budgets: `python3 tests/structure.py`

The demand errors come from the harnesses beside the result on `refs/heads/probe/pre-t-fix-r13-stale-forecast-wind`, and the review's on `refs/heads/probe/pre-t-review-r13-stale-forecast-wind`.

## Architecture score

dS +0.0000. Three structure budgets fall by 8, because five loops over the forecast's columns became one transpose; none is raised.

## Red checks

mutation: the five new sites had no disposition; they are pinned now, and `tests/mutation_table.py --scope changed --max 0` reports 0 unpinned.

## Unpinned sites

None is left. The diff added five sites in `plan_step.py` `read_instants`, and `tests/mutation_table.py --pin-killed` recorded each as killed:
- BOOLOP 7fe7b9d0: killed by `tests/features_inputs.py`
- GUARD_OFF 7fe7b9d0: killed by `tests/features_inputs.py`
- CMP_BOUND 22d28486: killed by `tests/features_inputs.py`
- GUARD_OFF 22d28486: killed by `tests/features_inputs.py`
- RETURN_DEL aa399f14: killed by `tests/typing_ruler.py`

## Forward-carry

The three trades above, held by their group in `dev/programme/rosters/wave-r13-groups.json`. Carry: R13-INTAKE-R12-RESIDUE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
