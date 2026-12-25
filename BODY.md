The experiment's gate loses two of its special cases, its start loses one of two copies of the house, and the question "is this gap still one cycle" loses constants and copies. Removal group R12-SIMPLIFY-P06 of the special-cases judge (audit/r12-special-cases-judge b752a0e03207), on P07's head 01919f1c4f, which holds `main` ab7f45c2ad (v11.2.0, batch D1).

### What goes, and what decided it

- **The told-COP term** (`COP_PRIOR_LOG_SD`, its axis in the told half-width, the scaled power path; rows a3 14, 16, 18): it stops no wrong fit. Out: 27 of 512 fits over 10 % wrong, against 26 with it, and 262 fits adopted against 244.
- **The unmetered cap** (`UNMETERED_WEIGHT_CAP`, `SysIdResult.heat_metered`; rows a3 13, 27, 28): it moves no fit in or out, and the mean error after adoption is the same without it (9.457 against 9.460 %).
- **The skip arm of the outdoor term** (a3 19): adding 0 is the same number.
- **The second copy of the house** (a3 43 to 48): the fit is seeded from `HousePlant.of_params`.
- **"No pump model"** (a3 10, 12): `HousePlant.pump` is the plant's parameters always, by default the same defaults the other fields already fall back on.
- **Two copies of "ahead of the clock is no run"** (a3 29, 33): both waits ask `drift.stored_age_seconds`.
- **The buffer tank's own 3 h limit** (`BUFFER_COOLING_MAX_SAMPLE_HOURS`; from the rule of a3 174): it asks `longest_sample_hours`, as the house learners do.
- **The second pairing test in `_record_accuracy`** (a4 r104, r105): the age and the limit are read once.
- **Two spellings of an interval's cost** (a4 r106): `ledger.interval_cost`.
- **The gate that filed no temperature for an experiment's shorter cycle** (a4 r108): the prediction is made over the interval in force. The gate stood there because the refit read every pair at one length, so `heat_loss_refit` now reads each pair at the length it ran.

### Three rows stay, with their numbers

- **The told-outdoor term, `OUTDOOR_BIAS_PRIOR_SD_K` (a3 15, 17).** The judge measured the terms one at a time. With all three out the harness reads **28 of 512** fits over 10 % wrong, one more than the proof allows; with this one kept it reads 27. The extra fit is a timber-slab house with the COP told 20 % too high. It is adopted at a weight of 0.0096 and its house's error goes from 23.08 to 22.64 %, so nothing gets worse in it. All three out also has the lower mean error, 9.06 against 9.20 %. The proof names a count, so the term stays until the orchestrator rules otherwise.
- **`PAIR_MAX_H` (a3 348).** With one floor of 1.5 h for all, a gap of 100 or 120 minutes at a 30-minute interval books none of the energy and fuel it drew, where it books them today (`tests/features_surface.py`, "part 4 settlement through the real cycle"). A user would lose that, so the settlement keeps its 2 h floor. Its limit is now a named argument at each caller and no longer a default (a3 349).

Not touched, and why: the hot-water learner's 6 h (`dhw_learning.py`) also bounds a held episode, is in no row of this group and in none of its files. The wood tank's 1 h is the age of a reading. `DrawRange.learned_max_kw` holds a third copy of the clock test; it is in no row here and is for R12-CLASS-CLOSE-PRODUCT. The carry check in a box reads round 11's roster only, so this and the open ruling on the outdoor term are named here and in the seat's DONE line, not under Forward-carry.

### One thing the judge's reason does not say

"The same two numbers, exactly, in both layouts" holds while the lower floor's learned split is 1. With a learned split, `HousePlant.of_params` holds it and the old seed did not: 0.145 against 0.190 kW/K at a split of 0.5, 0.262 at 1.8. The seed is only where the descent starts. The fitted heat loss agrees to 1e-9 and the weight to 1e-9 from both, at splits of 0.5, 1 and 1.8, on a house as declared and on one losing 30 % more.

### Installs

| setup | here | today |
|---|---|---|
| any house, no experiment, 10 to 120 min interval | the same pairs, energy and cost; the advised refit counts the seconds a cycle ran over its interval, inside its 10 % band | the refit counts the configured interval |
| 60 min interval, experiment running | 11 pairs, each half an hour ahead over half an hour | none; without the gate alone 11 wrong ones |
| 30 min interval, experiment running | 11 pairs, half an hour ahead | the same |
| experiment, one zone, no heat meter (400 of the 512) | 172 adopted, error after adoption 9.66 % | 160, 9.93 % |
| experiment, one zone, heat meter (112) | 90 adopted, 7.52 % | 84, 7.76 % |
| experiment, two floors, split learned or not | the same fitted heat loss; adopted by the gate without the COP term. The judge's harness has no two-floor house: `tests/features.py`'s sweep R9-P5 runs both layouts, told a COP wrong by 2 %, and none is adopted outside the bar | the gate with the term |
| several zone groups | refused by name | the same |
| plant with a part-load derate | its own law, both ways | the same |
| buffer tank, 30 min interval, a gap of 1.5 to 3 h | no standing-loss sample | one sample over a gap no cycle watched |
| interval above 72 min, buffer tank | a cycle of 1.25 intervals is a sample | the same, up to 3 h |
| experiment stamped ahead of the clock | is no run | the same |

Setups were not run in closed loop: no line of the solver, of a write or of a price changes. What can differ is the heat loss learned from an experiment, which is what the 512 fits measure.

## Head

