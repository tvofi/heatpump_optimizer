Fix review: blocked 576d005f44761506c870a913f1441db02cae9c73

**One of the two repairs may merge now.**

| Commit | What | Verdict |
|---|---|---|
| `ab997709dd1fe8b33223c3092734f4e1debccb07` | row 2: Off, resuming late, overwrites a newer choice | **merge**, alone, without the other |
| `576d005f44761506c870a913f1441db02cae9c73` | row 1: a plan made after the forecast has ended | **blocked**, two points |

Row 1 repairs the temperature, but in the same step it sets the wind to 0. The heat a house loses to wind is then missing from every such plan, and a house without an outdoor thermometer gets no better temperature in return. That breaks the rule "never worse for any kind of set-up". The likely repair is small: keep the last row's wind.

Measured with my own harness, `harness/`, at the base `9fdad610b6` and at the head. The results are in `results/`.

## Row 1: blocked

### 1. The wind goes to 0 (blocking)

The case that fails: no outdoor thermometer, a forecast that ended 12 hours ago, last row +4 C and 8 m/s, and the weather stays like that. One real solve per line; the room is then simulated with that plan in the true wind, 24 hours without a new plan.

| Last row | | Planned mean power | Lowest room, planned | Lowest room, in the true wind |
|---|---|---|---|---|
| 8 m/s | before | 0.697 kW | 19.42 | 19.42 |
| | with the commit | 0.444 kW | 19.45 | **18.60** |
| 4 m/s | before | 0.545 kW | 19.44 | 19.44 |
| | with the commit | 0.444 kW | 19.45 | **19.02** |
| calm (null) | both | 0.444 kW | 19.45 | 19.45 |

- With a working thermometer that also reads +4 C the figures are the same.
- In a real house a new plan is made from the measured room each cycle, so the room falls less than this. I did not measure how much.
- The builder's report names the lost wind and calls it "possibly slightly less" heat. It is 19 % less at 4 m/s and 36 % less at 8 m/s.

It is not a matter of one unlucky case. I drew 400 made-up weather runs per line (daily swing, slow changes, wind, showers) and compared the planned heat demand with the true one. Average over 1 to 72 hours after the forecast's end:

| Site | Thermometer | Error before | Error with the commit | Lean before | Lean with the commit | Error and lean, last wind kept |
|---|---|---|---|---|---|---|
| calm, 1.5 m/s | yes | 13.8 % | 12.6 % | +0.4 % | -5.1 % | 12.5 %, -0.7 % |
| big daily swing, 3 m/s | yes | 16.6 % | 17.8 % | +0.2 % | -8.8 % | 18.4 %, -0.4 % |
| usual, 4 m/s | yes | 14.5 % | 14.6 % | +0.6 % | -11.3 % | 13.1 %, -0.5 % |
| windy, 7 m/s | yes | 12.3 % | 18.0 % | +0.7 % | -17.7 % | 10.8 %, -0.2 % |
| calm, 1.5 m/s | no | 16.4 % | 15.9 % | +0.5 % | -4.7 % | 16.1 %, -0.3 % |
| big daily swing, 3 m/s | no | 19.4 % | 18.7 % | +0.2 % | -8.9 % | 19.2 %, -0.6 % |
| usual, 4 m/s | no | 17.0 % | 17.4 % | +0.7 % | -11.0 % | 16.7 %, -0.1 % |
| windy, 7 m/s | no | 13.8 % | 18.8 % | +0.7 % | -17.6 % | 13.6 %, -0.0 % |

"Lean" is the average error with its sign: minus means too little heat. Before the commit the plan was wrong in both directions about equally. With it, the plan is too low on average everywhere. The last column takes this commit's temperature with the last row's wind and no rain: the lean is gone, and the error is about as small as before or smaller, except at sites with a big daily swing (point 3).

What the repair needs: keep the last row's wind past the end, and add a check that a house without a thermometer does not get less heat planned than before.

Carry: #4742

### 2. The tests do not see two faults (blocking, same repair)

