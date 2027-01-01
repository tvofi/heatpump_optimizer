# R13-SEAM-LEARN-EVIDENCE: what an interval is evidence of, and for whom

Base `d162a52a6ae45f8774d5795d4018bd75d8fc53a0` (r13-hotfix-joined). Plan `e4dd4e526652eb91e5290cbb87befd3b7184daf6`, ADR-R13-008. Size L, one pull request.
Evidence: `spike/` on this ref (`prototype.patch` never merges; figures in `spike/RESULTS.md`).

## Owners, after the change

| fact | owner | who asked it before |
|---|---|---|
| what the pump served in an interval, and who says so | `heat_energy.py`, `HeatEnergyMeter.attribution` | `attribution` and, separately, `unplanned_charge`, which each caller had to remember |
| whether a sample may teach | `learning_freeze.py`, `reason` | the same, but on what stood at the cycle's instant |
| whether the sensors were sound | `learning_freeze.py`, new `sensors_unsound` | `_inputs_unhealthy` in `coordinator.py`, through the learners' freeze |
| which keys, sensors, anchor and count a learner has | `fabric_learning.py`, new `LEARNERS` | `SENSOR_LEARNERS`, `_FACTORY_VOID`, `_gives_way` in `thermal_learning.py`, `superseded` in `dhw_learning.py`, loose keys at each freeze question |
| how far one sample moves the heat-loss scale | `fabric_learning.py`, new `loss_trust` | one constant |

## Shape

