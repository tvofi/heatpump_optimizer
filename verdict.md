Design review: revise 738a563d039e6f3a2cd4ebdaad29d1c13dd018ed architecture-unsound

Round 1. Read at base `c2f41ca8ac`. Line numbers are that tree's, under `custom_components/heatpump_optimizer/`. Method: code, note, prework and the finder's harness source were read; nothing was rerun, so the note's spike figures are taken as reported and the numbers below marked (derived) are arithmetic on the note's own law.

The seam (`pump_arbiter.py` calling `duty_legs.py`, `dhw_start.py`, `freq_control.py`), the leg level of section 2, "dropped, never forced", and the 4405 interpolation are sound and need no change of direction. Five points need a revise.

## Revise points

1. `architecture-unsound` -- section 3, `charge_open(open before, tank, start temperature)`. It is called the twin of `startable_steps`, but omits that function's fourth input, `charge_running` (`dhw_start.py`, `startable_steps` and `drop_unstartable`, #3440). A charge already under way when the plan's run opens (the pump's own start on an idle step, or the tail of a hot-water boost) has a tank at or above the start temperature. The solver keeps that charge (`with_dhw_under_way`, `pump_signals.py:379`); the arbiter would judge the run closed and drop it. On a both step it then writes Heating and ends a running charge. The note uses running evidence only after a restart. Fix wanted: a run also opens on the charge-under-way reading the solve uses (observed duty first, then the settled class with the mode), and a table row for "tank 45, charge under way as the run opens" showing it kept.

2. `class-open` -- section 3, `_arbitrate` alone gets the plan copy. `_lead_mode` (`pump_arbiter.py:1940`, called by `write_supply`) builds its own inputs and calls `_step_duty` and `_served` on the undropped plan. With a power switch configured, a dropped step that starts from off is written DHW mode ahead of the switch-on. The next pass then writes nothing (hot water only, now idle) or Heating (both), so the table's "no mode write" is false there. `step_supply` (`:2044`, read by `cycle_supply`, `_supply_half` and `supply_hold`) also still commands the switch on for a step now served as idle. Fix wanted: one place that yields the effective plan, read by `_arbitrate` and `_lead_mode`; a stated decision for `step_supply`; and a power-switch row in section 5, which has none.

3. `architecture-unsound` -- section 1, `cv` on Return is `_flow_inlet_c`. That is a ladder (`flow_anchor.FLOW_INLET_KEYS`): pump return, then buffer tank, then floor return. Only the first is the controller's controlled temperature; the module's own comment puts the floor return behind a buffer "below the tank". The new law has no integral action, so a reading d K below the controlled temperature settles at booked minus d/2 kW (derived from 2.0 K/kW): 3 K gives 1.0 kW instead of 2.5, at the harness's modulation floor, where the pump stops. Today's nudge integrates such an offset out. The section 5 row "buffer, mixing valve ... the unit still names `cv`" therefore does not hold. Fix wanted: on Return, `cv` is the pump-loop return only, with the other rungs treated as "not read"; or a law that removes a constant offset.

4. `harness` -- the evidence for the law uses ideal sensors. The finder's `Pump` has no sensor offset or lag and no fixed-speed start programme (it starts at 1.0 kW and integrates), and its cells hold one planned run. Three things the note relies on are thus unmeasured:
   - An offset between Home Assistant's supply sensor and the controller's own: 1 K is 0.5 kW, twice the tolerance (derived).
   - `FEEDBACK_DOWN_K` on supply. Its 0.3 K is justified in the code by a 0.1 K *inlet* rise between passes; supply moves with the draw as well.
   - Dropping the 5-minute hold after a start, which `FEEDBACK_START_HOLD` documents as covering a 3-minute fixed-speed programme on the reporting install.
   Fix wanted: name these arms (offset +/-1 K, start programme, two planned runs) and their acceptance in the evidence plan.

5. `class-open` -- section 4, `_commanded_split`. The note names it as the frequency target's one call; it has 12 call sites. Besides frequency they include the heat-loss, heat-span and slab learners, the COP fold and its reference curve, the accuracy record and the experiment. Zeroing a dropped charge there may well be right for all of them (the docstring's rule is "as the pump can serve it"), but the note traces none. It must also state: the latch is judged for the current step while learners read the elapsed interval; a boost, disinfection or experiment action must not be zeroed; and with pump duty Off `apply` returns before `_arbitrate`, so a latch left from Control must read as unknown. Fix wanted: that trace, or the drop applied only in `_command_frequency` and `_freq_view`.

## The orchestrator's three questions

