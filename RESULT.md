Fix done: 84450037e0c42a82b28f0fca24a183a68dc6c209

Commit: 84450037e0c42a82b28f0fca24a183a68dc6c209 on refs/heads/handoff-wip/r13-stale-forecast-wind, one commit on main 1a7fac2950, without ab997709dd.
Base for the harnesses: 9fdad610b6. Harnesses in `harness/`, figures in `results/`, run from a checkout root.

## What the plan does now

Once the held forecast has ended before the plan's first step, each step reads the same hour of the forecast's last whole day. That holds for all five columns alike: temperature, wind, rain, sun, humidity. A thermometer then sets the level for the whole plan, over that day's swing, and no longer fades into a forecast that has ended. A forecast shorter than a day keeps its last row, as before. `plan_step.read_instants` owns the rule.

**This is not the repair the review named as likely** (keep the last row's wind). I built that first and measured it: with a thermometer at a site with a big daily swing its demand error rose from 13.9 to 18.4 % at 6 hours after the end and from 12.2 to 19.3 % at 12, so a set-up got worse. It also leaves a last row with sun shining all night.

## The review's points

1. **Wind (blocking): repaired.** The reviewer's six solves are the same at base and head: 0.697, 0.545 and 0.444 kW at 8, 4 and 0 m/s, with and without a thermometer, lowest room in the true wind 19.42, 19.44 and 19.45.
2. **Tests (blocking): repaired.** Judged at midnight and 25 m/s past the end now both fail. The checks run at 14:00 with the real midnight and offset. 15 of 15 hand mutants fail (`results/mutants.txt`, arm `none` is the unchanged tree and passes). Without the repair 5 of 394 checks fail.
3. **First half day (note): repaired too.** See the table.

## 400 made-up weather runs per line, mean over 1 to 72 h after the end

| Site | Thermometer | Demand error before | now | Lean before | now |
|---|---|---|---|---|---|
| calm | yes | 13.8 % | 10.2 % | +0.4 % | +0.1 % |
| big daily swing | yes | 16.6 % | 7.4 % | +0.2 % | +0.2 % |
| usual | yes | 14.5 % | 11.0 % | +0.6 % | +0.3 % |
| windy | yes | 12.3 % | 10.4 % | +0.7 % | +0.6 % |
| calm | no | 16.4 % | 14.2 % | +0.5 % | +1.2 % |
| big daily swing | no | 19.4 % | 9.8 % | +0.2 % | +0.6 % |
| usual | no | 17.0 % | 14.8 % | +0.7 % | +1.4 % |
| windy | no | 13.8 % | 13.0 % | +0.7 % | +1.2 % |

Of the 40 single cells, 38 are better. The windy site at 1 h is worse: 10.38 to 10.81 % with a thermometer, 10.49 to 10.84 % without. The temperature error is lower in all 40.

## One and two zones, with hot water (`more.py`)

- Steady weather, calm, 4 and 8 m/s, with and without a thermometer: 12 of 12 plans identical to before.
- A day with a swing of 5 C either way and sun, 4 m/s, lowest room in the true weather:

| Zones | Thermometer | Before | Now |
|---|---|---|---|
| 1 | no | 18.52 | 18.96 |
| 1 | yes | 19.20 | **18.96** |
| 2 | no | 18.63 | 19.24 |
| 2 | yes | 19.17 | 19.24 |

**One figure is lower, for the reviewer to weigh.** One zone with a thermometer ends 0.24 C colder than before. All four plans now carry the same hash as the plan a working forecast of that weather gives, so 18.96 is what the planner chooses when it knows the weather; the old plan used 0.475 kW against 0.243.

- **Null:** a forecast that has not ended, 18 set-ups, every plan input and plan series: 18 of 18 identical, bit for bit. The reviewer's 77 cases: 56 identical, the other 21 all have an ended forecast.

## Limits

- "Never less heat than before" holds without a thermometer in steady weather and on average. It cannot hold in every single case: where the last row is windier or colder than the day before it, the plan now asks for less.
- The made-up weather has a regular daily swing, which favours a rule that repeats a day.
- Beside this function, `current_weather` still reads calm and dry past the end, and `_current_humidity` the nearest row. The plan does not read them; not changed.

## Checks

- `tests/structure.py` passes. Three budgets fall by 8 each; none is raised. Architecture score dS +0.0000. The D5 and D6 text caps hold; `scopes.json` is untouched.
- Built on main 1a7fac2950, which was current at the start. Main moved to 1af297f6c8 meanwhile: the commit joins it without a conflict, and `tests/structure.py` and `features_inputs.py` (394) pass on the joined tree. The rest of the gate was not run there.
- Joins ab997709dd without a conflict; `features_inputs.py` (394) and `features_actuation.py` (742) pass on that joined tree. It replaces 576d005f and conflicts with it.
- Scoped gate on this commit: 41 script calls, all exit 0 (`results/gate.txt`), run one by one, four at a time, not as one `run.sh` call. Fixtures were checked against main with `env_drift.py --all` (drift mode), so `golden.py` was not run. `stress.py`, which the scope also names, was not run and is left to CI. `prepr.sh` was not run: there is no pull request or body. No CI has run on this commit.