| Mutant | Result |
|---|---|
| judged at midnight instead of at the plan's first step | **388 of 388 pass** |
| wind 25 m/s instead of 0 past the end | **388 of 388 pass** |
| old condition | fails, by name |
| judged at the plan's last step | fails, by name |
| 5 C instead of the current outdoor temperature | fails, by name |

The first one brings the old fault back for the rest of the day: a forecast that ended this morning would be planned on until midnight. The test passes the current time as midnight with step 0, so the two cannot differ there. It needs an arm at, say, 14:00 with the real midnight and offset.

Carry: #4742

### 3. The first half day with a thermometer (note, for the builder to weigh)

At sites with a big daily swing the commit's temperature is worse for the first half day: mean error 5.0 C against 4.2 at 6 hours after the end, and 5.1 against 4.0 at 12. The plan holds one reading, day or night, for 24 hours. From 24 hours on it is as good or better, and at 72 hours it is better at every site (usual site 3.3 C against 4.1). Keeping the wind does not change this.

Carry: #4742

### What is right in row 1

- **The fault is real and the temperature is repaired.** Thermometer at -12 C, forecast ended 60 hours ago: the plan's last step was -0.9 C before and is -12.0 C now.
- **Nothing changes while the forecast covers the plan's start.** 19 kinds of forecast, each with a thermometer that works, is missing, is unavailable or is 30 hours old, and one feed that comes back: 53 of 77 are identical. The other 24 are the six forecasts that have ended.
- The identical ones include a forecast that ends inside the plan, a gap in the middle, one that starts next hour, one row, 6-hour rows, no timestamps, timestamps without a zone, both clock changes, and a feed that comes back.
- **A thermometer that is itself old:** the plan takes the last outdoor temperature the house held, where it took the forecast's last row. Neither is measured, and I see no reason to call either worse.

## Row 2: merge

- **The fault is real.** With a slow device and two things to restore (the power switch, and a compressor frequency the user had at 35), all 125 combinations of start mode and two choices: the wrong mode stays in force and in the store in 16, the boost mark is wrong in 1. With the commit: 0. Null, a device that answers at once: 0 both ways.
- **Three choices in a row**, 125 combinations from Auto: 36 wrong before, 0 with the commit.
- **The `set_mode` action:** Off before, Auto with the commit.
- **Nothing the user had set is lost.** In every combination with Off the frequency is back at 35 and the switch is on. The same holds when a plan writes the frequency while Off is still restoring and Off is chosen again later.
- **Unload in between:** Off, then Auto or Comfort, then unload. The next start reads Off before, and the last choice with the commit.
- **The device refuses, or the call is cancelled:** after a refusal both trees behave alike, and the next cycle repeats the restore. After a cancelled Off, the old code stayed in Auto; the commit stays Off and the next cycle finishes the restore. Off was what the user chose, so that is right.
- **A cycle that runs beside Off** sends no command twice.
- **Mutants:** old order, restore told the new mode, mode set again after the wait, and Off written again after the wait: all four fail by name.
- The two tests go through `async_set_mode` and re-implement nothing.

Carry: dismissed: no open point

## The join

- `git merge-tree`: no conflict with main `3080188d92`, #5045 (`0ba91f5919`) or `prework-r13-learner-and-scope` (`65651c194e`). All three are joined in one tree for the checks below.
- **Row 2 alone on main:** `tests/structure.py` passes, architecture score dS +0.0000, no golden, claim or version file touched, my harness gives the same result. `features_actuation.py` (742 checks) and `features_cycle.py` (105) pass there.
- **All joined:** `tests/structure.py` passes. All 38 scripts I ran of the 40 the scoped gate names are green, `entities.py` (3,498 checks, closures included), `golden.py`, `env_drift.py` and `typing_ruler.py` among them. No budget has to be raised.
- Not run: `stress.py` and `harness_headers.py`, which measure the machine. No CI has run on this branch.

Carry: dismissed: nothing found

## Limits

- The weather in the 400-run table is made up. It shows which way the error goes, not its size at a given place.
- The solves use one house, the harness's default, and one price curve.
