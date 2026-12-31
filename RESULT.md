Fix review: merge 84450037e0c42a82b28f0fca24a183a68dc6c209

Nothing blocks. Both blocking points of the first review are closed. The rule makes the plan better, or no worse, on average for the set-ups I measured, with one small exception (note 1). It trades one kind of weather for another (note 2).

## The two earlier blocking points, by my own run of the first review's harness

1. **Wind: closed.** In all six solves base and head are the same: 0.697, 0.545 and 0.444 kW at 8, 4 and 0 m/s, with and without a thermometer. Lowest room in the true wind: 19.42, 19.44 and 19.45 C.
2. **Tests: closed.** "Judged at midnight" and "25 m/s past the end" each fail 5 of 394 checks. Six more mutants also fail (never ended, always fades, calm past the end, a live forecast repeats too, one day too many, no guard for a short forecast). The unchanged tree passes. Eight of the builder's 15 mutants were run, not all.

The 400-weather table reproduces the builder's figures. 38 of 40 cells are better; the two worse ones are the windy site 1 h after the end (10.38 to 10.81 % and 10.49 to 10.84 %).

## The lower figure: explained, and inside the limit

One zone, thermometer, a swing of 5 C either way: 19.20 before, 18.96 now. The plan has the same hash as the one made from a forecast that still covers that weather, for one and for two zones. The comfort floor at that step is 18.50 C, so the smallest margin is 0.46 C (two zones: 0.74 C). The old plan used 0.475 kW, the new one 0.243.

## Null control

- A forecast that has not ended: 18 of 18 set-ups identical in every plan input and series (one and two zones, with hot water, with and without a thermometer).
- The first review's 77 cases: 56 identical. The other 21 all have an ended forecast.

## The rule under attack

| Case | Result |
|---|---|
| Forecast of 12 h | Without a thermometer the same as main. With one, the reading now holds instead of fading: no difference beyond chance at 1 and 12 h, better at 48 h |
| Forecast of 30 h | Better or no different |
| Gap of 8 h inside the last day | Better or no different in five of six cells. Worse with a thermometer at 12 h (11.6 to 14.4 %) |
| Gap of 8 h just before the last row | That row counts as 9 h wide, as on main. Better or no different |
| Clock change, both ways | The day is counted in absolute hours, so sun and night stay in place |
| One row, 6-hour rows, stamps without a zone | As intended |

Notes

**1. A house without a thermometer where day and night are about equally warm gets a slightly worse plan.** The builder's table has no such site; its smallest swing is 2 C either way. Mean demand error over 1 to 72 h after the end, 500 made-up weathers per age and the same ones on both trees:

| Swing either way | Thermometer | Before | Now | Difference (2 standard errors) |
|---|---|---|---|---|
| 0 C | no | 13.5 % | 14.4 % | +0.9 (0.4) |
| 1 C | no | 13.8 % | 14.4 % | +0.6 (0.4) |
| 2 C | no | 14.6 % | 14.4 % | -0.2 (0.4) |
| 0 C | yes | 11.6 % | 10.6 % | -1.0 (0.4) |
| 1 C | yes | 11.9 % | 10.6 % | -1.2 (0.5) |
| 2 C | yes | 12.5 % | 10.6 % | -1.9 (0.5) |

I read the general rule strictly here and still do not block. The loss is under one point, the lean is towards more heat and not less, and 16 solves per set-up show no colder room at such a site beyond chance. With a thermometer, the first hour after the end is worse at these sites (8.5 to 11.3 % at no swing) and from 12 h on it is better. The worst 6 hours fall about 2 points shorter at no swing, with and without a thermometer.
Carry: #4742

**2. A weather change just before the end is a trade.** The last 6 hours of the forecast turn 8 C colder or milder. One solve each, 16 weathers per line, the plan then run for 24 h without a new one. Lowest room, and degree hours under the comfort floor:

