Design review: approve d412c2206829b7f7e1d334f563e7a4fcb06b8329

Group R12-MOVE-M8-LEARNER-STATE, size L, second note. Read against main 659aa761a9d8, the base it names. No revise point is left. **One decision is still open (M8-DR4, start order), so no fixer starts before its ruling is quoted here.**

## Does `_reanchor_heat_loss` leave coordinator.py?

**Yes, whole.** On the prototype no definition and no call of it is left in `coordinator.py`; one comment there (line 5889) still names it.

- It becomes `ThermalLearning._reanchor` (`thermal_learning.py:1405`). Its three callers move with it: `async_load`, `restore` and `_async_earn_basis`. The law it applies, `zone_learning.reanchored`, stays where it is.
- For #4927 (house heat loss) and #4928 (solar share), the code that loads and re-anchors the learned value is then in `thermal_learning.py`, so that repair needs no slot on `coordinator.py` for it.
- #4926 does not depend on this move. The tank's rate is loaded by `StandbyCooling.load` in `dhw_learning.py`, which M8 does not touch, so that part can start now.
- The plan text read here (`plan/r12`, `plan/r12-simplify`: PLAN.json, PLAN.md, ADRS.md) names none of the three issues. The wait on M8 is known to this seat from its brief only.

## The first review, point by point

| point | answered? | evidence |
|---|---|---|
| M8-DR1, readers by name; diagnostics went empty | **yes** | The whole diagnostics download is in the comparison and is the same on every install. All five keys have a value on the `curve` install (for example `cop_scale` 0.902, `cop_samples` 89 on both trees). A sweep of the package found no code that still uses a moved name, only comments. The new check on a real coordinator is in the plan |
| M8-DR2, a learner with a second writer | **yes** | The four calls, and a fifth the designer found, are named methods. This seat listed every use of `_learned` outside the new module: all are reads or calls of its methods. The check itself is narrower than the note says, see M8-DR8 |
| M8-DR3, no setup matrix | **yes** | 23 installs with what folded in each. The two open rows now fold: zone groups 121 and 121, hybrid source 361 intervals. Rows still missing were run here and are the same, see M8-DR9 |
| M8-DR4, start order | **open** | Repeated in the note as a decision; no ruling found |
| M8-DR5, M8-DR6 | carried by the note | Part 2, bookkeeping |
| M8-DR7, P06 | still waiting | No handoff ref for R12-SIMPLIFY-P06 exists yet |

## Decision, not a revise point

`decision: orchestrator`: M8 against R12-OWNER-CIRCULATION-PLANNING. Its head 0d93479e41e9 is not in main, and M8's `after` list in PLAN.json (`plan/r12-simplify`) does not name it. Recommendation unchanged: add the edge and start on its merge. The move is scripted, so waiting costs a re-run, while going first would make the other branch redo 21 functions by hand.
- Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR4)

## What was measured

**Architecture score.** `vector.py` on main and on main with `proto/shape.patch`, then `score.py --delta`: **dS +0.6132, IMPROVES, no rise**. Terms: `coord_footprint` +0.2659, `coordinator_multiassigned_attrs` +0.3145, `literal_clone_copies` +0.0328. "After" is measured on the prototype, not estimated, and equals the note's figure. `tests/structure.py` on the prototype: seven budgets improve by the amounts the note gives, none rises.

**The note's 23 installs, re-run here: all the same, 783 of 783 lines each.** The highest sample counts match the note's table where compared.

**More installs, run here with the note's script extended.** All the same, 783 lines each:

| install | what it exercised |
|---|---|
| no indoor sensor | COP 167; house 0, as today |
| two zones, every fifth replay raises | 194 of 971 replays failed; split 104, house 86 |
| a house that cools; the same with two zones, valve and buffer | cooling read, and learning frozen for it, in 176 cycles each |
| other emitters, on/off compressor, old masonry house | house 125 |
| on/off switch written | 113 switch calls, the same in both trees; house 30 |
| space set-point entity written | 1 write, the same in both trees; house 32 |
| non-default pump duty mode with a buffer | buffer 4, COP 14 |
| two zones, valve, buffer, hot water, hybrid source, meters, room source, external heat together | split 127, 361 hybrid intervals, flow bias 249 |
| the same with a wood tank in place of the hybrid source | split 121, flow bias 232 |

**Control:** one added house sample changes 116 of 783 lines on `flags` and on the cooling house, so the comparison can see a difference.

**No setup gets worse.** The learned state, every parameter, the plan and the download are bit-identical on each row, so the owner's one number per row cannot rise. An independent plant would be fed the same plan twice; it was not run. D12's price, tariff, climate, language and unit axes were not run: they reach the learners only as readings or parameters, through lines the move does not change.

**Not run by this seat:** the test suites on the prototype (part 1 does not exist yet), the scripts on the circulation head, and the replay in a worker process for the failing-replay row (it ran in process, so that the planted fault was seen).

## Checked and accepted

- **Seam:** the module that loads, saves and rolls back the learners also folds them. The outside helpers that receive the store (`zone_learning.watch_of`, `replay_model`, the joint-gains moments) write nothing on it.
- **Simplicity:** no gate, threshold, constant or branch on the kind of house is added, so there is no special case to justify.
- **Sibling designs:** ten open notes read for this store. The zone-learner and learners-sysid notes moved parts into `zone_learning.py`, `fabric_learning.py` and `flow_lift.py`, which this move calls and leaves in place. M2's note names M8 as the learners' move. None claims the same state.
- **Moved names as text in tests:** far more places than the six the note lists use a bare quoted name (for example `tests/features.py:9352`, `:53676`, `:84057`, `tests/features_model.py:10337`, `tests/entities.py:51786` to `:51861`). About 30 places were read, not run. Each fails loudly when the name goes, so nothing passes empty, and part 1 will meet them.

## Notes for the fixer

- **The boundary check lets plain containers be changed.** Planted in a copy, `coord._learned.splits.clear()`, `coord._learned.cop_baseline.update({})`, `s = coord._learned.splits; s.clear()` and `getattr(coord, "_learned").freq_map.observe(...)` all pass `proto/oneway.py`; a set, an item set and a learner's own changing method are refused. No such place exists today. Extend the rule to any changing call on a chain from `_learned`, refuse `getattr` on that name, keep these plants as the check's own test, and state the renamed container as a limit if it stays one.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR8)
- **Add the installs above to `proto/bits.py`,** not only the three the note promises: the on/off switch, the set-point entity and the pump duty mode are missing from its matrix without a reason.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR9)
- **Two tests pass the coordinator as the owner of the zone groups' record:** `tests/features_model.py:11010` and `tests/features_surface.py:12966` call `zone_learning.watch_of(coord, ...)`. That record is looked up by owner, so after the move they would get a new, empty one and no error at the call. `proto/tests_map.py` does not rewrite them. Pass the store through the accessor.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR10)
- **Source scans that read `coordinator.py` alone** would no longer see the moved code once their stale rows are removed: the feeder scan at `tests/features.py:70817`, and possibly the list of files at `:71828`. Add `thermal_learning.py` to them in the same change.
  Carry: R12-MOVE-M8-LEARNER-STATE (item M8-DR11)

Seat token count: not reported by the harness.