**1. Sound sensors (#5412), first.** `sensors_unsound(facts, keys)` answers a pump fault, an offline pump or an unusable reading, nothing else. Defrost, boost, cooling and a stove leave the day healthy. Later commits change when learners refuse, so this must already stand apart from them.

**2. One row per learner (#5120, #5374, #5375, #5372).** `Learner(keys, fitted, needs, anchor, count)`. A replaced `fitted` sensor voids the keys. An unusable `needs` sensor freezes, and `needs` is narrower: a silent supply sensor must not stop the COP learner. `SENSOR_LEARNERS` becomes a view of the rows, as does the thermal part of `_FACTORY_VOID`. The freeze question takes the row, so no caller lists keys: the heat-curve row needs the lower sensor in a two-zone house, the defrost row the outdoor one. A value with no samples gives way by one function over `anchor` and `count`. `comfort` has no sensor: it is the resident's own answer. A moved or recalibrated sensor keeps its id and cannot be detected: `docs/configuration.md` says so and names the reset buttons.

**3. One answer per interval (#5175, #5132).** `Attribution` gains `by`: `seen` (the duty reading), `tank` (the tank rose and the plan asked no hot water, **idle plans included**), `asked` (the plan alone), `missed` (a duty reading that sees this house did not see this interval). `unplanned_charge` is then `by == tank`. `missed` refuses space-heat, store and delivered-ratio samples; energy is still booked on the plan's split, so the lines sum to the meter. Three limits keep houses learning:
- A combined mode ("heat and hot water") is a live answer that names no duty: `asked`, as today.
- A reading that has seen no interval for 3 h cannot see: `asked`. Without this, an entity that flaps at every read stopped all learning in the prototype.
- A house with a heat counter leaves `missed` to the span, which already refuses it.

A counter's step is split over the time **since its last step**, not since its last read, at most one span back. A late counter then taints the span its heat falls in.

**4. The interval, not the instant (#5347).** `_freeze_facts` reads defrost from the open `DefrostWindow`. Only kinds that read an instant (metered heat, store, ceiling) refuse it; kinds that replay the interval fold it, since the model's learned derate carries the loss. Offline, fault, cooling and external heat have no such term, so they refuse the whole interval: a mark per signal with its last bad instant or `last_changed`, judged by `drift.departed`, the rule the supply departures use. An indoor sensor silent mid-interval and back at its end still folds: both ends were read.

**5. A bounded step (#5373).** Once the scale is settled (the existing confidence gate), one sample pulls it at most 20 % per hour it spans, before the same 2 % weight; a young scale keeps the 50 % region. Same rule for the zone ratios in `zone_learning.py`. No new state.

**6. Small.** `probe_install` names no frequency write on an on/off compressor (#5098). `_resolve_away` calls `void_pending` on the hot-water record at both edges; promises the away plan files are still scored (#5349). `_current_humidity` refuses a forecast row more than 1.5 h away.

## Measured

| question | base | prototype | null control |
|---|---|---|---|
| idle-plan charges booked as space heat, 5 houses, 1 day each (finder's) | 12.6 kWh | 0 | pump naming its duty: 0 and 0 |
| spans given a space figure over an unseen charge, counter 10 or 15 min late | 8 of 8 | 0 of 8 | no charge: 8 of 8, same errors |
| scale move, 8 h opening, loss x1.75 / x2.2 / x2.8 | +0.171 / +0.171 / +0.085 | +0.032 / +0.032 / +0.017 | closed: +0.002 and +0.002 |
| learner groups whose answer depends on where in the interval a defrost sat (finder's) | 14 of 16 | 0 | |
| groups folding a pump fault, offline, cooling or stove that ended mid-interval, 3 houses | 3 of 3 | 0 of 3 (marks patched in the script) | clean cycle: same folds |
| learned values that outlive a replaced sensor | 17 of 21 | 0 | same ids, and an upgrade: 0 voided |
| plant states that spoil a snapshot day | defrost, boost, cooling, stove | none | offline, fault, unread: still spoil |

**Cost of 5.** A settled scale whose house changes by 30 % comes within 5 % in 3.0 days instead of about 2 (3.9 and 5.1 with a 0.1 K sensor), and rounding adds +0.8 % bias. An opening in a house's first days is still learnt.
**Not improved.** A late counter whose charge was *seen* still misreads spans by about as much (mean +0.24 kW; base +0.29 at 10 min, +0.10 at 15).
**Houses** (`spike/houses.py`, 200 intervals): indoor sensor only, no mode entity, steady, combined and flapping mode, no power meter, no hot water, two zones, lower sensor dead, heat meter: same number of folds on both. Values are identical to the printed digits except the two without a power meter, where only rule 5 acts. That rig solves no plan, so those two compare folds and not the scale's value. A mode entity that flaps every second interval folds 100 of 199.
**Suites on the prototype:** guard pins and setup check pass whole. One check each moves in `tests/features_inputs.py` (a counter flat through an unseen excursion "keeps the whole-unit rule": that is #5132) and `tests/features_surface.py` (a defrost freezes the ratios): both are rewritten with the reason. `tests/features_model.py` needs three edits (`spike/tests-adapted.patch`): a stub of `unplanned_charge` becomes one of `attribution`, an indoor sensor now voids 7 records and not 5, and a dropped argument; with them 1 of 1227 moves, the order of reasons where a defrost used to refuse a space sample.
**Architecture score** of the prototype: dS -0.0298, two literal clones and one footprint row up. It adds `LEARNERS` without yet removing `_FACTORY_VOID`'s list, `_gives_way`, `superseded` or the dead `space_evidence`; the fixer's diff does, and must read no worse than 0.

## Refused

- *Hold folds while the detector's statistic is above zero* (the finding's own fix): it holds +0.000 during the opening and commits +0.135 and +0.112 afterwards at x1.75 and x2.2, which never trip it. Added to rule 5 it gains 0.015 at x2.8 alone, for a queue with a lifetime.
- *Refuse every interval that held a defrost*: a half to a third of the folds, and the scale is no nearer (any phase 0.885 against 0.896; at -12 C 0.921 against 0.927). Folding them all: 0.897 and 0.927.
- *Bound at half this size*: a 30 % change was not reached in 10 days on one seed of two.
- *Weights per source inside each learner*: eleven rules stay (ADR-R13-008). The heat-loss basis already gives way to the first meter.

## Order, tests, mutation targets

Commits 1 to 6 as above; each stands alone. Failing first: the finder's `idle_charge.py`, `m3_open_window.py`, `m3_learner_freeze.py matrix`; `spike/late_counter.py`, `swap.py`, `snapshot_day.py`, `marks.py`, `small.py`, each with its null. Three twin harnesses the issues name are on no ref found; these replace them.
Mutate: the `by` branches, the 3 h limit, the since-last-step window, `loss_trust`'s gate, the `_INSTANT_KINDS` set, each row's sensors (a check that every key passed to the freeze question comes from a row).
Claims: none expected; no solver line moves. Not run: `tests/generality_matrix.py`, the golden suites. An on/off compressor with a stored frequency control may plan differently (#5098): claim it if a fixture shows it.
Siblings: `grep -nE 'Sample\.|attribution\(|unplanned_charge\(|ran_hot_water\(' custom_components/heatpump_optimizer/*.py`. `draw_range.space_share` repeats "no ask means space" and takes the meter's answer instead; the dead `learning_freeze.space_evidence` goes.

## On updating

No store version moves. New sensor ids are adopted at the first save and void nothing. Old snapshots keep their tag; the next weekly one is judged by the new rule. Settled scales stay and move more slowly.

## Neighbours

`coordinator.py` after R13-SEAM-ENTITIES and before R13-SOLVE-INPUTS; `store_schema.py` after R13-DAY-RECORD; `thermal_learning.py` after R13-LEARNER-LAWS. Of the five small repairs, `-freq-split` edits `_commanded_split`, which attribution reads: keep its behaviour, no line is shared. `-store-save` touches the saves only.
Carries: #4749 and #4750 close at merge, all seven members are closed. Kept as rules here: one sample moves one learner (a tank charge teaches no space learner); the edited tank's standing loss (both tanks already carry a volume anchor at the base). Dismissed: N12, answered in that design's section 8. To R13-COP-LEARNER: one reading a cycle, the COP slope default, unconfirmed self-modulating readings. To R13-EMITTER-KNOWN: the valve's false shift without a pump entity. To R13-LEARNER-LAWS: unknown gains in the heat loss. To R12-SIMPLIFY-P11: the removed code still on main. Open: the resting-draw item and the two live-bundle figures, whose texts are not in the tree.
