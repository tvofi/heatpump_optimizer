A plan of a house with a small tank behind a mixing valve took up to 24 minutes on a Raspberry Pi 4. Every gradient walked each sub-step of every quarter on its own, and the starts of a solve ran one after the other. Now the starts descend side by side, and a walk asks the tanks' bounds of many sub-steps at once. In the design's 48 kinds of house a plan comes 1.8 to 4.2 times sooner and no schedule or cost moves. 35 of the 56 kinds now listed still take over 60 s. They are listed with what takes the time and what would lower it next, and their figures may only fall. The slowest is a house with two joined tanks of 35 l: 447 s, from 1462.

Closes #5434
Closes #5508

What changed, in the order of the approved design (`design/r13-speed` 8b92cfbe50):

- **Starts side by side.** The continuation and the multi-start hand their descents to `lockstep.run_together`, four gradients to a batch. The continuation now holds BLAS to one thread; without it a 750 l tank on four threads lost the whole gain. Under a budget the starts still run in order, each on its share of what is left.
- **A speed for each kind of solve.** A unit of a shortened solve takes up to twice as long as one of a full solve. `work.Pace` keeps both speeds, so one kill is no longer followed by two hours of shortened plans. An older store's one speed is read as both.
- **One valved step, asked now or later.** The free step is `_valved_flows` itself. `_bound_at` asks the bounds afterwards by the same functions, and the walk goes back to the first sub-step in which one binds.
- **Laws folded once a step.** The COP laws are functions of the water. The pump's heat is an object, not a function with attributes written onto it. The stamp on the parameters is gone: a prepared plant is found by its compared fields.
- **Work that may only fall.** `tests/work_budgets.json` holds the sub-steps and function calls of one gradient in 56 kinds, a plan's seconds on a Pi 4, and the package calls of the replayed day. Sub-steps, schedules and the day's calls are exact limits. A gradient's calls are read to within 16: where two parts of a draw add up short in the last bit the stores are summed once more, and processors round that bit differently (up to 7 calls from the record over 51 starts a last bit apart).

Not met, and why:

- **35 kinds of house stay over 60 s.** Ruled by tvofi on 1 January 2027: they may, with the plan unchanged, and their time may only go down.
- **#5432:** the replayed day makes fewer calls than at the audit's baseline, and does not come back to December's count. What is left is spread over the hot-water model.
- **After an upgrade** a computer that was too slow gets its first full try after two hours at most, not after a day. A speed stored in a slow spell stands until a full solve finishes.
- **After two kills** a computer that has recovered waits for the retry time, 4 h or more. The gain of starts beside each other is trusted once, as a house with few starts gains little.
- **Counted work.** In houses where a start runs again under the supply ceiling, `work_spent` is a few per cent higher (17,472 against 16,992 units in two one-zone houses of 100 l). Plans and time are not. A single small solve can take up to 60 % more gradients (10 against 16, 177 against 266), where a start runs again under that ceiling.
- **Seconds are a record, not a gate.** The suite holds the sub-steps and schedules of one gradient, and its calls to within 16. A change that made a solve take more gradients shows in `tests/stress.py`, and another kind of processor ends on up to 29 % more of them.
- A very short solve pays for starting its threads: `summer/2z/dhw`, half a second on a Pi 4, takes up to 0.07 s longer.

`tools/policy/budget_raise_gate.py` learns the new file's fields, which needs a code owner's review. The gate of the base does not know them yet and reads the new file as pinned.

Two alternatives lost. Restricting the large batch to houses behind a valve would have saved raised memory rows and given up a gain of 1.4 to 1.5 times in every other house. A free walk with arrays of its own is faster for one tank and spells the draw and the wood side a second time.

Root cause of #5508, process state (c): followed without the intended result. Each merge is judged against its parent, and the record was read only against three times its value. Cheaper detector, built here: the sweep names a row that stands over 1.41 times its record. It costs nothing, as the ratios are measured already.

## Raise justification

Raised on the orchestrator's ruling of 2 January 2027 under mandate 8291310856 (tvofi, on issue 3394, scope all).

- **36 rows of `traced_peak_mb`** in `tests/stress_budgets.json`, each to the value `stress.py --record-memory` measured, without padding. The largest goes from 1.82 to 4.45 MiB. B5 allows a solve 32 MB, and it takes 6 to 18.
- **`summer/1z/space/valve`, `ratio` 1.54 to 4.05.** The record of 1 October 2026 was wrong before this work: the predecessor reads 4.3 to 4.4 on the same box. The step behind a valve took on laws release by release, and no merge was compared with the record.

Payments tried: batches of 194 rows in place of 388 take 0.6 to 1.1 MiB off six rows and cost 17 to 49 % more time in three slow houses (97 rows cost 79 to 138 %), so they were not taken. A batch writes each span out as it is walked and holds no constant array, which takes 42 to 51 % off its peak and brought the raise from 51 rows to 36; the batch's own matrix of four gradients and the optimiser's copies of it are what is left. For the time row, this branch's walk, which takes 5 % off it.

This branch alone, against its predecessor: dS +0.0000, NULL. The line below is the head against main, which holds the predecessor's gain until that has merged; it must then be written anew.

Architecture score: dS +17.8556 IMPROVES

Four rows of `ratio` fall by more than half, and two structure budgets by 8 and 2.

## Head

`7b30ad8f5a424a5f3e728c1adf6ca093542adf14`

On `handoff-wip/r13-step-kernel-wip` 4f22da566f, called "before". Main at `33fe6194ce6a`.

## Mutation proof

