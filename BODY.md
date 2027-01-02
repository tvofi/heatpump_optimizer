Between two cycles the pump was driven by two tickers, and each row asked the configuration again what the house can do. So a value could come from the step before, and two answers could differ. Now one pass runs each minute in the cycle's own order: the action of a new step is cut, then the arbiter's row, the power switch and the other writes follow (ADR-R13-002). Every row reads one record of the house, and every reader of the plan gets the plan the pump serves.

Closes #5083

Closes #5092

Closes #5103

Closes #5104

Closes #5186

Closes #5210

Closes #5211

Closes #5236

## What changes for a house

- **Hot water off: the tank is the pump's own** (#5092). No set-point is written to it. The mode is moved only out of one that does not heat. Switching the option off gives the set-point and the mode back.
- **No power switch: an idle step asks the tank for no charge** (#5186). The hot-water set-point goes to its gate there too, unless the tank is too cold for the tap.
- **A mode entity with single duties only goes back to Heating** when the plan ends, goes stale or the lease lapses (#5236). While its tank is too cold for the tap, a disinfection runs or a person boosts hot water, tank and house take turns of at most one lease.
- **A hot-water run the pump would not start no longer switches it on** (#5083). Draw and on-flag go together, for the switch, the minimum run and the early cut-off alike.
- **The disinfection switch goes on in the minute its step begins** (#5210). Its guard asks the mode the entity shows now. A refusal is owed and asked again each minute, and uses up no try.
- **At a step's first minute the tank gets that step's temperature**, not the one of the step before (#5211).
- **The heating circulation pump stands on an idle or hot-water step** where no heat curve is commanded (#5103, #5104). It runs on where a tank of 100 litres or more, a fire or a second source heats the rooms, while the heat pump heats the house outside the plan, and where no thermometer is read.
- **The compressor frequency asks the mode the pump shows now** (#5209's class). A person's Cool between two cycles has no later step's frequency sent. A mode call that fails is made once a minute, before up to twice.
- **A cycle that hangs no longer hides that the plan was let go.** The minute's hand-back publishes it, once.

## Design

- `step_pass.py` is new: the minute pass, its wiring and the tail's writers. `pump_arbiter.py` keeps the row.
- A row in a device call that never returns holds back neither the switch-off nor the tail. A switch-on waits for it, as it leads with the mode.
- After a stale plan's supply has been handed back, the row has a ticker of its own, so the house is not left without one.
- The frequency split's rule is unchanged. Its own call of the arbiter ahead of a write is gone, because the row runs ahead of it in every pass.
- The learners' split is theirs alone and unchanged: the mode the cycle read.

Alternatives: a re-cut inside the supply's ticker only keeps two clocks. Zeroing only the draw, or only the flag, of a refused run still switches the pump on once.

A snapshot with neither a charge to carry nor a closed run copies no plan, so the loop's calls per cycle fall below the base's on all five labels.

The branch stands on the hold ledger (9e4fa3f13fad) and the frequency split with its repair (22d6a213f683), both merged. The edits of `coordinator.py` are one last commit of their own.

## Head

`d8cb414b84bde148b48dd60f5c19b8a7ff3d11c7`

## Mutation proof

Each line broken alone; the block of `tests/features_actuation.py` or `tests/features_cycle.py` that pins it goes red. One entry per site in `tests/mutation_ledger/killed_by/`, its reason naming the mutant and the count of red checks.

- `duty_switch.plans` without its answer, `_cut_step` and `served_plan` switched off: the checks of #5083 and #5211.
- The `hot_water` branches of `_mode_for` and `_dhw_write`: #5092.
- `step_pass`'s order, its waits and its owed writes: #5210 and the hung-call checks.
- `heats_house`: #5103 and #5104. The lease's own stretch: #5236.
- The fifteen sites the two bases had left unpinned are driven and pinned here too, so the changed scope stands at 0.

## Null control

The tree before is the two bases merged (0aabec969f).

- The checks of #5083, #5210 and #5211 fail on the bases and pass here. The other five fail there by the finder's harness and pass here. Eight of eight houses with hot water off were written to, none is now (#5092). An idle step asked the tank for a charge for up to 90 minutes, now none (#5186). A select with single duties kept the house without heat for up to 180 minutes, now none (#5236). The circulation pump stood in 0 of 24 idle houses, now in all 24 (#5103, #5104). By the finder's harness a disinfection was off for 246 minutes, now none (#5210).
- 432 curated houses, three hours each, minute by minute: in every minute the same calls, but for the 72 houses with hot water off under Control. Those lose the Heating write and the set-point write, which is #5092. In 404 houses the calls inside a step's first minute come in the pass's order. No house breaks.
- The frequency's control, nine arms of a day: the same minutes off the plan in eight. In the arm where a person turns the mode to Cooling it is no longer sent a later heating step's frequency. What is stored differs in two arms, by a set-point written a minute earlier.
- That control's device now takes a mode as the call returns. It took it only after the whole pass, which read as one late minute.

## Figures

- houses_with_calls, moved_in_minute, moved, broken: `python3 dev/audit/harnesses/r13_write_door_null.py --before <tree at the bases>`
- wrong minutes, moved_learned: `python3 dev/audit/harnesses/r13_freq_split.py --before <tree at the bases>`
- loop_calls: `python3 tests/cycle_lane.py`
- unpinned sites: `python3 tests/mutation_table.py --scope changed --max 0`

## Red checks

`none`

## Known limits

1. That a standing space pump would cost a house with a tank comfort is reasoned, not measured in a closed loop. Such a house keeps its pump running, as today. Carry: dismissed: nothing changes there
2. A mode entity that shows no state at all keeps the cycle's last good reading, as before. Carry: dismissed: a missing reading is never guessed
3. The night hours are written in cooling too. They bound noise, which a person asked for in every season. Carry: dismissed: a person's own setting

## Carries answered

- A record marked loaded before it is read: fixed, with a check.
- The ECL110 read-back has no age. Carry: dismissed: it only decides whether an unchanged value is sent once more
- Circulation parts 2, 3 and 4. Carry: dismissed: refused here, each needs a new measurement on the layered store first
- The opening rule with no probe through a re-solve: checked, it holds.
- A hot-water boost with no combined mode: fixed, with a check.
- A hung cycle that publishes nothing: fixed, with a check.

## Forward-carry

- An idle step under the frost hold writes no frequency where no water set-point is configured, so the last one stands, as in v12.0.0. For its brief in `dev/programme/rosters/wave-r13-groups.json`, landed by the orchestrator. Carry: R13-SEAM-POWER-LOOP
- The pause that starts the pump by its own rule, the extra start without a mode select, and the two leads on the power loop. For its brief in `dev/programme/rosters/wave-r13-groups.json`, landed by the orchestrator. Carry: R13-SEAM-POWER-LOOP

## Friction

`none`

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