3b9ffbc5b0c51ccdf1844baa14565500b3113419, on P07's 01919f1c4f, 2026-12-25T23:10:12Z. To read this group alone: `git diff 01919f1c4f 3b9ffbc5b0c51ccdf1844baa14565500b3113419`. The brief names P07 at 44b614ca70; its seat has since merged `main` into it, and that head is taken here.

The figures below were read on 2ed1f75f42, `main` ab7f45c2ad merged into P07's 44b614ca70, against this group's commits on it. P07's later commits change tests only, and the five modules of this group are the same bytes at this head.

Prepr, scoped (the code and closure steps skipped by ruling).

## Mutation proof

27 edits of the added lines, by hand, each on a copy of the tree against the script that pins it: all 27 are killed. The sites under Unpinned sites are among them, but for one that is equivalent. One (the inverse part-load law's return) lived at first and got a check. The four that carry the claims:

- the refit back at one length for every pair: "the refit reads each pair at the length it ran" is red
- the prediction back over the configured interval: "an experiment's half-hour cycles on a 60 min install pair the plan half an hour ahead" is red
- the pairing guard off: the flow bias folds a gap and a re-run, red
- the outdoor offset taken out of the told path: the half-width check D3-s1-03 is red

## Null control

- The judge's harness at 2ed1f75f42 repeats the judge's figures: 26 of 512 with the terms in, 27 without the COP term, 26 without the outdoor term, 26 without the cap.
- A 60-minute install without an experiment pairs an hour ahead, and a 30-minute one with an experiment half an hour, before and after.
- With hourly pairs alone, the refit gives the same scale as with half-hour pairs among them (1.2 within 0.002).
- `tests/golden.py` is green with no claim: no plan moves.

## Figures

- 512 fits, 27 over 10 % wrong, 262 adopted, error after adoption 9.20 % on the mean against 9.46: the judge's sysid harness (sha1 e7cf2ea468dd3b0ec5f2dc228a0f6bab616bb244, on audit/r12-special-cases-a3, in the folder sysid), run mode, five seeds, a 30-minute cadence. It names the removed constants, so at this head it reads them with a default; the arms "out" then change nothing
- the same harness with this head's outdoor term set to 0: 28 over 10 %, 266 adopted, 9.06 %
- the installs' pairs, the refit, the seeds and the part-load inverse: `python3 tests/features_model.py`
- lines and branches: 36 lines and 15 branches fewer in the five modules, against 2ed1f75f42 (lines from git's own count, branches from the syntax tree)
- structure, three rows lower (`class_excess_loc` 15593 to 15578, `max_class_loc` 6818 to 6806, `module_excess_loc` 20062 to 20018) and none raised: `python3 tests/structure.py`
- Architecture score: dS +0.0006 IMPROVES (`coord_footprint` 2482 to 2481): `python3 tools/audit/archscore/score.py --diff 01919f1c4f HEAD`; no counted metric rises
- typing, with mypy 2.4.1: 9 of 9: `python3 tests/typing_ruler.py --mypy`
- scoped suites: green one by one: `features.py`, `features_model.py`, `features_surface.py`, `features_plan.py`, `features_cycle.py`, `features_actuation.py`, `features_inputs.py`, `features_dhw.py`, `guard_pins.py`, `golden.py`, `optimality.py`, `backtest.py`, `validate.py`, `solar_alignment.py`, `boost_drift_replay.py`, `arch_score_head.py`, `assistant.py`, `block_duty.py`, `boost_duration.py`, `class_ratchet.py`, `config_flow_steps.py`, `manual_plan.py`, `plan_view.py`, `doc_claims.py`, `harness_headers.py`, `env_drift.py`, `wood_advisor.py`, `card.mjs`, `card_drift.mjs` and the rest of the scope but for the scripts under Red checks. After the first commit only tests, ledger rows and three lines of `sysid.py` that spell the same call for the type checker changed; the suites those reach were run again

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:8973 GUARD_OFF`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8975 BOOLOP`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8975 GUARD_OFF`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9035 GUARD_OFF`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9046 GUARD_OFF`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9194 GUARD_OFF`: killed by hand by `tests/features_plan.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9204 CLAMP_DROP*2`: killed by hand by `tests/features_plan.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:247 CMP_BOUND*2`: killed by hand by `tests/features_surface.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:247 GUARD_OFF`: killed by hand by `tests/features_surface.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/ledger.py:383 GUARD_OFF`: killed by hand by `tests/features_surface.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/ledger.py:385 RETURN_DEL`: killed by hand by `tests/features_surface.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:436 RETURN_DEL`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:440 RETURN_DEL`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1430 CLAMP_DROP`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1433 CMP_BOUND`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1433 GUARD_OFF`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1470 GUARD_OFF`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1496 CMP_BOUND`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1496 GUARD_OFF`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1498 RETURN_DEL`: killed by hand by `tests/features_actuation.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1945 GUARD_OFF`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/sysid.py:1955 RETURN_DEL`: equivalent, the last line of its function returns what falling off it returns; triage by the ledger
- `custom_components/heatpump_optimizer/sysid.py:2726 RETURN_DEL`: killed by hand by `tests/features_model.py` (Mutation proof); pinned by `mutation-autofix`

## Red checks

- `tests/stress.py`: one red on this box, "no scenario exceeds its own recorded cost by the budget factor", for `winter/tariff+cycle` and `winter/tariff+pv+cycle`: 279 and 293 times the reference solve here, 287 and 316 at 2ed1f75f42, against 207 and 212. This diff holds no line a solve runs. Cheaper detector: none; the sweep is the detector.
- `tests / mutation`: the added lines carry no pin yet; each is listed under Unpinned sites. Cheaper detector: `tools/pr/ci_predict.py`, which named them here.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
