revise 85255cf1e33cd19cdf69dc060c69cabedecd3052

Batch R + Combi, the physics review. Base 1e387fe8b4. All harnesses are mine and lie in `harness/`; the author's were not used. Production paths are under `custom_components/heatpump_optimizer/`.

**In short.** The engine is sound: heat is conserved, both engines converge on the same physics, and the migrated store plans better than the one node did. Three things block: a disinfection cycle charges a combi store above the maximum its owner entered, saving an unrelated setting answers the store question for the owner, and the layered-store tests do not run at this head and would stop again if the first fault were repaired.

## Blocking

**B1. A due disinfection plans a combi store above its entered maximum.** `thermal_model.py:979` (`dhw_cycle_temp`), read by `dhw_hard_max_temp` (`:964`).
- Claim: `dhw_tank_setpoint` (`:955`) is held to `buffer_max_temp` and `pump_max_outlet_c`, the cycle is not. Both layers are one vessel, and the field's own text says "The tank is never charged above this, however cheap electricity is."
- Measured, 500 L coil store through the real migration, cycle due, 0 C outdoors, warmest top in the plan:

| entered maximum | base | head | head, cycle held to the two limits |
|---|---|---|---|
| 50 | 50.00 | **60.00** | 52.89 (the start was 53.0: only cooling) |
| 55 | 54.84 | **60.00** | 55.00 |
| 58 | 57.03 | **60.00** | not run |
| 70 (null) | 60.00 | 60.00 | 60.00 |
| separate tanks, buffer maximum 55 (null) | 60.00 | 60.00 | 60.00 |

- How it fails: an upgraded house with a maximum under 60 C has its store charged up to 10 K above it at the next due cycle.
- See it: `limit.py <tree> cap`; the third column is `ablate.py`, a patch in memory. With the limit held the target is not reached; the measured-peak notice (`running_cycle.py:158`) should then tell the user, as at the base. That path was read, not run.
- Carry: R12-OWNER-COMBI-LAYERED

**B2. Saving any other field of the building page answers the store question.** `config_flow.py:584` (`_combi_store_shown`), `:592` (`_combi_store_finish`).
- Claim: the page shows `unasked` as `layered` and stores what it shows. The notice stands only while the value is `unasked` (`issues.py:209`), so it is cleared and does not return.
- Measured through the real options flow, changing only the tank room temperature from its default to 19: `combi_store` goes from `unasked` to `layered`, and `combi_charge_below` 0.0 is added.
- How it fails: the approved design keeps the notice until the owner answers. The plan is the same that day (both are share 0), but the owner of a mixed store is never asked. The design's own table puts that error at up to 5.10 of 10.4 kWh of hot water missed.
- See it: `flow_unasked.py`.
- Carry: R12-OWNER-COMBI-LAYERED

**B3. The tests of the layered store do not run at this head, and binding the missing name does not repair them.** `tests/features_model.py:14492`, `:15792`, `:15661`.
- The file stops at `:14492` in a NameError: `_oy_ev` is bound nowhere. 86 of its 963 `R.check` calls stand after that line, both `R12-OWNER-COMBI-LAYERED` sections (`:15690`, `:16118`) among them. The box `ciproxy-brc-model-85255cf1` shows the same stop. This fault is inherited: the base has it at `:14588`.
- **New in the batch:** run alone, the layered section stops at `:15792`, because it reads `thermal_model.buffer_capacity`, which this head does not have (it is in `emitters.py`); `:16018` reads it too. The 11 checks from there to `:15957` never run: the heat below with a wood tank and with zone groups, the refusals, the set-point split, the allowlist of `dhw_setpoint` readers, the lower probe. The rest of that section passes (22 checks, 0 failed).
- **Also new:** the batch's own check on `slab_heat_transfer=0.0` (ends near `:15665`) fails: `held_groups_2z:0.0:nan,nan,nan`. `sysid.py:235` (`_held_groups`) divides by `zones.k_slab` unguarded in the valved branch. Commit a955df6c49 had repaired this; the head no longer has the guard. It needs a slab group with no transfer and no emitter share, so it is rare, and the base has the same line.
- How it fails: these checks are the batch's evidence for its carries, and none of them has been seen green at this head.
- See it: `dead_tests.py <base> <head>`, `blocked_checks.py <head>`, `tail_only.py <head> 15690` and `14777`. The tail run skips the file's earlier top-level statements, so its NameErrors on other sections are its own and count for nothing; the three faults above do not depend on it.
- Carry: R12-OWNER-COMBI-LAYERED

