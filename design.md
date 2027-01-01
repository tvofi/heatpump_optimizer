# R13-SEAM-LEARN-EVIDENCE: what an interval is evidence of, and for whom

Base `d162a52a6ae45f8774d5795d4018bd75d8fc53a0`; origin/main `4989674191b5` has the same production code. Plan `e4dd4e526652eb91e5290cbb87befd3b7184daf6`, ADR-R13-008. Size L, one pull request. Third round: part 4, the exception in 2b and the house with defrosts are new; the rest stands as in the second.
Evidence: `spike/` on this ref (`prototype.patch` never merges; every figure below is in `spike/RESULTS.md`, second part, unless marked "round 1").

## Owners, after the change

| fact | owner | who asked it before |
|---|---|---|
| what the pump served in an interval, and who says so | `heat_energy.py`, `HeatEnergyMeter.attribution` | `attribution` and, separately, `unplanned_charge`, which each caller had to remember |
| whether a sample may teach | `learning_freeze.py`, `reason` | the same, but on what stood at the cycle's instant |
| whether the sensors were sound | `learning_freeze.py`, new `sensors_unsound` | `_inputs_unhealthy` in `coordinator.py`, through the learners' freeze |
| which stored keys a sensor taught | `fabric_learning.py`, new `LEARNERS` | `SENSOR_LEARNERS`, which lacked 17 of 21 pairs |
| whether a stored value was ever taught: the count rule | `fabric_learning.py`, new `taught` | `_gives_way` in `thermal_learning.py`, `superseded` in `dhw_learning.py`; house loss and the zone ratios loaded without asking |
| how far one sample moves the heat-loss scale | `fabric_learning.py`, new `loss_trust` | one constant |

## Shape

