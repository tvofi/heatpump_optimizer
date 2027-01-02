INCOMPLETE
# x5-control: who may write to the pump, in which order, and who takes it back

Read whole: ADR-R13-001/002/005; the notes power-loop (round 2 draft, 00bb1e5f74), hot-water-step (760f1c82d3), hybrid-source (draft, be62aabff7); the builders' states of write-door, hold-ledger, step-pass; the branches write-door-wip e36625c888, hold-ledger-wip 459a1ff0f3, freq-split-ready cfa21d5cc9, hot-water-step-wip f7668c0a80, power-loop-wip. Interim, 01:12Z: four contradictions verified by reading, more being checked.

## Contradictions, by weight (interim)
1. **The idle step's tank gate is built twice.** Step-pass cure 2 (#5186) lowers the tank set-point to the gate on every idle step without a power switch, unless the tank is under the tap's minimum. Hybrid-source shape 4 adds `or inp.source_heats_tank` to the same line (`pump_arbiter._idle_row`, `charges = ...`; `supply_on` is None without a switch, so the gate is never written there today). Its Yes needs the tank at or over the minimum, which is step-pass's own condition. Built after step-pass, as planned, the hybrid's idle test is green before its code. Change, in the hybrid-source note (sections 2.4 and 7): re-run `spike/idle.py` on step-pass; keep `source_heats_tank` for `_sweep_tank_cold` only, unless a row still reads the full set-point.
2. **Five carries of the power loop have no builder.** The roster parks the rows of R12-SEAM-actuation-feedback-P2 on R13-SEAM-STEP-PASS (its carries 5, 6, 7, 8, 10); the step-pass builder refuses them as the power loop's ground; R13-SEAM-POWER-LOOP has no carry in the roster and its note names none. Change, in the power-loop note: one line each (taken, or refused with a number).
3. **The frequency rule lands in two shapes.** freq-split-ready answers "does this pass serve another duty" outside the pass, on copies of the record with a clock of its own (`pump_arbiter.barred`); step-pass rules that shape out and answers it from the served record. Step-pass's base has neither `PumpSignals.plan_split` nor `barred`. Change, in step-pass: keep `plan_split`, delete `barred` and the `rec` arguments of `_served` and `_share` at the rebase.
4. **Retry bound of the arbiter's slots and the disinfection switch's claim have no owner.** The write door names the hold ledger for both (its limits 5 and 8); the hold ledger keeps `ArbiterState.retry` unchanged and the switch outside `HOLDS`; step-pass changes the switch's tries (cure 7).

## Unread so far
safe-stop, pause, thermostat (x1's); the tests of each branch.
