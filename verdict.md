Fix review: blocked a038757e1c262a0cbced0b0100c359b290150371 class-open: axis d12 unenumerated (e.g. zone groups)
pending-ci: gate

Round 1 of part 1b of R12-SEAM-actuation-feedback. The head moved during the review, by the orchestrator's note 2: from 8ad7219f (base 72bbd506) to a038757e (base d04e95af, batch D merged in). The range judged is d04e95af..a038757e. The fault is real, the fix is right in every install driven here, and no install was found worse. What blocks is a supported install the mean reaches that no check covers and the body does not list.

## What blocks

**1. Zone groups read the mean, untested and unlisted.** The merge moved the mean into `_space_interval` (coordinator.py), which a house with zone groups also reads: `_closed_carrying_lower_zone` advances each group's slab with it. Neither the matrix checks in `tests/features_inputs.py` nor the body's table has such a house. Proof: a mutant that gives only zone-group houses the closing reading again survives `tests/features_inputs.py` (321 checks) and `tests/features_model.py` (658 checks). The groups' own test there sets the reading without a cycle, so it cannot see the mean.
The behaviour itself is right: driven on the real tick, the booked energy goes from 17.99 to 15.57 kWh where 15.65 and 15.61 were drawn.
Asked: a check that a zone-group house's carried slabs follow the cycle's mean, one that this mutant fails.
Carry: R12-SEAM-actuation-feedback

**2. Other reached installs have no row.** The matrix is owed over the axes the diff reaches, a check per row or the named reason it stays as today (fixer.md step 17; the owner's order of 25 December). Missing: radiators, a buffer tank, an immersion or backup element on the pump's meter, hot water without a probe, cooling. All but cooling were driven here and none is worse. Cooling was not driven.
Asked: the rows, each with a check or its reason.
Carry: R12-SEAM-actuation-feedback

The next round is the delta: these checks and rows.

## The fault, on the real tick

The reviewer's own plant: a house and pump simulated each minute, under the real coordinator with its real solve, a refresh every 30 minutes. The pump runs at 2.4 kW on a 20 minute rhythm. Twelve hours, phase 0, kWh:

| Install | drawn, base | booked, base | drawn, head | booked, head |
|---|---|---|---|---|
| one zone | 12.38 | 12.85 | 12.53 | 12.53 |
| radiators | 12.53 | 10.73 | 12.89 | 12.89 |
| two zones and hot water | 18.31 | 23.18 | 18.56 | 18.52 |
| zone groups | 15.65 | 17.99 | 15.61 | 15.57 |
| pump makes hot water unasked | 13.54 | 15.81 | 14.52 | 14.48 |
| element heating the slab | 16.32 | 24.85 | 16.27 | 16.16 |
| element in the tank | 19.44 | 28.68 | 20.42 | 20.32 |

## No setup worse

One number per install: the bill, plus comfort at the product's own weights and band, less the end heat at the refill price the solver uses (25th percentile). Head minus base, SEK, 24 hours, a figure per pump phase; negative is better:

| Install | base score | head minus base |
|---|---|---|
| heat-energy counter | 27.55 | -0.04, -0.20, -0.33, -0.04 |
| mild weather, 8 degrees | 12.29 | -0.05, -0.03, -0.14, -0.05 |
| zone groups | 33.58 | -0.16, +0.08, -0.04, -0.16 |
| one zone | 27.99 | -0.54 |
| element heating the slab | 32.56 | -0.41 |
| element in the tank, no probe | 33.82 | -0.25 |
| radiators | 28.86 | -0.09 |
| two zones | 33.70 | +0.07 |
| two zones and hot water | 35.58 | -0.08 |

Noise, the base against itself with the room sensor moved 0.01 degrees: up to 0.37 (counter), 0.05 (mild), 0.08 (zone groups). Two zones was run at one phase and has no noise figure of its own; its +0.07 is 0.2 %, and two 12 hour phases gave +0.02 and +0.01.
The other installs ran 12 hours, one or two phases, and moved between -0.11 and +0.05: hot water with and without a probe, unasked hot water, an element in a probed tank, two zones with a lower sensor, a meter with gaps, a modulating pump. There the comfort term was corrected after the run and not re-simulated: my first scorer charged four times the product's daytime comfort price and the mean price for end heat, and under it the counter and mild rows read as worse. The 24 hour runs use the corrected scorer.
No missed hot water in any run. Time under the minimum fell for zone groups (0.24 to 0.15 h).
A buffer tank and a house meter gave the one-zone figures exactly, at the first head only.

## Null controls, base against head, equal to every printed digit

A constant meter, no meter, a heat output in kW, a floor-return sensor, warm weather with no heating. The fixer's own check compares the first four's plans or slabs bit for bit and passes. With the floor-return sensor the learned heat-loss scale moves (1.105 to 1.109), as the body says. `golden.py` in drift mode against d04e95af: 57 scenarios, no drift, no stale fixture.

## Mutation proof

Eight of the reviewer's mutants, against `tests/features_inputs.py` at 8ad7219f, all killed: each of the three readers put back to the reading, the close, the attach and the detach removed, the closing-reading test loosened, the reset between cycles removed. `cycle_draw.py` is byte-identical at a038757e, and the slab reader's mutant was killed again there. The ninth, at a038757e, survives: the zone-group mutant above.

## Also checked at a038757e

- The merge's one conflict, in `_propagated_slab`: batch D's side is taken and the mean enters once. Correct.
- Green: `features_inputs.py`, `features_actuation.py`, `boost_drift_replay.py`, `guard_pins.py`, `structure.py`. The four budget rows recorded all move down.
- `typing_ruler.py` fails the same one error at d04e95af.
- Architecture score: dS -0.0070, `coord_footprint` 2470 to 2482, the new owner's wiring. Accepted: the arithmetic is outside the coordinator.
- `VERSION`, the manifest, the notes and the golden directory are untouched. No added line publishes a local path.
- `git merge-tree` against main leaves no conflict.
- Every reader of the settled draw was read: no advisor pairs the pump's series with the house's sample by sample.

Not run: `features.py`, `entities.py`, `stress.py`, `features_dhw.py`; `doc_claims.py` was cut at 200 s without a result. They are left to CI. No check runs or red history were read: there is no pull request.

## Notes

- Note: stale-body: the only body found (`handoff-wip/r12-fix-cycle-mean-draw-body`) names 8ad7219f; its base, structure figures, red checks and ledger rows predate the merge.
Carry: R12-SEAM-actuation-feedback
- Note: carry-missing: the body leaves `_fold_measured_cop` and `cycle_elec_kwh` on one reading "for part 2's designer", but its forward-carry says none.
Carry: R12-SEAM-actuation-feedback
- Note: advisor-basis: the sensor-gap advisor subtracts the pump series' highest window from the house series' highest (`topology.py`, `peak_miss_sek`). The pump's is now a mean and the house's still a reading, so the advised saving can read higher. Advice only; no plan reads it.
Carry: R12-SEAM-actuation-feedback