| Zones, thermometer | Turned colder and stays: before | now | Milder hours, then over: before | now |
|---|---|---|---|---|
| 1, no | 19.0 C, 0.9 | **16.7 C, 9.8** | 17.1 C, 7.0 | 18.2 C, 1.1 |
| 2, no | 19.1 C, 0.7 | **17.0 C, 9.4** | 17.3 C, 7.5 | 18.5 C, 0.8 |
| 1, yes | 19.4 C, 0.0 | 18.8 C, 1.3 | 17.9 C, 2.8 | 19.0 C, 0.6 |
| 2, yes | 19.4 C, 0.0 | 19.2 C, 1.4 | 17.9 C, 3.1 | 19.1 C, 0.3 |

Main is right when the last hours stay, the new rule when they pass. In ordinary weather the hours under the floor do not differ beyond chance in any set-up. A real house plans again from the measured room, so it falls less than this; I did not measure how much. A follow-up worth measuring: without a thermometer, shift the repeated day so that it ends on the last row's level.
Carry: #4742

**3. A storm in the last day is repeated.** If it was over before the end, the plan asks for 18 to 21 % too much heat; main was about right. If it began 6 h before the end and stays, the plan is 14 to 16 % short; main was about right. A cold snap that filled the whole last day and is over: with a thermometer the error falls from about 37 to 11 %, without one it is the same.
Carry: #4742

**4. One check name says more than the code does.** "A house without a thermometer has no less heat planned than on the last row" holds for steady weather, which is what the check tests. The builder's limits say so too.
Carry: dismissed: wording only, the check itself is right

## The join

- `git merge-tree` finds no conflict with main d031a145ef. The merge driver settles `tests/structure_budgets.json`; `structure.py` passes there.
- The scoped gate on the join with main 1af297f6c8 (tree fa641387ef): 41 script calls pass, `stress.py`, `harness_headers.py`, `entities.py` and `env_drift.py --all` among them, and one fails: `typing_ruler.py`, because of this box and not of the commit (next point). `golden.py` ran as `env_drift.py`, in drift mode.
- **`typing_ruler.py` fails the same way on plain main d031a145ef without this commit:** 29 errors, all in `config_flow.py`, `services.py`, `assistant_flow.py` and `repairs.py`, which this commit does not touch. It passes on the commit itself and on its base. Cause: this box still has `homeassistant-stubs` 2026.9.3 installed, which main's lock no longer names. In a copy of the environment without that package both plain main and the join pass. Every box with the old environment will show this red until it is rebuilt.
- Main moved to d031a145ef during the review, by one line of `.github/workflows/hassfest.yml`. On that join I ran `structure.py`, `features_inputs.py` (394) and 22 of the shorter scripts; all pass, `typing_ruler.py` in the environment without the old package.
- One extra run of `entities.py` of mine failed one check on cached bytecode, because I had switched bytecode off there. The gate's own run passes.
- The three budgets fall by 8 because a five-list loop became one transpose. That is a real shortening, and no budget is raised.
- `VERSION`, the manifest, the notes, the goldens and the claim files are untouched.
- Main has since moved to 2362d358c0; it still merges without a conflict, and I ran nothing on that join.
Carry: dismissed: the one red comes from this box's environment

## Commands

From a checkout root: `row1.py cases|solve|skill live|skill none`, `more.py plans|null`, `floor.py`, `rv.py live|none`, `lowswing.py live|none 500`, `rooms.py live|none 16`, `SEED=900 rooms_even.py live|none 16`, `my_mutants.sh`. The gate: `GATE_SCOPE=auto GATE_JOBS=3 GOLDEN_MODE=drift GOLDEN_REF=origin/main ./tests/run.sh`.
`row1.py` is the first review's, `more.py` and the mutant list are the builder's, the rest is mine.

## Not run, and limits

- No CI has run on this commit, and there is no pull request or body, so the body checks and red history were not read.
- The architecture score was not taken before and after by me; `arch_score.py` and `arch_score_head.py` pass on the join.
- The weather is made up. It shows which way an error goes, not its size at a given place. The solves use one house and one price curve.
- No run lets the house plan again as the hours pass.
