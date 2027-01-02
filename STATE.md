# R13 outlet probe that reads low (valve curve shift), state at 01:48Z on 2 January 2027

Work: hpo-burst2 `/srv/ci/fix/outlet` (`base` is origin/main 33fe6194ce with the new checks, `fix` is the branch, `h` the harness, `o` the output).
Code: `handoff-wip/r13-outlet-offset`, one commit on origin/main. Work in progress: not handed over for review.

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

1. The null control with a valve truly set lower than planned: on main it is learnt at once at any tank temperature, here first when the
   tank has passed the planned curve by 2 K. What that costs in the closed loop is queued (`true=-6`, main, `simple`, `keep`).
2. The designer's third rule (offset of an open valve corrects every reading) beside it: queued as `scale3` in `h/rules.py`.
3. Queued: probes -5, -3, -2, -1, 0, +2, one zone and two, smart_read, the house-supply probe, a wrong shift held at the start; milder weather
   (`o/mild`, list in `h/q5.txt`).
4. Two older checks pin the clamp with a tank under the curve (`_r3_vcs` in `tests/features_model.py`, `sh_lo` in `tests/guard_pins.py`): both
   have to be restated with the tank over the curve. The mutation records of `ValveCurveShift.observe` have to be taken again.
5. Structure ratchet, scoped gate, drift, mutation proof, body.
6. Merges without conflict with handoff-wip/r13-repairs-joined c30f79a4c5 before the last edit; to be repeated at the end.
