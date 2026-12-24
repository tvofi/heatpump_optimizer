Design review: revise 8be84903f983c6800b993d12992469aa7a59bcc0 product-tradeoff-regression

The loop is held against the bar fixed before the measurement, on rows of my own the designer has not seen. The controls are red in every setting, so the bar can fail a rule. With one plan for the day every rule holds. Under a solver that plans again every 30 minutes, rules (1a), (1b), (2) and (3) fail in a few rows. The second, unseen set was not opened.

## The bar
Booked: what the plan in force at the minute a run opens holds for that whole run. Rule (1) in its present words:

"amended 2026-12-24 after the seen set's result, because a run-by-run comparison lets chance decide when main happens to land close"
- (1a) No run is further from the booked than main's by more than the margin of rule (2): three minutes' draw, or one meter interval if that is longer.
- (1b) Over all runs that are not identical to main's, the sum of the absolute distances from the booked is at most half of main's; and no row's own sum is above main's by more than that one margin.
- A run one side did not make counts the whole booked energy as that side's distance; where nothing was booked, a side counts what it drew.

(2) Each run's kWh at most the larger of main's and the booked, plus the margin. (3) Starts a row at most main's, pauses included, and no run more than one above main's. (4) The house at most 0.5 K under the plan's.

## What was measured
Each setting has 248 rows with 1004 runs, under the note's own solver (dev/audit/harnesses/m4_solve.py), entity minimum 15 °C.

| setting | (1a) | (1b) | (2) | (3) | (4) |
|---|---|---|---|---|---|
| one plan for the day | holds | holds, sum 0.02 of main's | holds | holds | holds |
| a solve every 30 minutes, landing at minute 0, 10 or 20 | fails: 7 runs, at most 0.61 kWh further than main's | sum 0.12 of main's holds; fails on 8 rows, at most 1.14 kWh over | fails: 7 runs, at most 0.62 kWh beyond the margin | fails: 7 rows, one start each | holds |
| the same, every solve at minute 10 | fails: 5 runs, at most 0.82 kWh | sum 0.11 of main's holds; fails on 5 rows, at most 0.82 kWh over | fails: 5 runs, at most 0.63 kWh beyond the margin | fails: 6 rows, one start each | holds |

Controls on (1b), all red in every setting: main against itself; main with every fifth booked run left out; main with every run stopped at random up to three minutes early or late, 20 draws of 20.

The rule before the amendment: with one plan, 3 of 1004 runs lie further from the booked than main's, by at most 0.49 kWh; with the mixed minutes 97, at most 0.61; with minute 10 alone 84, at most 0.82. The note's own rows give 30, 14 and 61 of 252 runs, at most 0.17 kWh. The note must carry both.

On the whole the loop does what it is for: over all rows it makes 1167 starts against main's 1725 with the mixed minutes, and the sum of its distances is about an eighth of main's. What fails is a small group with two causes.

## What fails, and what the next revision must answer
1. **A pause ends in a restart when a solve lands in it before the booked steps are over.** dev/audit/harnesses/m4_solve.py, `solve`: its price on a start is asked only when the solver itself had ended the run (`not sched[...]`). When the arbiter ended it, the plan still books the steps ahead, so the solve reads the run as going on and books the remainder as a continuation, however small. The rule then sees fresh booked energy and starts the compressor again for a short stretch. The kWh stays within the bar; the row has one start more than main's (rule 3). Wanted: the solver, or the arbiter's Again rule, treats a compressor at rest inside a booked run as at rest, and a remainder worth less than a start does not open it.
2. **A run the pump finishes in a fraction of its booked time gets a second, short one near its end.** The heat is delivered hours ahead of the plan, the house loses part of it meanwhile, and a late solve finds a need just over the price of a start. It books two steps. The pump cannot draw so little: the stretch takes about one and a half times what those steps hold. With the first part already near the whole booking, the run ends up to 0.9 kWh over it, 0.6 kWh beyond the margin (rules 1a, 1b, 2), and in some rows that is also one start more than main's (rule 3). Wanted: either the run stops short enough for the tail to fit, or the tail is not opened when the pump's shortest stretch is larger than the need, with the house still within rule (4).

It is planning again at all that matters, not how often or at which minute: without a new solve nothing re-books a run that is done. The minute only decides which rows meet it.

The owner's acceptance of one repeated extra start on the warm Return arm does not cover this: the starts come on the cold Return arm too, and the energy over the booking is not a start.

## The rest of the note
Read against my earlier points at 759bdfd6906240d42a2646928d05da1b137956b1: each has its answer. Part 1b, one owner of the cycle's mean draw, merges first. The slow meter keeps main's rule. `draw_range.py` gets the rest named as part or whole, and dev/audit/harnesses/m4_fold.py reproduces the note's table (run by me). A pump that draws exactly its plan reads 0 % off, and one that draws 1.2 times its plan reads 20 %, so the measure follows the pump. No revise point here.

No loop where the controlled temperature is not read: decided by the owner; #4747 stays open for those installations and the pull request says so.

Note for the fixer: a house whose runs rest inside every cycle gives `draw_range.py` few samples, so its window learns slowly there.
