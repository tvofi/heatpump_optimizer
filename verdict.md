Design review: approve 8b92cfbe50e854ff8fefadd22c338f70576c2107

With two notes the fixer must build, 1 and 2 below; neither changes the design's shape. Predecessor: 7cff53f5ae; "after" is the prototype on it. Pi 4 seconds are counted as the note counts them, on a loaded machine: good to about 20 %.

## The first review's five points
1. **Starts side by side: settled**, but see note 1. Four houses repeat the note's figures: two tanks 100 l 260 to 88 s (note 248, 95), two tanks 750 l 42 to 16 (41, 18), one tank 100 l 64 to 20 (66, 22), one zone 35 l 58 to 23 (52, 20). A solve took 6 to 17 MB.
2. **Order under a budget: settled** by reading `side_by_side` and `run_in_order`, and with a budget too large to bind: in turn and side by side give the same plan in 4 of 4 houses. Plans under a budget that binds: the note's claim, not rerun. See note 2.
3. **List of kinds: settled.** 48 figures; the owner has ruled that kinds over 60 s may stay, with a limit that may only fall. See note 3.
4. **No kind slower: per batch not rerun** (no unloaded machine). `_Reach` does what the note says, by reading.
5. **One owner: settled.** The free step is `_valved_flows`; `_bound_at` calls `tank_charge_rate` and `tank_bounded_draw` themselves.

## Equality
600 random houses behind a valve, before against after: **600 equal to the bit**, every track, in a batch, beside other rows, and by single steps. Among them 97 with two to four zone groups, 58 combi tanks, 80 with a second source, 87 on/off pumps, 379 without hot water, 283 with nine or more sub-steps, rare kinds in pairs. Control: with one bound never asked, 4 of 30 fail.
On the kernel's newest head, 31f409aaca, the patch applies cleanly: 90 of 90 random houses are equal there too, 8 of them with a second source.
Whole solves: every field but the clock equal in 5 of 5 houses, one of them new (joined tanks with hot water, 200 l, 137 to 42 s).

## Notes for the fixer
1. **Hold the continuation to one BLAS thread.** `_multi_start_minimize` wraps `run_in_order` in `_one_blas_thread()`; `_with_continuation` calls `side_by_side` without it. Each run limits the threads for itself, and the first to end gives them back while the others go on. Counted with no thread variable set, as in a home: 60 of 152 continuation batches run on all threads (one tank, 750 l), 344 of 624 with two tanks at 100 l. The designer's harness sets the variables to 1, so it could not show.
   CPU seconds of a whole solve, two zones, one tank 750 l, three runs each:

   | | before | after | after, held to one thread |
   |---|---|---|---|
   | 4 threads, as a Pi 4 | 7.6 to 7.9 | 7.0 to 8.1 | **3.2 to 3.6** |
   | 16 threads | 7.2 to 7.6 | 14.8 to 16.8 | **3.0 to 3.2** |

   So on four cores the gain is lost in this house without it. Wanted: the same wrapper around `side_by_side`, and `_pin_lockstep_blas` in `tests/guard_pins.py` also over `_with_continuation`. Carry: R13-SEAM-SPEED
2. **`work.py` does need a change.** One `Pace.speed` serves both modes, but a unit in turn takes 1.8 to 2.1 times as long as side by side (4 houses). `work.py`'s own rules, two tanks 100 l, ratio 2.06, after one kill:

   | full solve after the design | then | the same machine before |
   |---|---|---|
   | 900 s | shortened 927 s, next full solve after 8 plans (2 h); with one right speed: at once | full 2660 s, never lands; shortened 1233 s |
   | 1700 s | shortened 1419 s, same wait | full 5020 s, never; one more kill, then 582 s |
   | 2400 s, never lands | 75,000 units take 2292 s: one more kill, then 573 s | full 7090 s, never; one more kill, then 822 s |

   No row is worse than before, so this is no reason to revise. Wanted: judge `_fits` by a full solve's speed and `_paced` by a shortened one's, with a test at 900 s. Carry: R13-SEAM-SPEED
3. **The limit that may only fall.** The list can carry the ruling, the test as written cannot yet: R13-STRESS-GUARD's sweep (ebf1e485ba) has one small-tank kind, one tank of 35 l over six hours, and no row for two small tanks, joined tanks, a second source with a small tank, wood coil with one, or a COP map. Times good to 10 % cannot only fall either. Wanted: the listed houses in the tree, for each the exact count of sub-steps times rows as the figure that may only fall, and the time beside it with a stated margin. All 22 solved whole are about 3550 Pi seconds, so say where they run. Carry: R13-SEAM-SPEED
4. **The long-term goal stays under 60 s in every kind (owner).** The note explains the slow kinds in one paragraph. Wanted in the list, per kind: gradients, sub-steps, time per sub-step, the largest part of it, and the next step that keeps the plan; first the source's own steps inside each sub-step and the wood tank's share. Carry: R13-SEAM-SPEED
5. **R13-STRESS-GUARD, finding 4:** at ebf1e485ba work saved no longer counts against a solver (`vouched_work` is never under 1). The design's extra work, a fifth at most, is under its factor of 1.8. Read, not run. Carry: dismissed: settled there
6. **A name clash on the kernel's newest head:** `nzone_valve_delivery` now has a local list `asked`; the design adds a parameter `asked`. The branch returns before it is read again, so no value moves. Rename one. Carry: R13-SEAM-SPEED

Open: whole solves of the other new pairs, time per batch, binding budgets, `tests/stress.py`, a real Pi. Harness in `harness/`. No token count reported here.
