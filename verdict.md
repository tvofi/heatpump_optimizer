Fix review: merge 3b9ffbc5b0c51ccdf1844baa14565500b3113419
pending-ci: gate

First review of this group. Read: its own diff over P07's head 01919f1c4f, against the P06 rows of decisions.tsv at audit/r12-special-cases-judge b752a0e032. P07 was not reviewed again.

The change removes special cases and adds no threshold. Every P06 row is either done as the judge ruled or kept with a stated number (three rows, below). No setup got worse beyond noise in what was measured here.

## What was attacked

**1. The experiment's gate without the COP term and the unmetered cap.** This is where a house could get worse, because a COP told wrong goes straight into the learned heat loss. The judge's harness (sha1 e7cf2ea4) was run on both trees and compared fit by fit, not only on the mean:

| | fits | adopted | over 10 % wrong | error after adoption, mean |
|---|---|---|---|---|
| one zone, P07 | 512 | 244 | 26 | 9.46 % |
| one zone, this head | 512 | 262 | 27 | 9.20 % |
| two floors, P07 | 384 | 314 | 16 | 6.76 % |
| two floors, this head | 384 | 320 | 16 | 6.50 % |

The one-zone figures are the body's. The two-floor rows are new: the body says that harness has no such house, so the reviewer extended it (one seed; the presets differ little there, so it holds fewer distinct houses than 384 suggests).

- Of the one-zone fits 102 end closer to the truth and 76 further off. Two are further off by more than 0.5 points, 91 closer by more than that. The worst is 2.1 points (a drifting room sensor on a concrete slab house whose setting was right).
- Of the two-floor fits 112 end closer and 104 further off, 16 of these by more than 0.5 points, the worst by 1.2 (COP told 20 % too high).
- A house whose setting was right and that has no heat meter pays a little: mean error 0.31 to 0.37 % on one zone, 0.35 to 0.46 % on two floors. A house whose setting was 23 % too low gains: 19.6 to 19.0 % and 13.9 to 13.1 %.

**What that costs.** The solver replanned every hour on a model with a wrong heat loss, while the true house ran at five-minute steps: one zone (36 h), two zones, and two zones with 500 L (12 h each), at 0 and -10 C. The null is a heat loss 0.1 % off, which already moves the cost by up to 0.65 and the time under the minimum by up to 0.18 degree-hours.

- 2.1 % too high, the worst case above: cost -0.78 to +0.14, never more time under the minimum. Within the null, or better.
- Too low is the less forgiving side: 2.1 % too low gave up to 0.44 degree-hours under the minimum. No fit got worse on that side by more than 0.4 points.
- 19 to 20 % too low, which the experiment is there to repair: up to 2.6 dearer and up to 3.8 degree-hours under the minimum.

So the losses are inside the noise and the gains are not.

**2. An experiment's cycles now file a next-room temperature on installs with an interval over 30 minutes.** The plan does not steer the house in those cycles, so the prediction is not the plan's to answer for (note 1). Measured on four houses for one night: 10 pairs, the worst 0.04 K off, 0.004 to 0.008 K on the mean, and the advised refit stays within 0.001. A 30-minute install does the same today.

**3. The merged rules, read against the old ones.**
- `_probe_waits` and `_fit_waits` give the old answer for no stamp, a stamp ahead of the clock and a stamp from now.
- `HousePlant.pump` with default parameters is the bare product, because the derate is 0.
- A prediction outside the pairing window is now dropped before the lift fold as well as before the settlement, as the two old tests did.
- `interval_cost` returns nothing where either old spelling did.
- A buffer tank at a 120-minute interval still samples up to 2.5 h.

**4. Mutants**, one tree each, against tests/features_model.py, which is green unmutated: the refit back at one length, the prediction back over the configured interval, the pairing guard removed, the seed's loss and mass swapped, the cap of 0.5 put back. All five are killed by a named check.

## Rows kept against the judge's ruling

- The outdoor term (a3 15, 17) and the 2 h floor of the settlement (a3 348) stay, each with its reason in the body. Both keep today's behaviour, so they are no risk to a user. The figure of 28 fits without the outdoor term was not taken again here.
  Carry: dismissed: kept as today, and the body asks the orchestrator to rule

## Notes

- Note: experiment-pairs: `note_promises` in the same class voids the plan's promises while an experiment runs, because they "are fiction while it runs", and `_predicted_next_room_temp` says it is only meaningful "while the plan is what is actually running". One rule for both, no prediction while the experiment commands the pump, would fit every interval and would also mend the 30-minute install. The measured effect is small, so it does not block.
  Carry: R12-CLASS-CLOSE-PRODUCT
- Note: carry-missing: the body names a third copy of the clock test (`DrawRange.learned_max_kw`) for R12-CLASS-CLOSE-PRODUCT, but outside its Forward-carry section, because the check there reads round 11's roster.
  Carry: R12-CLASS-CLOSE-PRODUCT
- Note: matrix: the body's row for two floors can now cite the two-floor figures above.
  Carry: dismissed: the figures stand in this verdict

## Also run at this head

- tests/features_model.py, features_surface.py, features_actuation.py, features_plan.py, structure.py and golden.py in drift mode: exit 0.
- tests/features.py, all 6488 checks, its sweep R9-P5 over both layouts among them: exit 0.
- Architecture score against 01919f1c4f: dS +0.0006, improves. The three structure rows go down with removed code.
- VERSION, the manifest version, the notes heading and the claim files are untouched. The merge with origin/main is clean, and the head's merge of P07 has no hand-made resolution.

## Not verified

- tests/entities.py, tests/stress.py (the body names one red there, on both trees), the mutation table and the check runs are left to the gate.
- The closed loop had no hot water and no valve. The heat loss is the only thing this change can move there.
- The 27 hand-made mutants of the body were not all repeated.

The two-floor harness, the closed loop and the experiment night are the reviewer's own, not a finder's.
