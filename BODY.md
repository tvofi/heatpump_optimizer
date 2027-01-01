Two causes, a commit each, and two more from the review. **First:** after its first sample the emitter learner replaced the figure the plan used, the nameplate's, with its own base, the strength sized on the house's configured loss. The sample's content hardly mattered: one that agreed with the plan still cut a radiator house's planned emitters to an eighth, and the plan asked for far too much heating. The learner now starts at the nameplate's figure, so the first samples move the figure in use by what they carry evidence for. First release with the fault: v11.3.4.

**Second:** the sample itself could be false. Where nobody observes the pump's duty, the learner read the plan's split as an observation: heat a meter read while only the plan said hot water counted as none put into the store, and the window closed on a draw far too low. In a house whose meter covers 0.7 of the draw, four such windows left the emitters at 0.30 of what they give, with the first repair in place. Now that reading is no answer, and the window is dropped.

Closes #5067. Group: R13-HOTFIX-LIVE-1.

**What changed for the first, in the one place that owns it (`emitter_learning.py`)**

- The start. Each zone's prior is the nameplate figure over its first value (`ZoneSpec.start`), not 1. Everything commit 975917cacc5 solved stays: strengths by zone, the store's balance, the day windows, the one-time seed, the year's forgetting. The first value stays the unit a strength is counted in.
- The uncertainty. 0.7 is now relative to the start, as its comment already said, and the allowed range is widened to hold the start and what lies beyond it.
- The bend. The plan runs the nameplate on a straight line and a learned radiator on the 1.3 power. That was a second jump in the same step. The learner publishes its evidence, 0 to 1, in the existing `emitter_evidence`, and the bend comes in by that part. An agreeing sample therefore leaves the output at its own water temperature where it was.
- A sample that reads far less than expected. The draw model's 15 % error is taken of the larger of measured and expected, so one low sample moves the figure most of the way but never all of it.
- Zone groups: learned on the straight line the plan runs them on, from the share the plan gives them. An old record's samples were read by the bent law, so the load divides them by that law's factor at the record's own mean temperature over the room. A record learned from daily use alone holds no such mean and is read at 10 K, the excess of 31 degC water: right there, about 17 % low where the water was 40 degC and 27 % where it was 50, and for weeks, as the old days wear off slowly. The review priced one golden day with such records: at most 1.2 % over a plan that knows the house.

**What changed for the second.** `heat_energy.store_heat_kw` owns what a reading put into the store, beside `space_heat_kw`, whose whole-unit rule it uses: no heat from a standing pump whatever the plan says, none from one seen on hot water alone, the reading where space heat alone was served, and no answer for the rest. An open store window without an answer is dropped, also beside a heat meter. The day windows use no pump heat and go on. An installation with no entity for the pump's mode still learns from the intervals its plan calls space heat: that split is the command the integration gave, and every other learner takes it by the same rule. It can still be wrong where the pump makes hot water on its own.

**A store that already holds samples** needs no reset, with one exception below. The old record is the old prior plus the samples; the load takes the old prior out, puts the new start in and keeps every sample. Of an old record's samples the first is weighed as a low sample is now. A record with one sample comes back to the plan's figure or part of the way from it, one with many keeps what it learned. A record seeded from the earlier evidence keeps its seed. A new key, `seed_position`, marks the moved record, so it is moved once.

**For the release note:** one kind of record is dropped once at the update and learned anew from the plan's figure: one kept beside a heat meter in an installation with no entity naming the pump's mode or duty. It may hold the false windows of the second cause, and nothing in it tells them apart. A seed in such a record goes with it.

Alternatives not taken: publishing only after a number of samples delays the jump; starting the plan at the first value changes every house without learner data; blending the two bases at publication lets a sample that agrees with the plan still pull the figure away.

## Head

51faa806ace7283fed1ef5d0ad53b10b0d581cd1

The review approved a5fa9adf3dba1f848e66fa7f399e08e002a861b0; the head adds ledger files only.

## Mutation proof