**1. The default "no loop where the controlled temperature is not read".** `decision: owner`, still open. It is the safer default for an upgrading install, on the note's figures. Today's loop gives up to 11 starts for one planned run in 10 of 12 cells; without it, 4 of 12 cells exceed one start. Compressor starts cannot be taken back, while extra heat shows up in the room and tank readings the next solve starts from. It is not free: with this default 4403's cell goes from 2.32 to 3.54 kW against 2.5 booked, so on these installs the excess of 4402 and of roll-up 4747 becomes the normal state, and 4747 cannot be closed as fixed for them without saying so.
What such a user sees (pump duty Control, unit Flow, a power meter, no supply sensor, "Follow the planned power" on, which is its default):
- fewer compressor restarts inside a heating run;
- measured power above the plan on part-load steps, by about 0.5 to 1.0 kW at 2.5 booked in the harness, with a warmer supply;
- the option still on, but doing nothing.
Condition for the ruling: the inactive loop must be visible. The option text and the supply-sensor text must say the sensor is needed on Flow, and an attribute, diagnostic or repair should say why the loop is off. The note edits the option text only to replace the nudge.

**2. The known limit, inlet starting under the gate.** Yes, on starts it is a regression: 6 of 12 cells take two starts, against 1 of 12 today. On power it is an improvement: 7 cells outside 0.25 kW against 12, and a mean of 2.30-3.58 against 3.43-3.91 kW. On Return the gate is 20 °C, or the entity's minimum where higher, so it needs a return at or below about 20 °C, as after a long stop; the arm with an entity minimum of 15 falls back to 1 cell, today being 4. One extra start is tolerable only if it is not repeated on every cold run. The note does not say whether the re-referenced stop memory, which outlives the run, prevents the second start of the next run, and one planned run cannot show it. Fix wanted, with point 4: the two-run arm, accepted at no more than one extra start over both runs; if it repeats, the trade becomes a `decision: owner`.

**3. No budget raise, one call in `coordinator.py`.** One call: confirmed as feasible. `solve_fields` already receives the record (`coordinator.py:6223`), so only `_commanded_split` changes, subject to point 5. No raise: not shown. Every metric in `tests/structure_budgets.json` is at zero headroom at the base.
- `coordinator.py`: a net added line inside the class raises `max_class_loc`, `class_excess_loc` and `module_excess_loc` by one each. Removing `_nudged` pays for none of the class metrics. The payment must be inside the class; tightening `_commanded_split`'s own docstring is enough.
- `pump_arbiter.py` is 2414 lines, 414 over the module limit. The removal is `_nudged` (14 lines), a few lines of `_sampled` and two constants; `FEEDBACK_WINDOW` stays in use by `_kept`. The additions are the law, the `cv` read, the start fallback, the plan copy, a new input field and the leg level. The two are not obviously equal.
Fix wanted: a net line count per file, with the latch and the plan copy placed in `dhw_start.py` or `duty_switch.py`, both under the module limit.

## Checked and accepted

- Sibling readers of `power_schedule` in the arbiter: `_step_kw` feeds `_level_kw`, `_feedback_on` and `_nudged` only, as the note says.
- #4859 changes no line naming the start-lift, start-below, step-target or running-rule functions. #4854 and #4843 overlap as described. All three were open when read.
- In flight: `r12-seam-inputs-freshness` edits `freq_control.resolve_reading` and `r12-seam-entity-metadata` names `arbiter_record.py` and `pump_arbiter.py`. No seam is claimed twice, but the note's order section names neither.
- Section 3's reason for not using 4404's harness as acceptance is right: that harness never re-solves. The companion harness is the correct instrument.
- 4402's command as filed gets worse (3.81 to 4.00), because it declares Flow on a pump regulating its return. The note discloses it; the pull request body must too.
- Size L still fits.

## Notes for the fixer

- `_step_duty` advances the hot-water lease (`held.dhw_since`). The ledger wants the duty before the drop and the write the one after: do not run it twice, and do not let a dropped stretch run out the lease into the baseline row. Carry: R12-SEAM-actuation-feedback (item dr-1)
- `ORIGIN_FEEDBACK_START` means "today's target" to `draw_range`; the start write is now the floor. Re-check that reader and `pass_origin`. Carry: R12-SEAM-actuation-feedback (item dr-2)
- `flow_anchor.py`'s comment that the outgoing temperature is never an anchor stays true of the floor; say there that the loop reads it. Carry: R12-SEAM-actuation-feedback (item dr-3)
- `prework/r12/4405` edits two checks in `tests/features.py`; re-verify both at the rebased head. Carry: R12-SEAM-actuation-feedback (item dr-4)
- Rebase over `r12-seam-inputs-freshness` if it lands first (`freq_control.py`). Carry: R12-SEAM-actuation-feedback (item dr-5)

Decisions open: `decision: owner`, the default where `cv` is not read (question 1). Token count: not reported by this seat's harness.
