STATUS: FINAL
# R12 pre-intake verifier — D2, lens 2 of 3 (V2 independent: verifier.md steps 2, 4)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktrees, one per sub-seat (5 opus sub-seats).
Input: r12pre/find/D2-k1 (4), -k2 (6), -k3 (15) = 25 findings. Security/privacy findings dropped: 0.

Per finding: the finder's harness re-run at baseline, under its stated perturbation and on its null arm
(readings in `verdicts.jsonl` `finder_harness`), plus an independent harness (`own_harnesses/<id>.py`,
own metric in `own_metric`, readings in `own_readings`). All readings are counts, energies or ratios;
load1 0.4-8.0 across runs, so contention does not affect them.

## Verdicts: confirm 25, refute 0, void 0
Every finder harness reproduced its stated baseline, perturbed and null readings. One exception: the
D2-k3-13 null read 0.004-0.005 kWh against the stated 0.009-0.014; the conclusion is unchanged.
No finding is a test-gap claim, so `test_gap_mutation` is null throughout.

## Severity votes that differ from the finder
| id | finder | vote | basis (executed) |
|---|---|---|---|
| D2-k1-2 | medium | low | trigger needs per-step draw energy above ~90x wood-tank heat capacity; reached only by wood tanks near the 50 L minimum |
| D2-k2-1 | medium | low | 18 real solves at d=0.15: min published DHW COP 1.0987; the derate is opt-in |
| D2-k2-3 | high | medium | `capacity_curve_enabled` defaults False; seam (a) needs a throttling valve |
| D2-k2-4 | medium | low | ~1 step/day, 0.13 kWh short at defaults |
| D2-k2-5 | medium | low | 2 steps / 0.60 kWh per finder harness |
| D2-k3-1 | high | medium | the objective prices the received draw on both paths; only published predicted_cost/savings differ |
| D2-k3-3 | medium | low | jump reached only in intermediate runs (0-1 of 10); the shipped plan's peak_cost is 0 in both arms |
| D2-k3-4 | medium | low | bounded by buffer capacity x swing; shifts saving between months |
| D2-k3-5 | high | medium | reported saving only; -0.31 kWh_th/day at the default 35 L buffer |
| D2-k3-6 | medium | low | +0.6% mean, 3.1% max error on realistic price shapes |
| D2-k3-7 | medium | low | only on days whose recorded peak is in the top k; errs toward peak avoidance |
| D2-k3-10 | medium | low | adoption blend weight caps scale error at 3.35% per adoption |
| D2-k3-12 | medium | low | gains learning off by default |
| D2-k3-14 | high | medium | self-heals: two ceiling-written draws clear the store (top 1.5 -> 6.0 kW) |

## Notes for the judge (mechanism and method, from executed numbers)
- D2-k3-11: the stated cause (gate ordering) is refuted. Opening the gains gate from the first sample gives the same bias (0.679 kW low). The bias comes from one scale parameter absorbing a gain that each hourly bin carries at 1/24. The defect and the fix direction (joint attribution) stand.
- D2-k3-12: the quantised-noise (0.1 C) number was not independently reproduced, because the independent plant held the room flat. White-noise and clip-asymmetry numbers reproduce.
- D2-k3-2: the cold-side ratio includes the continuation's comfort penalty. Money-only ratios are 0.74-0.91 (10-25% undervaluation). The flat-price null is non-zero (+10.09 kWh_th).
- D2-k3-8: the finder's perturbation moves only the plan side. Independently, the booked cost is 0.9000 SEK/kWh whether measured PV is 6 kW or 0 kW.
- D2-k3-10: the drift=0 arm is the control that isolates the mechanism; it reads 0 in both harnesses.
- D2-k2-4: under a step-scoped edit the finder's null reads -1.52e-02, not the stated 0, because single-leg steps carry a DHW draw.
- D2-k2-6: the modulating cell is not independently reproduced.
- D2-k1-1: once a mixed interval passes the 1 K threshold, all of its space heat is dropped (-0.54 K own, -1.30 K finder harness). Lowering the threshold makes that more frequent (44 -> 67 points), and the proposed energy-based threshold does not address it.
- D2-k1-3: seam (b), the 2 kW / 100 L undershoot to 9.885 C, persists with zero draw and combi off: the buffer reaches 9.912 C. That is a two-zone valved buffer effect, not a DHW floor. The finder's null measured the DHW tank, not the buffer.
- D2-k1-4: holding 21 C at -30 C outdoor needs a 30.6 C slab on the golden house, so planned operation does not reach the 55 C ceiling. At a 35 C configured ceiling the slab overshoots by 348 kWh single-zone and 138 kWh two-zone.