## The seven questions

**1. Energy: conserved.** Zones, slab, valve, buffer and hot-water tank together, with a draw, a charge and standing losses at once: at most 0.004 kWh a step and 0.15 kWh a day, at share 0 and 0.7, at 15 and 30 minutes, with the lower part full and with an outlet limit. The idle null row has the largest residual (0.15), from my reading the tank loss at the start of a step. `balance.py`. Its two "two floors" rows did not switch the second floor on and count for nothing.

**2. Without a combi tank: no plan is identical, and the difference is explained.** 73 matrix rows and 9 of my own, 24 h: 0 of 82 bit-identical. Null: the base run twice, 8 of 8 identical. On 54 rows power and cost are the same and only predicted temperatures move. The hot-water plan is the same on all 82.
- Cause: the time stepping. The same plan walked at 1 minute in both plants gives the same rooms, slabs and valved tanks to 0.02 K. At 30 minutes the head is no further from that than the base (median 0.17 against 0.19 K).
- Cost, both plans walked in the 1-minute plants, end heat counted: -0.17 to +0.67 %, mean -0.007 %. The plans' own figures say up to +2.19 % (row 9). The brief's band is -0.09 to +0.72 %; the gains go past its lower end.
- Comfort: K.h under 20 C moves by at most 0.4 on the 26 rows with the largest cost change, and none goes over 23 C.
- One track is not explained by the time step: note N1.

**3. Carries:** the table at the end.

**4. Small direct group, two zones, start hysteresis.** `combi_lines.txt`.
- Small group (10 %) fed straight from the store: no room over 21.4 C, against 28.3 C at the base in winter and 33.1 C on a mild day. Tap under 45 C: 16 to 24 K.h, against 177 to 264. Without that group the figure is the same 16 to 24, so the group costs no hot water. The pump uses 39 to 43 of 120 kWh in winter.
- Two zones on a layered store: rooms 18.5 to 21.2 C, the same as with separate tanks.
- Pump's own hysteresis of 0, 4 and 8 K: 0 starts above the start line on all 18 rows.

**5. Removed code.** All 82 houses without a combi store plan without an error, among them wood tanks, two floors, zone groups and no hot water. I found no removed function that such a house still needs. Cooling was not run.

**6. New thresholds.** `COMBI_TAP_MARGIN_K` 4.0, `COMBI_UPPER_SHARE` 0.5, `COMBI_CHARGE_BELOW_UNIFORM` 0.7 and the effectiveness floor 0.1 each have a reason in the design or beside the constant. No branch for one house was found. The missing limit in B1 is the reverse: a general rule applied to one of two temperatures.

**7. Upgrade from v11.3.5.** 13 stored settings migrate, and a second run changes nothing (`migrate.txt`). The volumes add up to the store plus its potable litres. An option that was off, or on without a valve or hot water, stays separate tanks. The plan changes a lot, for the better in the model: at -10 C the day costs 35.7 against 105.3, and the tap is under 45 C for 16 against 109 K.h. These are each engine's own figures, not a common plant, so the size is not proven.

## Notes

- **N1.** Without a valve the head lets the buffer cool and never warms it: from 40 C it is 3.8 K lower after a day (200 L) and 6.3 K (35 L), while the base holds 40. The rooms agree to 0.003 K. On a longer horizon the published buffer line falls to the room's temperature while the pump runs. `node.py`.
  Carry: R12-ONE-ENGINE