**1. Sound sensors (#5412), first.** `sensors_unsound(facts, keys)` answers a pump fault, an offline pump or an unusable reading, nothing else. Defrost, boost, cooling and a stove leave the day healthy. Later commits change when learners refuse, so this must already stand apart from them.

**2. One row per learner (#5120, #5374, #5375, #5372).** `Learner(keys, fitted)`: a replaced `fitted` sensor voids the keys; `SENSOR_LEARNERS` becomes a view of the rows. The first round's `needs`, `anchor` and `count` columns are dropped: no run needed them. The two freeze questions that lacked a sensor name it: the heat curve the lower floor's in a two-zone house, the defrost settlement the outdoor one.
- *Accuracy* has two rows. A new room sensor voids the room band (`lead_sigma`, `lead_counts`, `lead_pending`) and restarts the tracker's evidence date; a new power meter voids `draw`. The history itself stays: it records what happened, and the evidence date keeps it out of every judgement.
- *Comfort* has no sensor: it is the resident's own answer. A moved or recalibrated sensor keeps its id and cannot be detected: `docs/configuration.md` says so and names the reset buttons.

**2b. The count rule.** `taught(count)`: a stored value whose own sample count is 0 is no evidence, and its learner starts from the configured value. Asked for each value beside its own count (house loss, lower ratio, every group's ratio, COP scale, buffer rate, solar aperture, hot-water rate; store and snapshot alike), so no row carries a count that several keys share. `capacity_envelope` is never asked: its count 0 marks a measured floor. An emitter record seeded from the older store (`seeded_from_evidence`) has count 0 by design: it is asked for its seed, not its count. A value with *no* count beside it is kept, as one sample: #5070 pins that. An unreadable count is no answer here: the reader's own refusal decides, or a damaged store would raise in the loader (`tests/finite_boundary.py` counted 16 escapes before). Whoever adopts a value by hand counts it: `adopt_house` and the drift refit store at least 1, or the next restart would discard them (the suite's #4554 check fails without this).

**3. One answer per interval (#5175, #5132).** `Attribution` gains `by`: `seen` (the duty reading), `tank` (the tank rose and the plan asked no hot water, idle plans included), `asked` (the plan alone), `missed` (the reading left the duty and came back between two reads, so nobody knows). `unplanned_charge` is then `by == tank`. `missed` refuses space-heat, store and delivered-ratio samples; energy is still booked on the plan's split, so the lines sum to the meter.
- **A silent reading is not `missed`.** It is `asked`, as on the base, in the cycle and in a span. Only an excursion, which the entity's own `last_changed` proves, is. So a heat counter needs no exemption: its spans and its metered basis survive a mode entity that fails.
- A reading that has seen no interval for 3 h cannot see: `asked`. Without this, an entity that flaps at every read stopped all learning.
- **No charge while the pump drew nothing.** Where a power reading exists, `tank` needs a mean draw above the running floor. A tank warmed by a wood coil or the sun then stays what it was. Without a power reading an idle plan is no charge: nothing was metered that could be booked wrongly.

A counter's step is split over the time **since its last step**, not since its last read, at most one span back. A late counter then taints the span its heat falls in.

**4. The interval, not the instant (#5347).** `DefrostWindow` keeps `last_on`, the last instant a defrost stood, across its closes; `DefrostWindow.ended_within(now, opening)` answers whether one stood since the sample opened **and at most 30 minutes ago** (`RECOVERY_S`); `_freeze_facts` passes it on as `defrosted`, beside `defrosting`, which stays the instant's. The store and ceiling asks come after `_record_accuracy` closed the window and still get the answer. Kinds that read one instant (store, ceiling, and comfort, whose two asks read the room now) refuse both. So a long interval looks no further back than a half-hour one, and a mark ahead of the clock refuses nothing. **Metered heat refuses only a defrost that stands, as on the base**: what an ended one cost is in the counters, and below 0 °C nothing else brings it into the COP. Kinds that replay the interval fold it: the model's learned derate carries the loss.
- Two learners keep a defrost test of their own, named as exceptions where they ask. The COP fold refuses the whole frost band when no defrost reading exists: that shortfall belongs to the derate. `emitter_learner` reads water and meter at the cycle, so its answer equals the instant kinds'; it asks the open window itself because a house without a buffer puts no store question.
- Offline, fault, cooling and external heat have no derate, so they refuse the whole interval: a mark per signal with its last bad instant, judged by the same `departed`. An indoor sensor silent mid-interval and back at its end still folds: both ends were read.

**5. A bounded step (#5373).** Once the scale is settled (the existing confidence gate), one sample pulls it at most 20 % per hour it spans, before the same 2 % weight; a young scale keeps the 50 % region. Same rule for the zone ratios in `zone_learning.py`. No new state.

**6. Small.** `probe_install` names no frequency write on an on/off compressor (#5098). `_resolve_away` voids the hot-water promises at both edges (#5349). `_current_humidity` refuses a forecast row more than 1.5 h away.

## Measured

| question | base | prototype | null control |
|---|---|---|---|
| idle-plan charges booked as space heat, 5 houses, 1 day each (finder's) | 12.6 kWh | 0 | pump naming its duty: 0 and 0 |
| spans with a space figure over an unseen charge, counter 10 or 15 min late | 16 of 16 | 0 of 16 | no charge: 8 of 8 each, same errors |
| scale move, 8 h opening, loss x1.75 / x2.2 / x2.8 | +0.171 / +0.171 / +0.085 | +0.032 / +0.032 / +0.017 | closed: +0.002 and +0.002 |
| learner groups whose answer depends on where a defrost sat (finder's) | 14 of 16 | 1: the metered COP baseline, on purpose (part 4) | |
| store and ceiling asks that miss a defrost ended mid-interval (reviewer's) | 2 of 2 | 0 | none stood: all admitted |
| groups folding a fault, offline, cooling or stove that ended mid-interval | 3 houses of 3 | 0 (marks patched in the script) | clean cycle: same folds |
| learned values that outlive a replaced sensor | 17 of 21 | 0 | same ids, and an upgrade: 0 voided |
| values stored with count 0 that load | 3 of 6 | 0 | count 1, and no count: load as stored |
| plant states that spoil a snapshot day | defrost, boost, cooling, stove | none | offline, fault, unread: still spoil |

**House-loss folds in 200 half-hours** (240 in the last three rows):

| house | base | prototype |
|---|---|---|
| heat counter; mode read always, or silent every 10th, 3rd, 2nd read | 99 each, basis metered | the same |
| heat counter, mode flaps every 3rd / 2nd read | 33 / 199 | 33 / 100 |
| no counter, mode flaps every 2nd / every read | 199 / 199 | 100 / 199 |
| indoor only, no mode, combined mode, no power meter, no hot water, two zones, lower sensor dead, heat meter | 199 each | 199 each |
| wood coil warms the tank while the pump idles, power meter / none | 239 / 239 | 239 / 239, scale 1.0007 on both with the meter |
| counter, pump idles 6 h a day, mode silent then | 90 | 90 |
| the same, mode flaps then | 90, scale 0.999 | 61, scale 0.977 |

**The house with defrosts** (`spike/cop_frost.py`, the reviewer's with the interval added; figures in `spike/RESULTS.md`, third part): heat and electricity counters, 100 h, a 6-minute defrost that ends before the read. COP folds, and planned over counted COP (1 is right):

| outdoor, interval | a defrost every | base | second round | now |
|---|---|---|---|---|
| -6 °C, 30 min | 60 / 90 / 180 min | 99 each; 1.003, 1.000, 0.997 | 0, 33, 66; 1.074, 1.061, 1.031 | as the base |
| -6 °C, 60 min | 60 / 90 / 180 min | 99 each; 1.003, 0.999, 0.998 | 0, 33, 66; 1.072, 1.060, 1.031 | as the base |
| -6 °C, 120 min | 60 / 90 / 180 min | 49 each; 1.013, 1.007, 1.005 | 0, 0, 17; 1.072, 1.046, 1.027 | as the base |
| null: none, 30 / 60 / 120 min | | 99, 58, 28; 1.000 | the same | the same |

-1 °C and a heat meter in kW (mean of the half hour, or read at the instant with and without a slow recovery) also equal the base in COP and house loss, in all 96 cells. Perturbation: the metered kind looks back 30 minutes again: 1.061 at 30 min, 1.025 at 120. Of the store asks, a defrost every 90 min lets through 2 of 3 at 30, 60 and 120 min (second round: 2 of 396 at 120; base: all).

**Costs.** A meter read at the instant never shows the defrost, so its COP stays 4 to 15 % high in frost at 30 min, on the base and here; refusing does not change that (1.152 and 1.150). That the water has settled 30 minutes after a defrost is taken from the interval the second round measured; no run shows the recovery itself. The last row of the house-loss table: a flat counter cannot prove that an excursion moved no heat. A settled scale whose house changes by 30 % comes within 5 % in 3.0 days instead of about 2 (3.9 and 5.1 with a 0.1 K sensor; round 1). An opening in a house's first days is still learnt. A late counter whose charge was *seen* still misreads spans by about as much (mean +0.24 kW; base +0.29 at 10 min, +0.10 at 15).
**Suites on the prototype:** guard pins, setup check, hot water, cycle, plan, actuation, config flow, edge, validate and manual plan pass whole. Left red, each for a stated reason:
- old behaviour, rewritten by the fixer: `features_inputs.py` 1 (a counter flat through an excursion kept the whole-unit rule: that is #5132), `features_surface.py` 1 (a defrost froze the zone ratios), `features_model.py` 1 (a defrost ranked ahead of a resting pump for a space sample);
- lists that must learn the change: `finite_boundary.py` 1 (house loss, lower ratio and hot-water rate become one record with their counts in `store_schema.py`, as the COP scale is), `entities.py` 4 (two key reads to classify; the learner census, whose route now runs through `attribution`);
- `entities.py` 1, the pull-request template check: no file of it is touched; not run on the base.
`spike/tests-adapted.patch` holds the fixtures that changed: most taught a value and stored count 0.
**Architecture score:** dS -0.0042, one term, `coord_footprint` +6. The fixer pays it by making the thermal part of `_FACTORY_VOID` a view of the rows and removing the dead `space_evidence`; it must read no worse than 0.

## Refused

- *Hold folds while the detector's statistic is above zero* (the finding's own fix; round 1): +0.000 during the opening, then +0.135 and +0.112 at x1.75 and x2.2, which never trip it.
- *Refuse every interval that held a defrost* (round 1): a half to a third of the folds, and the scale is no nearer (0.885 against 0.896; at -12 C 0.921 against 0.927).
- *Bound at half this size* (round 1): a 30 % change was not reached in 10 days on one seed of two.
- *Exempt houses with a heat counter from `missed`*: changes one cell above (100 back to 199), by folding modelled heat over intervals nobody saw.
- *Drop a value that has no count*: breaks the #5070 pin, for a store no release wrote.
- *Weights per source inside each learner*: eleven rules stay (ADR-R13-008).

## Order, tests, mutation targets

Commits 1, 2, 2b, 3 to 6; each stands alone. Failing first, each with its null:
- the finders' `h71_on_off_freq_writes.py` (9 failing checks to 0) and `h72_unseen_delayed_counter.py` (admitted 1 to 0), on probe/r13-find-D12-s3-neon; `m5_covariate_moved.py` on probe/r13-find-D2-s4-neon (return sensor: 0 records voided to 6; a new solar sensor: 0 to 1). The first two end in an assertion that the defect is there, so they exit 1 once it is fixed: read the RESULT lines;
- `idle_charge.py`, `m3_open_window.py`, `m3_learner_freeze.py matrix` of D7-s2 and D12-s3;
- `m3_learner_freeze.py` on probe/r13-find-D7-s2-neon cannot move: it calls the freeze question with its own keys. `spike/twin7.py` replaces it and lets the delivered cycle ask: settlements with a dead outdoor sensor 6 to 0, heat-curve samples with a dead lower sensor 1 to 0, promises kept on leaving 3 to 0; nulls 6, 1, 3 on both. Its stale-power row needs no change: `AccuracyTracker` pairs a missing power with nothing. Its valve rows belong to R13-EMITTER-KNOWN;
- `spike/cop_frost.py counters -6 3 120` (folds 49, ratio within 1 % of the base; store asks let through 2 of 3; null `0`);
- `spike/late_counter.py`, `swap.py`, `counts.py`, `meter.py`, `snapshot_day.py`, `marks.py`, and `review_cases.py` (the reviewer's).

**Not in the prototype, so each owes its failing test and null:** the marks of part 4, the bound on the zone ratios, the humidity limit.
Mutate: the `by` branches, the draw test, the 3 h limit, the since-last-step window, `last_on`, `loss_trust`'s gate, `_INSTANT_KINDS`, `_STANDING_KINDS`, `RECOVERY_S`, `taught`, each row's sensors.
Claims: none expected; no solver line moves. Not run: `tests/generality_matrix.py`, the golden suites. An on/off compressor with a stored frequency control may plan differently (#5098): claim it if a fixture shows it.
Siblings: `grep -nE 'Sample\.|attribution\(|unplanned_charge\(|ran_hot_water\(' custom_components/heatpump_optimizer/*.py`. `draw_range.space_share` repeats "no ask means space" and takes the meter's answer instead.

## On updating

No store version moves. New sensor ids are adopted at the first save and void nothing. House loss or a zone ratio stored with count 0 returns to the configured value. Old snapshots keep their tag. Settled scales stay and move more slowly.
Later, **adding** a sensor voids as replacing one does. New on this group: a first power, heat or flow meter or return sensor restarts the COP scale and the emitter strength (the power meter also `draw`); a solar sensor the solar aperture; a valve-outlet, house-flow or house-supply sensor the emitter strength. The base already does this for the supply, buffer and lower-floor sensors. The value was fitted without that reading, on a modelled figure. `without_swapped` and the heat-loss pair log "its sensor changed", not "its temperature sensor".

## Neighbours

**What R13-EMITTER-KNOWN may rely on** (its note at a0d1ee4bdd, which needs the roster edge `after: R13-SEAM-LEARN-EVIDENCE`): (a) `taught` is the one count rule and lands here with all seven values above, hot water and group ratios included; that group adds the emitter record, with the exception of 2b for a seeded one, and its table test. (b) A value *without* a count is kept: its test 4 and its part 4 say the opposite and change. (c) `adopt_house` counts at least 1. (d) `Attribution.by == missed` or `tank` is no space evidence. (e) The emitter learner's own defrost rule stays. (f) The valve's false shift is asked as an instant kind, so a defrost in the interval refuses it.
Files beyond the roster's list to check: `dhw_learning.py`, `zone_learning.py`, `defrost.py`, `store_schema.py`.
`coordinator.py` after R13-SEAM-ENTITIES and before R13-SOLVE-INPUTS; `store_schema.py` after R13-DAY-RECORD; `thermal_learning.py` after R13-LEARNER-LAWS. `-freq-split` edits `_commanded_split`, which attribution reads: keep its behaviour.
Carries: #4749 and #4750 close at merge. Kept as rules: one sample moves one learner; the edited tank's standing loss. To R13-COP-LEARNER: one reading a cycle, the COP slope default, unconfirmed self-modulating readings. To R13-LEARNER-LAWS: unknown gains in the heat loss. To R12-SIMPLIFY-P11: the removed code still on main. Open: the resting-draw item and the two live-bundle figures, whose texts are not in the tree.
