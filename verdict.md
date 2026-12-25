Fix review: merge 8ce175257bdc10b1edb7c1b06876b5679939e7e1
pending-ci: gate

First review of R12-SIMPLIFY-P01, read against main 381da76e and the judge's group P01 (b752a0e03207, `decisions.tsv` rows P0186 to P0189). No blocking finding.

**The removal is right and complete.** `_is_falling` with its four limits is gone, and the settle window is one comparison: half an hour after the charge ends. No constant, branch or option is added. Nothing in the code, tests, tools or docs still describes the old rule. No supported house gets worse beyond the null spread.

## Measured at both ends

| check | base | head |
|---|---|---|
| audit part a5's `dhw_settle.py`, 32 cells: draw booked that nobody drew | 0.40 K, all in one cell | 0.00 K |
| the judge's `dhw.py`, section A: a real draw, 32 cells | - | every cell the same as base |
| the same, section B: a mixing dip and no draw, 24 cells | - | 5 cells lower, for example 0.57/0.95 K to 0.12/0.47 K; none higher |
| all 57 golden plans, `env_drift.py --all` | - | no drift, no stale fixture, no claim needed |

Both audit scripts call the removed function. I ran copies that call it only where it exists.

## Houses, in a tank of my own

I built a tank with 35 days of random draws, charges, mixing dips and sampling jitter, and fed it to the shipped learner at both ends. 28 kinds of house: refresh every 10, 15, 30 or 60 minutes; with and without a dip; a tank lifted soon after the charge by sun or wood; a charge that ends inside the evening draws; coarse probes; 120 to 600 L; slow mixing; extra refreshes between.

- **At 30 and 60 minutes nothing changes in any run.** 30 minutes is the default. A refresh lands a moment after the half hour, so the window has closed at both ends.
- **At 10 and 15 minutes the change is small.** I repeated the five rows with the largest or likeliest change in 48 runs each. The energy booked falls by 0.3 % or less. The heaviest-day figure the planner reads falls by 0.012 kWh at most on average, and the learned hours shift by less than a tenth of the null spread. Redrawing only the sampling jitter moves the same figure by 0.04 to 0.13 kWh (standard deviation).
- **The largest single run** falls by 0.18 kWh, against 0.35 kWh from jitter alone in the same row. The direction is one-sided: a real draw in the second quarter of an hour can be cancelled by a later rise. It stays far inside the null spread.
- **Not run:** a closed loop with a bill per row. The learner's figures are the only way this change reaches a plan, and they move by less than their own noise.

## Matrix

| row | why it is served |
|---|---|
| no hot water, or no tank probe | the learner is not run; golden plans unchanged |
| separate tank, every refresh the form allows (10 to 120 min) | measured above; 120 min follows from 60, as both are past the window |
| combi store, every type | the coordinator does not run this learner for a combi store (`coordinator.py:6147`), so it stays as today |
| charge read from a heat counter, no flag | uses the constant itself, still 15 minutes; its checks pass unchanged |
| space heating with no hot-water flag | the window never opens |
| zones, emitters, valves, heat sources, cooling | not read here |

## Mutation proof

Six faults of mine, each in a copy of its own, with an unchanged copy green.

| fault | caught by `features_model.py` |
|---|---|
| `<` for `<=` | yes |
| window of 15 minutes | yes, two checks |
| window of 45 minutes | yes |
| never settling | yes, two checks |
| always settling | yes |
| the caller always passes "did not start heated" | no, by `features.py`, three checks |

## Suites at this head

`features.py`, `features_model.py`, `features_inputs.py`, `entities.py` (all 3356 checks) and `structure.py` pass. The full gate and the mutation table are CI's and were not run here. `VERSION`, manifest, notes, golden files, claim files and budgets are untouched. It merges with main 659aa761a9 without a conflict.

## Notes

- Note: body-matrix: the body lists "external-station combi" as a house where the flagged charge is covered. The test calls the learner directly there; the product never does. The row should read "stays as today".
  Carry: dismissed: wording of the body only, the behaviour is unchanged
- Note: size-of-gain: the 0.40 K and the largest cells need a refresh every 5 minutes, or one exactly on the half hour. The form allows 10 minutes and up, so for users the gain is mostly the simpler rule. At the default refresh a late mixing dip is booked as before.
  Carry: dismissed: same as on main, not made worse here
- Note: constant-name: `DHW_CHARGE_SETTLE_HOURS` is 0.25 while the settle window is twice that. The fixer's reason holds, since the heat-counter path reads the constant too and raising it would change that path. The comment says so.
  Carry: dismissed: no behaviour depends on it

My tank is `ev/tank_weeks.py`, mine and not the finder's: `python3 ev/tank_weeks.py <tree>` prints one line per run, and `ev/paired.py <base output> <head output>` compares them. The repeats use seeds 4 to 27.