By hand, `_start_scale` answering 1 as before the repair: 16 of the 25 emitter checks this diff adds go red in `tests/features_model.py`, among them "one sample that agrees with the plan leaves every house's emitters giving what they gave, and learns (#5067)". The same checks run against the unmodified tree at 2c64fe34c4503cd03de6a694d60c81cb6c48ed44: the first six fail there, among them the agreeing sample, the quarter house and the hot water only the plan names, before the script stops at a function that tree lacks.

`python3 tests/mutation_table.py --scope changed --base 2c64fe34c4503cd03de6a694d60c81cb6c48ed44 --pin-killed`, with the three scripts that reach these lines as drivers (`--scripts tests/guard_pins.py,tests/finite_boundary.py,tests/features_model.py`): 51 of 57 sites killed and pinned. The same with `--max 0` passes.

## Unpinned sites

None without a disposition. Six survivors on four lines of `custom_components/heatpump_optimizer/emitter_learning.py` are triaged as `gap`, due 2027-01-31. Each can be killed by a small check; none was written because the review had frozen the code.

- `_start_scale` CLAMP_DROP: a start past its bounds.
- `_moved_start` CMP_BOUND: an expected draw of exactly 0.
- `_parse_matrices` CMP_BOUND: a start exactly on its bound.
- `EmitterLearner.evidence` CLAMP_DROP: evidence under 0 by rounding.

## Null control

- Without learner data nothing is published and the plan is the unmodified tree's: the before columns of `emitter_first_sample.py` are the same at both ends, and `GOLDEN_MODE=drift` names no drift.
- No valve: the learner stands still, and the columns are equal before and after.
- Many agreeing samples: an old store of 200 windows at 0.4 of the nameplate gives 0.742 kW/K in a one-zone radiator house, 0.719 before this change; a floor house 0.534 at both ends.

Two zones: the total is kept (4.38 kW against 4.32), the split between the floors is not where the samples never decided it. Radiators above and floor below read 0.297/0.320 kW/K after the update and 0.166/0.446 before. The old split leaned on the old prior, and the synthetic house has the plan's split.

## Figures

One sample that agrees with the plan, kW/K by zone and planned electric kWh of one fixed day, `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/emitter_first_sample.py`, and `--tree` with a checkout of 2c64fe34c4503cd03de6a694d60c81cb6c48ed44 for the unmodified tree:

| house | no sample | one sample, unmodified tree | one sample, this head |
|---|---|---|---|
| two zones, radiators/floor | 0.533/0.800, 27.5 | 0.077/0.576, 30.0 | 0.558/0.866, 28.8 |
| two zones, radiators/radiators | 0.533/0.800, 13.5 | 0.079/0.122, 50.5 | 0.598/0.947, 11.4 |
| two zones, floor/floor | 0.533/0.800, 30.0 | 0.290/0.536, 30.0 | 0.530/0.793, 30.0 |
| two zones, fans/floor | 0.533/0.800, 27.5 | 0.119/0.564, 30.0 | 0.534/0.801, 27.5 |
| one zone, radiators | 1.333, 19.2 | 0.217, 30.3 | 1.641, 20.0 |
| one zone, floor | 1.333, 30.0 | 1.212, 30.0 | 1.300, 30.0 |
| one zone, fans | 1.333, 19.2 | 0.356, 30.0 | 1.361, 19.4 |
| one zone, radiators, smart valve | 1.333, 19.2 | 0.217, 30.3 | 1.641, 20.0 |
| one zone, radiators, two stores | 1.333, 19.2 | 0.217, 30.6 | 1.641, 19.2 |
| one zone, radiators, combi | 1.333, 19.2 | 0.217, 30.3 | 1.641, 20.0 |
| one zone, radiators, no valve | 1.333, 46.1 | 1.333, 46.1 | 1.333, 46.1 |
| two zones, no valve | 0.533/0.800, 55.3 | 0.533/0.800, 55.3 | 0.533/0.800, 55.3 |

The radiators' figure is stated at 30 K over the room and rises by up to a quarter here because the sample was taken at 10 K, where the bent law gives less: the output at the sample's own temperature moves by 4 % or less in every row. The plan does move with it, most in the two-radiator house (13.5 to 11.4 kWh).

