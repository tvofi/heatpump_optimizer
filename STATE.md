# R13 outlet probe that reads low (valve curve shift), state at 01:50Z on 2 January 2027

Work: hpo-burst2 `/srv/ci/fix/outlet` (`base` is origin/main 33fe6194ce with the new checks, `fix` is the branch, `h` the harness, `o` the output).
Code: `handoff-wip/r13-outlet-offset`, three commits on origin/main, head 3ad2b9d71770. Work in progress: not handed over for review.

## Proven on origin/main 33fe6194ce (v12.0.0's code for this file)

- One reading: `ValveCurveShift.observe(outlet 28, tank 30, room 20, target 23, curve 40)` gives -12.0 K; outlet 29 gives 0.0.
- Whole entry, closed loop (`h/loop.py`: the real entry set up in the test stand, the plant is the model's own one-step physics with the
  parameters of the first cycle and the valve's true curve; 30 hours, a cycle each half hour, -5 C out, loss 0.16 kW/K, pump 2 kW, 500 l):

| probe | rule | zones | cost | electricity | below 20 C | coldest against 21 C | shift, lowest to highest | cycles with a shift |
|---|---|---|---|---|---|---|---|---|
| right | main | 1 | 49.4 | 46.3 kWh | 7.50 Kh | -1.50 K | 0.0 to +0.3 | 24 of 60 |
| 2 K low | main | 1 | 52.0 | 43.5 kWh | 13.35 Kh | -1.84 K | -8.2 to -1.4 | 60 of 60 |
| 2 K low | main | 2 | 52.0 | 43.5 kWh | 13.35 Kh | -1.84 K | -8.2 to -1.4 | 60 of 60 |
| 2 K low | the gap counts only 2 K over the planned curve | 1 | 49.1 | 46.0 kWh | 7.48 Kh | -1.49 K | -1.9 to 0.0 | 15 of 60 |

  The valve's true curve equals the planned one in all four, so every shift below 0.0 is the fault. True, in one zone and in two; the
  one added condition brings the house back to what it costs with a right probe.
- The same house in mild weather (+1 C, 36 hours, one zone): right probe 31.0 and 3.38 Kh below 20 C, shift 0.0 to +0.7; 3 K low 31.4 and
  0.76 Kh, shift -8.0 to -1.2 in all 72 cycles. The wrong curve is there again, the loss is not: 1 % dearer and warmer rooms, for the plan
  heats earlier where it believes the water reaches the rooms cooler. So the fault is certain, its price depends on the house and the weather:
  +5 % and colder rooms in the cold case, next to nothing in the mild one. The fourfold cost of the four-room spike is not reproduced here;
  this house has a curve of 31 to 36 C and a pump that is short of power in the cold case. A house with a curve of 40 C and power to spare
  is still to be run.
- The shift is not stored: it lives in `ThermalLearning.valve_shift` and nothing writes it to the store. An update restarts the entry, and the
  shift starts at 0.0. What the stored learners took from a wrong shift (the learnt heat loss) is not measured yet.
- No open issue describes it. Searched: valve outlet, mixing valve curve, outlet sensor, valve shift, curve shift, regulating, reads low, probe offset.
- The shift came with v12.0.0 (commit 2d79a4f64e, 27 December); v11 always planned with the drawn curve.

## The repair on the branch (the simpler cure, weighed first as asked)

No evidence that the valve mixes, no shift. A gap between tank and outlet moves the curve down only where the planned curve would itself be
mixing (tank at least 2 K above it). Under that, a reading that repeats the shift already learnt (within 1 K) keeps it alive and no reading
moves it down. No offset, no memory of earlier readings, no setting, no new stored value. One function, `ValveCurveShift.observe`.

- New checks in `tests/features_model.py`: red on main (-12.0 after one reading, -15.0 after twelve hours for probes 2, 3 and 5 K low), green here.
- A right probe with the valve on the planned curve or above it takes the same branch as on main in every case, by the condition itself
  (the outlet is then never more than 2 K under the tank unless the tank is 2 K over the planned curve). Closed loops still running.

## Open

1. The null control with a valve truly set lower than planned. On main the curve is learnt at any tank temperature; here first when the tank has
   passed the planned curve by 2 K, and it lapses an hour after the last reading that repeats it. `h/unit.py` shows it: valve 8 K lower, right
   probe, tank held at the believed curve: main saw-tooths between -8 and 0, the branch ends at 0.0 with the tank at 40 C. This is the one house
   the repair changes although its probe is right. Queued in the closed loop (`true=-6` under `main`, `simple`, `keep`). If it costs much, the
   next evidence to add is movement: the tank has moved 2 K past the curve's own move and the outlet has not followed.
2. The designer's third rule (the offset of an open valve corrects every reading) beside it: queued as `scale3` in `h/rules.py`.
3. Running on the server since 01:43Z, three at a time, list in `h/q5.txt`, output in `o/mild` (one `CASE` line each; stop with `pkill -f queue.sh`):
   probes -5, -3, -2, -1, 0, +2 in one zone and two, smart_read, the house-supply probe, a wrong shift of -12 K held at the start.
   `simple` is the one added condition, `keep` is the branch. With a right probe all 13 lines printed by `simple` until 01:48Z equal main's.
4. What the stored learners took from a wrong shift (the learnt heat loss) before the update, and how fast it comes back.
5. Noise, a lag between tank and outlet, standing water, a slope learnt too steep: not run. By the condition each can move the curve only while
   the tank stands 2 K over the planned curve, which is less often than on main.
6. Mutation records of `ValveCurveShift.observe` (the line `regulating = outlet <= ...` is gone: CMP_BOUND.d631cc52), structure ratchet, scoped
   gate, drift, mutation proof, BODY.md, NOTES.md. Three older checks pinned a shift with the tank under the curve and are restated with
   the tank over it: `_r3_vcs` in `tests/features_model.py`, `sh_lo` and `sh_reg_edge` in `tests/guard_pins.py`; before the last one was
   restated, 1 of 1248 guard pins was red, that one. Running: `tests/features_model.py` and `tests/guard_pins.py` on the branch
   (`o/features_model_fix.txt`, `o/guard_pins_fix.txt`).

## May it ship in v12.0.1?

Small: yes, one function, seven lines. Merges cleanly with handoff-wip/r13-repairs-joined c30f79a4c5: yes, at 3ad2b9d71770. Every other house
identical: not proven, and for one kind of house false by construction (item 1). So: not before item 1 is measured.