```
python3 tools/audit/seat/mutant_run.py --probe --diff 4f22da566f...HEAD --mutant 'custom_components/heatpump_optimizer/lockstep.py:104 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'
PROOF custom_components/heatpump_optimizer/lockstep.py:104 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

`tests/mutation_table.py --scope changed --max 0` passes: 135 new sites are killed by name and ten are equivalent, each with its reason.

Failing first: the exact counts of a gradient, the limit on the replayed day's calls and the BLAS pin over the continuation are red on the code before. A walk that asks the bounds in every sub-step, in the one house with a slab around the valve, takes 51,669 calls against the 42,669 held, and the check is red. Held by equality, a gradient's calls were red on an unchanged tree on the AMD Milan processor, and on it and the AMD Genoa one with the tank's start moved by one to three last bits. With the 16 both are green at each of those starts, and red with one call more in each run of steps or in each sub-step.

## Null control

Plans and tracks are the null control of every step; each was compared with the tree before it on one machine.

| what is compared | houses | differ |
|---|---|---|
| tracks of batches, batches beside others, and 30 single steps | 180 random houses with up to four zone groups, one and two tanks, joined and four-way, combi stores, second sources, COP maps | 0 |
| a walk that asks late against one that asks in each sub-step | the 56 listed kinds | 0 |
| every plan field but the clock, whole days | 10 kinds | 0 |
| golden scenarios, `tests/env_drift.py --all` | all | 0 |

Each bound left out of the late question moves its house. The same tree twice gives the same counts.

## Figures

The finders' harnesses are the round's, cited by sha1 and run on a busy box; compare along a row only.

| finding | harness, sha1 | audit's baseline | before | this head |
|---|---|---|---|---|
| #5434 Pi 4 seconds, one tank of 35 l | `solve_cpu.py --group tank`, `2ac1c1653083` | 286 | 280 | 71 |
| #5434 the same, 60 / 100 / 750 l | the same | 218 / 114 / 21 | 174 / 96 / 19 | 51 / 28 / 9 |
| #5434 gradients, sub-steps at 35 l | the same | 925, 9 | 925, 9 | 925, 9 |
| #5432 calls of the replayed day, by cProfile | `cycle_calls.py`, `793c5d94214e` | 4,707,413 | 4,850,889 | 4,675,338, read before #5254's join |
| #5432 the same in every thread, the gated count | `tests/replay.py --one tests/replay/synthetic-dhw-only.json --inject-cost calls` | 4,428,304 | 4,552,747 | 4,379,683 |
| #5432 reflective writes | `tools/audit/archscore/score.py --diff` | 13 | 15 | 12 |
| #5508 `summer/1z/space/valve` over its reference, median of 7, three runs | `stress.py`'s own case | | 4.3 to 4.4 | 4.1 to 4.2 |

The limit of the replayed day is 4,379,683, the count at this head on an AMD Milan and an AMD Genoa processor alike, and unchanged with every temperature a solve opens at moved by one to three last bits. Merging #5254 moved it from 4,370,420 (+0.2 %): its one-zone scalar step without a valve now takes its held heat from `_held_list`, as the other steps do, so that a stepped house ends on the batch's floats, which is 9,263 more calls and the only function whose count moved; this branch's walk over many sub-steps does not cover that scalar step and was not meant to.

Whole days of 96 quarters, Pi 4 seconds, `dev/audit/harnesses/r13_slow_houses.py` and the designer's `mysolve.py`:

| house | before | this head |
|---|---|---|
| one tank 35 l | 164 | 48 |
| one tank 35 l, COP map | 320 | 88 |
| two tanks 100 l / 750 l | 251 / 42 | 86 / 18 |
| joined tanks 200 l | 290 | 97 |
| second source 60 l | 239 | 128 |
| three zones 35 l | 202 | 75 |
| wood coil 100 l | 192 | 61 |
| combi store 300 l | 39 | 13 |

## Red checks

`budget-raise-gate` stays red until the owner's approving review: 36 memory rows and one time row rise (above), and the base's copy of the gate reads the new `tests/work_budgets.json` as pinned. No cheaper detector exists; the gate is meant to ask.

`tests/arch_score.py` was not finished here: it re-scores the history on four workers and ran past 50 minutes on this box. `tools/audit/archscore/score.py --diff` was run instead.

## The group's carries

- **The owner's standing goal, 60 s in every house:** answered in `tests/work_budgets.json`. Each of the 35 kinds over it says what takes the time and what would lower it next.
- **Limits are read on full days only:** done. Every listed figure is a day of 96 quarters. Control, one tank of 35 l: six hours take 2 s and 24 hours 48 s, at 159 and 925 gradients.
- **Two zone groups with a tank of 35 l:** listed, 66 s with one tank and 327 s with two. All 56 kinds are winter days solved whole.
- **The ruled re-record of a speed ratio:** done, `summer/1z/space/valve` at 4.05.
- **A slow computer after the update:** fixed, an older store counts as one kill at most. Seconds are still not gated, as said above.
- **Two rules for how starts run:** carried to the group that lands second, below.
- **Structure budgets recorded at every link of the chain:** dismissed. Each link must leave the table true at its own head, and the last merge records it anew.

## Forward-carry

- The quick solve under 9 s has no figure per kind: one start, so only the walk helps it, about 1.4 to 1.5 times per batch. Carry: R13-QUICK-SOLVE
- `_multi_start_minimize` has a second rule for how starts run once the solve record lands (64 bounds). Carry: R13-SEAM-SOLVE-RECORD
- The next steps for the 35 kinds are in `tests/work_budgets.json`, `next_step`. tvofi ruled on 1 January 2027 that those kinds may stay over 60 s with the plan unchanged, their time only falling, so no group owes them. Carry: dismissed: the owner's ruling of 1 January 2027

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