- An old record of a house with zone groups, modelled over true heat after the update, where 1 is right: 1.00 after 1, 10 and 200 windows that agree with the plan, 1.02 after 200 in a house of a quarter of the nameplate. Without the conversion: 1.13, 1.25, 1.29 and 1.16. From the check "a record of a house with zone groups" in `tests/features_model.py`.
- A house that gives a quarter of the nameplate's heat, one-zone radiators, kW at the sample's temperature after 0, 1, 2, 3, 5, 12 and 40 samples: 13.33, 5.82, 4.14, 3.71, 3.53, 3.47, 3.42, where the house gives 3.33. `--truth 0.25 --samples N --no-plan`
- The cost of a nameplate four times too strong on the first day, before any sample: the plan buys too little. One-zone radiators 19.2 kWh where a model that knows the house buys 30.0, the coldest quarter-hour 17.87 against 18.65 degC; two floors of radiators 13.5 against 30.0 kWh, 17.56 against 18.72 degC, 0.7 K on the day's mean. Floors alone: no difference. Null, `--truth 1`: none in any house. `--first-day --truth 0.25`. This change does not shorten that day; the first sample is the first thing that can.
- Architecture score, `python3 tools/audit/archscore/score.py --diff 2c64fe34c4503cd03de6a694d60c81cb6c48ed44`: dS +0.0000, no metric moves
- No budget raised, `class_excess_loc` 13989 to 13985: `python3 tests/structure.py`
- Scoped gate: `GATE_SCOPE=auto GOLDEN_MODE=drift` at a5fa9adf3dba1f848e66fa7f399e08e002a861b0, rc 0: 43 scripts passed, 3 scoped out, no golden drift to claim

## Root cause

Both causes: state (c), the process was followed and did not give the intended result. The learner had checks for its store, its bounds and its publication, and none that asked whether a sample that agrees leaves the plan alone. The cheaper detector is that check, added here over seven houses; it runs in seconds within a script the gate already runs. For the second, `Attribution.observed` was there to be asked and the learner's own copy of the rule did not ask; its pins passed objects without that field. They now pass the real type, and the copy is gone.

## Red checks

none

## Forward-carry

- `custom_components/heatpump_optimizer/emitter_learning.py` `_carry_slabs`: the learner takes a floor to stand 1.5 K over the room at its first reading. A floor that is warmer makes an agreeing sample read low: at 4 K, one-zone floor heating gives 7.47 kW after one sample where the plan had 9.33 (`--slab 4`). A second fault, named and not repaired here. Carry: R13-HOTFIX-LIVE-1
- `custom_components/heatpump_optimizer/emitter_learning.py` `EmitterLearner.evidence`: the evidence is one number for the house, so a sample also bends the radiators of a zone it said little about. One agreeing sample moves heat between the floors of a house with radiators above and floor heating below, while the total holds. Carry: R13-HOTFIX-LIVE-1
- `custom_components/heatpump_optimizer/heat_energy.py` `HeatEnergyMeter.booked_dhw_share`, `served_space_alone` and `interval_space_heat_kw`, and `custom_components/heatpump_optimizer/thermal_learning.py` `_fold_cop_evidence` and `fold_flow_lift`, read the split without asking whether it was observed. `emitter_learning.py` does not ask `unplanned_charge` either: a pump that makes hot water on its own while the plan says space heat makes a sample read high. Carry: R13-HOTFIX-LIVE-1
- `custom_components/heatpump_optimizer/emitter_learning.py` `_old_law`: the 10 K above is assumed, since the record holds no water temperature. Dropping such a record once would be right again after about ten days, with the nameplate until then. Carry: R13-HOTFIX-LIVE-1
- `custom_components/heatpump_optimizer/emitter_learning.py` `_load_learner`: a damaged zone-group record with a negative `excess_sum` gives strengths that are no number. No release writes one; `max(0.0, esum)` in the call of `_old_law` closes it. Carry: R13-HOTFIX-LIVE-1
- `tests/features_model.py`, the check of every record shape: all its records stand at 31 degC water, so no check fails if the record's own excess is ignored. One record at 41 degC closes it. Carry: R13-HOTFIX-LIVE-1

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