- **N2.** Nothing carries heat up from a lower layer that is hotter than the top. With a price step of 1 to 15 at -5 C, 2 of 8 rows charge the lower layer to 70 C under a 55.9 C top, for 7 steps. With ordinary prices none did. The error is on the safe side for the tap. `inv_head.txt`.
  Carry: R12-OWNER-COMBI-LAYERED
- **N3.** A store whose maximum cannot serve the tap says nothing. Effectiveness 0.6 with a maximum of 55 C gives 37 C at the tap against a minimum of 45. The form (`config_flow.py:3760`) compares with `dhw_setpoint`, not with what the tank needs. The base missed this too.
  Carry: R12-OWNER-COMBI-LAYERED
- **N4.** `tests/optimality.py` has one failure that is new at this head: `dhw|one|winter_narrow|shoulder` is still claimed as a gap and has closed. Read from the box `ciproxy-brc-backtest-85255cf1`, not re-run.
  Carry: R12-ONE-ENGINE
- **N5.** Texts naming deleted code: `optimizer.py` `_co_optimize` ("combi stores return `_combi_flux_exchange` directly", which is no longer so) and `:1213` (`_emitter_need`), `emitters.py:407` (`heated_by`), `heat_price.py:93`.
  Carry: R12-ONE-ENGINE
- **N6.** `optimizer.py:1688` (`_with_dhw_power`) reads the charge below at one middle temperature, the joint walk at the tank's own. It only acts at share 0.7. Its size was not measured.
  Carry: R12-OWNER-COMBI-LAYERED

## Carries

"Test" names what stands in the tree. I did not mutate the code, so "would turn red" is not proven for any row. Rows of R12-CLASS-CLOSE-PRODUCT are counted from 0, which is what fits the brief's words on 4 and 8.

| Carry | State | Where, and the test |
|---|---|---|
| COMBI-LAYERED: two tanks for one store | built, B1 open | `thermal_model.py:1200`, `:1218`; `features_model.py:15690` on: does not run in the file; its first part passes alone (B3) |
| COMBI-LAYERED: the heat below has its own path | built | `valve_store.py:203`, `zone_physics.py:416`, `thermal_model.py:3617`; `features_model.py:15792` on: raises (B3) |
| COMBI-LAYERED: ask once, with a safe default | partly, B2 | `repairs.py:168`, `issues.py:201` |
| COMBI-LAYERED: small group in winter | built | question 4; no test found |
| COMBI-LAYERED: the pump's start line | built, already in the base | `dhw_start.py:29`; `features_plan.py:2078` |
| COMBI-LAYERED: the one known live installation | not made | known, the author's |
| tank-credit: heat priced over the span | built, already in the base | `heat_price.py:52`; `features_plan.py:10987` |
| tank-credit: IndexError on a negative deficit | built | `heat_price.py:72` returns 0 first; `guard_pins.py:11705` |
| tank-credit: held state of two floors | built | `optimizer.py:1079`; `physics_metamorphic.py:515` |
| ONE-ENGINE, P1: one list of zones | built | `zone_physics.py:501`; `features_model.py:14777`: does not run in the file (B3) |
| ONE-ENGINE-P3: the direct slab's curve | built | the branch is gone, `valve_store.py:935`; no test looked up |
| CLASS-CLOSE 4: next try after a failed cycle | not built | `legionella.py:832` is unchanged, 24 h. The example no longer fails in the plan: at -15 C the head plans 60.0, the base 45 to 48 |
| CLASS-CLOSE 8: due cycle reached, or the user told | partly | reached at 0 and -15 C. Outlet 55: plans 54.9, and the notice's condition holds (worked by hand). Maximum under 60: B1. Away is not tested: my away setting changed nothing. No combi test found |
| CLASS-CLOSE 27: the planner's walk against the joint walk | built by deletion | the exchanged flux and its walk are gone |
| CLASS-CLOSE 55, 56: no rule on the direct group | built | the piping condition is gone; question 4; no test found |

Not a final approval in any case: the comparison with the live installation is still to be made.
