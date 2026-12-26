Fix review: merge 3e6c2b6c9ff36f67912289961e6e7bf463390bc2
pending-ci: gate

Round 1. The change was read against its real base, batch D2's head `ca2af75a9d`, which is inside the branch: 7 files, one production expression. D2's own diff was not reviewed here. The merge waits for D2.

## What holds

- **The removal is an identity.** `today_peak` has two product readers, `PeakTracker.threshold_kw` and `_window_thresholds`. Both take the larger of the day's peak and the threshold, and a stored peak is never negative.
  - The change's `--day-peak`: 4000 cases, 2724 on a day without a peak, 0 differences. Its planted 8 kW differs in 2154.
  - My own probe (`run/attack.py`) covers what that harness leaves out: billing masks, window offsets, 15 to 120 minute windows, 12 to 72 h, thresholds of 0 and infinity, short or missing day lists, undated and 0 kW stored peaks, NaN. 20,000 bills, 0 differences; its planted 8 kW differs in 10,384. The live guard's threshold: 0 differences in 20,000.
- **Combination matrix.** The value reaches a plan and the live guard only through those two readers, so no zone, emitter, valve, store, source, actuator or sensor row can move. No row is worse because no row changes.
- **The plan entry is followed.** It asked for the tie blend to go if the mean stayed under +0.5 % on the exact bill, and otherwise for the blend to stay and M32 to be asked again. I ran the change's harness again with ten draws, and every figure of both tables came back:

  | | body | here |
  |---|---|---|
  | M31 out, mean of 7 rows | +0.95 % | +0.954 % |
  | both by the descent's rule, mean of 7 rows | +0.15 % | +0.150 % |
  | M32 out, mean of 4 rows | +0.88 % | +0.880 % |
  | worst row of M32 out | +2.22 % | +2.215 % |
  | the tree against itself | 0 | 0 on 7 rows, one draw |

  The harness is the fixer's, not the finder's; the finder's `exact_score` arm was not run.
- **Mutation proof.** `tests/guard_pins.py` is green at the head and fails exactly one check, the tracker's, for each of three edits: the old line back, the return deleted, the default of 0 kW set to 1.
- **Drift.** `tests/env_drift.py --all`: no unclaimed drift and no stale fixture over 57 scenarios. The claims are D2's; this change touches no golden, claim, `VERSION`, manifest or notes line.
- **Scripts green at the head**: `structure.py`, `class_ratchet.py`, `harness_headers.py`, `features_cycle.py`, `features_plan.py`.
- **Merge.** It merges with main without a conflict; `tests/closures.json` is resolved by its driver, which asks for the owning gate to be run again.
- **Simplicity.** One branch goes; no rule, constant, gate or budget is added.

## Notes

1. Note: paperwork: the body gives three draws for its planted arm (+1.6, +0.7, +0.2 %, the fourth row inside its scatter). With ten draws it reads +1.31, +0.50, +0.49 and -0.18 %. The conclusion is the same: it is worse on three rows, and the fourth is inside its scatter.
   Carry: dismissed: same conclusion with more draws
2. Note: paperwork: the architecture score is not complete, because the scorer does not finish on D2's tree. I did not run it. The change adds no write and no call, so it cannot move the unread metric, but D2's tree needs the reading before it merges.
   Carry: R12-SEAM-solver-tank-credit
3. Note: lead: taking the descent's rule in both places gains on some rows and loses on two. The body leaves it to the solver's owner and builds nothing, which the plan's rule on worse rows requires.
   Carry: dismissed: a lead that makes supported rows worse
4. Note: inherited red: `tests/entities.py` fails "the unpinned total may only fall": 1002 unpinned sites against a cap of 779. I counted D2's untouched head with the same functions: 1002, the same set of sites, and none of them in `today_peak`. The body lists D2's unpinned sites under `mutation`, but not this red. It is D2's to pin before either can pass the gate.
   Carry: R12-SEAM-solver-tank-credit

## Not run

`tests/entities.py` did not finish: 2908 checks green, then no output for over four minutes at 8.6 GB of memory, and I ended it. It printed 59 FAIL lines. By their text, 58 are its own planted cases, which must fail; the other is note 4. The gate has to give that answer. The gate, the mutation table and `tests/stress.py`, whose four red checks the body puts on D2's untouched head: not confirmed here. `tests/arch_score_head.py`. The body lint's red history was not read in this box.
