# Input for the design of the power-feedback loop on a Return set-point

Drop this file before a handoff. The code on this branch is the best form so far. It does not meet the acceptance
rule. "Main" below is `ae0c5f19093cd65c19e4887262a3099140c87f99`.

## The acceptance rule

Several planned runs in a row, each row against main:

- no run draws more than main beyond the measuring spread (0.05 kW);
- the starts over all runs, pauses included, are not above main's, and no single run has more than one start above
  main's unless the row's total is lower. One accepted exception: 4 kW pump, cold return, cell 9;
- over runs 2 to 4 the draw is closer to the plan than on main;
- with the loop's option off, every row equals main;
- no house ends colder against the plan than on main.

One run after a restart proves nothing. The first form passed that and failed from the second run on. The reviewer
judges a final head by the two row sets below and by a set the author has not seen.

## The three rows that fail at `ecbe81082a535d9ecbb3b067d720f104469ddc6d`

8 kW pump (1.5 to 8.0), 3.0 booked, cold return, four 1-hour runs 4 hours apart, KI 0.15 kW per K and minute.
Mean kW per run, starts with the pauses:

| stop margin, step | this branch | main |
|---|---|---|
| 1 K, 0.1 K (`4x1`, cell 8) | 7.10 7.09 7.11 7.09, starts 1 2 2 2 | 6.87 6.87 6.87 6.87, starts 2 3 3 3 |
| 1 K, 0.5 K (cell 9) | 7.21 7.35 7.29 7.30, starts 1 2 2 2 | 7.41 6.95 6.93 6.93, starts 1 3 3 3 |
| 2 K, 0.1 K (cell 10) | 7.10 7.09 7.08 7.08, starts 1 2 2 2 | 7.01 7.02 7.03 7.02, starts 1 2 2 2 |

In a trace of the first row main stops once in the run and stands still for about 5 minutes. In the third row main
makes no extra start, and the loop is above it all the same.

## What a loop can and cannot do in one hour on that pump

From the trace of the first row, first run (start at minute 30):

- The water starts near 20 C and falls to about 16 C at full draw. The target may not go under the gate (25 C), so
  until the water reaches 25 C, about 15 minutes in, any allowed target drives the pump to full draw.
- After that the target may lie 0.85 K below the water at most, or a controller with a 1 K hysteresis stops. The
  bound is also raised by the water's last rise, and the water rises by about 0.8 K a minute at first.
- The draw then falls from 7.9 to 6.2 kW in 40 minutes, about 0.04 kW a minute. The booked 3.0 kW is out of reach.
- What is left is a stop on purpose, which costs a start, or a different start: less draw before the water passes the
  gate. Neither was tried for this case. The loop does not know the controller's hysteresis; a stop teaches it.

## Forms tried, and why each fell

| form | result |
|---|---|
| `cec965c5`: the stop gap learned from a stop is kept for good and only shrinks | from the second run the gain is gone. 6 kW, 1.2 booked, cold, mean of 12 cells: 2.53 3.49 5.05 4.90 against main's 4.45 4.53 4.54 4.54 |
| the gap belongs to one planned run; a negative trim lowers the bound above 2 times the plan, without a limit | power never above main, but too many starts in 14 of 48 rows |
| `e6c4f2bd`: that step only above 3 times the plan, at most 0.7 K; no target below the water near the lowest draw | passes the first set by the rule above, fails the second. 5 kW, 1.6 booked, KI 0.06, margin 1 K: 3.90 1.55 3.91 against 3.73 3.70 3.70. The pump settles at 4.6 to 4.7 kW, just under 3 times the plan, and never gets the step |
| the same with 2 times the plan | that row: 2.86 2.83 2.84. But with KI 0.15, margin 1 K, step 0.5 K one stop in every run: 2 2 2 starts against 1 1 1 |
| the step grows with draw against booked; a limit learned from a stop is kept between runs | 3-hour runs: 34 of 36 rows pass, two have 4 starts against 3. 1-hour runs, 5 kW, KI 0.06, margin 0.5 K: once the limit is learned the pump stays high, 2.15 4.75 4.58 4.58 against 3.87 4.05 4.05 4.05 |
| `ecbe8108`: the step grows with draw against booked, 0.175 K x (draw / plan - 1) squared, at most 0.85 K below the water in all, nothing kept between runs | the three rows above |
| that form, and the target never above main's while the draw is above the plan | the three rows do not change |

The conflict under all of them: a step large enough to bring the draw down stops a controller with a small
hysteresis, and what a stop teaches either has to be forgotten (a stop in every run) or kept (no gain later).

## The constant left that is tied to the pump

`FEEDBACK_LOWEST_SHARE = 1.25`: up to 1.25 times the pump's lowest draw the target is never below the water. It guards
against a stop: at its lowest draw the modelled controller stops on any target below the water, and in the cells with
a 2 K margin the loop had made starts that main does not make. Other values were not tried.

## Measured and not measured

At `ecbe8108`: the 1-hour half of the second set, 33 of 36 rows pass. Of the first set the 24 rows of the 4 kW pump
bar one (23 rows); only the accepted cell is above main, 10 starts against 9. A few 3-hour rows.
Not measured there: the 6 kW pump of the first set, most 3-hour rows, Flow units beyond the unit checks, the option
off against main, the house temperatures against main's, the mutants.
On a small pump (`tests/plants.py`, 0.53 kW booked) a controller that stops 0.5 K over its target makes one extra
start in a low-level run.

An extra start in a pause can belong to the plan. With exactly 1.2 kW drawn as booked (`--ideal`) the 6 kW pump starts
by itself in each 2-hour pause, on its own control, because the water cools below 22 C.

## Running the rows

From the repository root. The first tree writes its rows, the second compares; exit code 1 where a row is worse. Main's
tree needs this branch's `dev/audit/harnesses/m4_*.py`.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --json main.json          # in main's tree
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_runs.py --against main.json       # first set, and Flow
    ... m4_runs.py --set 3x3 --json main3.json     and   --set 3x3 --against main3.json      # second set
    ... m4_runs.py --set 4x1 --json main1.json     and   --set 4x1 --against main1.json
    ... m4_runs.py --set 4x1 --pump 8 --cells 8,9,10 --against main1.json                    # the three rows

First set: 4 kW pump with 2.5 booked and 6 kW pump with 1.2, twelve cells (KI 0.04, 0.08, 0.2; stop margin 0.5, 2 K;
step 0.1, 0.5 K), four 2-hour runs 2 hours apart and one of 6 hours. Second set: pumps `5`, `8`, `6b`, KI 0.06 and
0.15, margins 0.5, 1 and 2 K. `--off` is the null control. The comparison flags the accepted cell too, and it does not
check closeness to the plan; the columns show it. The reviewer's own scripts for both sets are on
`probe/r12-actuation-feedback-multirun` and `probe/r12-actuation-feedback-multirun-2` (`FRESH=1`).
