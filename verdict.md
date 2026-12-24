Fix review: blocked c2802d6e95b3ef6c262a66f0a999fa8f8a8fbcee unread-meter-as-stop: one pass with the power meter unread is taken as a stopped compressor, and the start target it writes then stops the running pump in 12 of 12 Flow cells

Round 1 of the fix review. Group R12-SEAM-actuation-feedback, design `f2d6455238` (approved at `77c1725297`). Base `b669484abf`, head as above. The body's head SHA is the one measured, and the head had not moved when this was written.

Merge state: main merges cleanly (`git merge-tree --write-tree origin/main <head>` exits 0 at `744e9a7735` and at `29be5a7849`). The head is one commit on `b669484abf`, which is on main, so it is stacked on no unmerged head.

## Blocking finding: an unread meter is not a stop

`pump_arbiter._feedback` sets `running = power is not None and power >= ran_kw(inp)`. When the meter reads nothing for one pass during a run, `running` becomes False, `note_stop` runs, the run's start is reset, and `_start_target(..., young)` writes the modulation floor's target. On Flow that target is anchored on the return, below the supply the controller holds, so the pump stops. The design's start target is for "before the start" and "5 minutes without a draw". An unread meter shows neither, and the design's own rule is that a missing reading is not evidence.

Measured with the design's `m4_arms.py --law today`, with one added line that sets the meter to `None` in one minute of the run. `flow` arm, booked 2.5 kW, 12 cells. "Out" is a mean more than 0.25 kW off.

| blanked minute | base: mean kW, out, cells over 1 start | head: mean kW, out, cells over 1 start | head with the hold below |
|---|---|---|---|
| none | 2.32..2.42, 0, 10 | 2.48..2.54, 0, 0 | 2.48..2.54, 0, 0 |
| 45 | 4.00..4.00, 12, 0 | 3.33..3.76, 12, 8 | not run |
| 60 | 2.52..3.66, 8, 10 | 2.88..3.35, 12, 12 | 2.49..2.55, 0, 0 |
| 90 | 2.45..3.29, 7, 10 | 2.40..3.03, 2, 12 | 2.45..2.54, 0, 1 |

- The gain claimed for #4402 and #4403 on Flow (0 cells out, 0 extra starts) does not survive one missed reading. At minute 60 more cells are out than at the base (12 against 8), and at minute 45 there are 8 restarting cells where the base has none.
- Not every number is worse than the base: the base has cells with up to 11 starts, the head at most 2.
- `ret_warm` is out in 12 of 12 at both ends with a minute blanked at 45, 60 or 90; the head is nearer the booked level (3.46..3.75 against 4.00 at minute 60).
- The same pass can teach a false `stop_gap_k` (`arbiter_record.note_stop`), which bounds the target until a restart.

To reproduce, in a copy of `m4_arms.py`, inside `inputs()` before the noise line, for a minute counter set in the loop:

```
if minute == 60: coord.power = None
if arm["noise"] and coord.power is not None: ...
```

The counterfactual, a proof that the restart is avoidable and not a prescribed fix, placed before `rec.seen` is updated so that an outage longer than `FEEDBACK_WINDOW` still ends the run:

```
if power is None and rec.running:
    return rec.w_c
```

With it `tests/features_actuation.py` passes 247 of 247 and the loop block of `tests/features.py` 46 of 46, so neither covers this case.

Wanted: a failing check first, for a running Flow pump whose meter is unread for one pass (no start target, no learned stop gap) and for an outage past the window (what the run falls back to). Then the fix, and a blanked-minute arm in `m4_arms.py`. The controlled temperature going unread for one pass takes a different path (`held.feedback = None`, base written). It was not measured here; state its behaviour too.
Carry: R12-SEAM-actuation-feedback

## What holds

The finders' harnesses on `r12pre/find/D16-k2` and `r12pre/find/D2-k2` differ from the landed copies only in the path in their header line.

| harness | base | head |
|---|---|---|
| `m4_effect.py --cell a --unit return --cv return --water0 40`: mean kW on 2.5; steps out | 3.846; 8 | 2.507; 1 |
| `m4_effect.py --cell a --ki 0.04`: starts; stop gap; mean kW | 5; -4.6; 2.317 | 1; None; 3.544 (no loop) |
| `m4_freq.py`: bias; steps over plan | +6.30 %; 15 of 16 | -0.44 %; 0 of 16 |
| `m2_priced_bothstep.py`, flow: auto; modulating shortfall | 0.3992; 0.4879 | 0.0000; 0.0000 |
| the same, space-only null | 0 | 0 |
| `m4_effect.py --perturb nofeedback` (null, default flags) | 3.519 | 3.519 |
| `m4_drop.py`, tank 45, both x4, hot-water / space kWh | 0.00 / 0.00 | 0.00 / 2.33 |
| `m4_drop.py`, tank 36 null | 1.10 / 0.00 | 1.10 / 0.00 |

- `m4_effect.py --cell b` reads 0 kWh at the head, as the body says: the step is dropped, not forced.
- Mutation: 16 mutants of the reviewer's own, all killed. 14 by `tests/features_actuation.py`: the gap latch, the charge flag's mode and planned-draw terms, a closed run's draw, the switched-off clause, the opening rule's under-way and unread terms, both ends of the tank rule, the two-leg level, the leg rule's reader, the gain's sign, the trim's rate and its bound. 2 by the loop block of `tests/features.py`: both `note_stop` mutants. The interpolation in `recommend` was not mutated here.
- Step 16: a dropped run ends without a person. In a probe, a tank falling under its start temperature in a dropped step is served from the next step on. With the probe unread the run is open.
- dr-6, dr-7 and dr-12 are built as the verdict on the design asked.
- `VERSION`, the manifest, the notes heading and both claim files are untouched. The only structure row that moved fell (`seam_cut_total` 412 to 411). No added line publishes a local path.

Not run: `tests/features.py` in full (stopped by the reviewer after about 3100 lines with no failure, on the control and on two mutants), `env_drift.py --all`, and the suites the body lists beyond those named above. `tests/features_plan.py` had shown no failure and had not ended. No pull request exists, so there are no check runs to read.

## Notes

- Note: owner-decision-unquoted: the design's approve says no fixer is dispatched before both owner rulings are quoted: no loop where the controlled temperature is unread, and the repeated extra start in 1 of 12 warm-return cells. The body says it found neither. None was found here in `dev/programme/RULINGS.md`, on the seven issues, or by a keyword search of #3394 since 2026-12-23. Pending owner confirmation.
Carry: R12-SEAM-actuation-feedback
- Note: weakened-checks: three start-count checks in `tests/features.py` go from exactly 1 to at most 2. The body discloses it and it follows from the trim. One start on the 2.0 K hysteresis cells could still be pinned.
Carry: R12-SEAM-actuation-feedback
- Note: stop-gap-sign: `note_stop` tests the sent target against the open-loop one, not against the controlled temperature, so a stop under a target at or above that temperature teaches a zero or negative gap, which holds the target above the water until a restart. The base does the same.
Carry: R12-SEAM-actuation-feedback
- Note: stale-latch: by reading, not probed: a run latched closed before a boost or a disinfection step is not cleared while `_effective` returns early, so `solve_fields` leaves that hot-water draw out of its start count.
Carry: R12-SEAM-actuation-feedback
