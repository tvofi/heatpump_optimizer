# R12-MOVE-M8-LEARNER-STATE: the learners get one owner, the thermal-learning store's

Round 2. Read and prototyped at 659aa761a9d8 (main); it differs from round 1's base in `dev/programme/RULINGS.md` only. Plan ADR-R12-055, size L, seam learners. No finding and no finder harness: this is a planned move, so the evidence is bit equality. Paths without a directory are under `custom_components/heatpump_optimizer/`; `thermal_learning.py` is new. The working prototype is `proto/shape.patch`.

**Verdict.** The learners' step leaves the coordinator, and it takes its state with it. The seam is the thermal-learning store's document: whoever loads, saves and rolls back a learner also folds it. The prototype gives the same learned state, plan and diagnostics download on 23 installs, raises no metric and scores dS +0.6132.

**Changed since round 1** (verdict on 8a1f58553afa): the five readers by name follow the state (M8-DR1); every outside change of a learner has one named method, and a check without exceptions holds it (M8-DR2); the setup matrix, with a hybrid source and zone groups that fold (M8-DR3).

## Why this seam

`proto/cut.py` counts, for a set of coordinator functions, the attributes nothing else writes, those both sides write, and the traffic across the cut.

| cut | functions, lines | written only inside | written on both sides | reads out | read or called from outside |
|---|---|---|---|---|---|
| A: the step alone | 27, 817 | 5 | 4 | 40 | 4 |
| **B: the document and the step** | 52, 1315 | 14 | 10 | 37 | 25 |
| C: B, the snapshot ring and the drift watch | 61, 1544 | 24 | 8 | 42 | 37 |

- A leaves every scale and sample count behind, so the new module would write the coordinator's state.
- B's ten shared fields have three causes. Four are learners the rollback clears, and that half of the rollback belongs to the document. Two are sample counts that a service call and an experiment set. Four are the detectors' memory (below). With these settled, and the named methods below, only `ThermalLearning` changes a learner.
- The hot-water, comfort, price and defrost learners already have owners of their own; they are not touched.
- C adds state of the price, comfort, hot-water, defrost and duty-switch owners. A rollback spans all stores, so it stays with the caller that spans them.

## The shape

`ThermalLearning(hass, entry_id, meter, ports)`, built once in `_init_learned`. It follows the contract `DhwProfileLearner` and `LegionellaGuard` already have: callables in, no coordinator held.

- **State:** the house scale, buffer rate, COP scale, zone splits, COP baseline and health watch, measured COP, open-window detector, capacity envelope, solar aperture, gains profile, curve learner, frequency map and flow bias, with their sample counts and interval baselines. Public names, without the underscore.
- **Step:** `async_learn(prior, slab_unsensed=)`, `async_learn_buffer(temp)`, `track_comfort(now)`, `fold_flow_lift(split)`.
- **Document:** `async_load()`, `async_save()`, `payload()`, `restore(stored)`.
- **One way in.** An outside caller changes a learner through a method of `ThermalLearning` and no other way. None of the review's four calls showed a reason against it, and the same rule found a fifth, the zone groups' readings:

  | method | replaces, in the coordinator |
  |---|---|
  | `reset_house()`, `reset_buffer(rate)`, `adopt_house(scale, weight)`, `async_reset(learners)`, `restore(stored)` | fields set by the parameter service, the experiment, the reset action and the rollback |
  | `observe_water(reader, config, running, cooling)` | `observe_water(self._flow_bias, ...)` |
  | `advance_coupling(now)` | `_flow_bias.advance_coupling(...)`; the tank's temperature and the longest gap come from the ports |
  | `async_release_vent(now)` | `_vent_cusum.release_if_starved(...)`, its log line and its save |
  | `observe_frequency(hz, kw, hz_min, hz_max)` | `_freq_map.observe(...)`; the watchdog and the fold's gate stay outside |
  | `observe_groups(state, temps, readings)` | `zone_learning.watch_of(self, ...).observe(...)` |

  `held_groups()` and `replay_model(interval)` are reads, so that no caller hands the whole object on.
- **Five readers by name.** In `CoordinatorDiagnostics`, `LEARNERS` maps each key to an `attrgetter`, `_learned.curve_learner.summary` among them, and `cop_scale`, `cop_samples` and `house_heat_loss_scale` read from `_learned`; the public view becomes `_view("_learned.measured_cop")`. The download is byte-identical, and a coordinator stand-in without a learner reads as today.
- **`LearningPorts`**, a frozen dataclass of 34 callables: 25 read the cycle, 9 act (`publish`, `advance_rooms`, `off_loop`, `held`, `interval_closed`, `interval_learned`, `cop_watch`, `refresh_corrections`, `load_memory`).

The ports are callables, not one record of the cycle, because the step feeds itself. The house fold publishes parameters the COP fold reads, and it can trip the open-window freeze that the COP fold asks about. A function that bound the context once today binds each part once, at the same line.

Three things in the document are no learner's: the immersion events, the snow memory and the frequency watchdog's latch. They stay with the coordinator and pass through `memory` and `load_memory`. A rollback never calls `load_memory`, so it still cannot re-arm a watchdog that stood down.

```mermaid
sequenceDiagram
    participant C as coordinator _update_current_state
    participant L as ThermalLearning
    participant P as LearningPorts
    C->>L: observe_groups, observe_water
    C->>L: track_comfort, async_learn_buffer
    C->>L: async_learn(prior)
    L->>L: close the interval, carry unread zones
    L->>P: interval_closed (hybrid source, settlement)
    L->>L: splits, house, COP, counter span
    L->>P: publish after each fold; async_save on its cadence
    L->>P: interval_learned (room sources' store)
    L-->>C: the state fields the replays seed
    C->>L: advance_coupling, observe_frequency, fold_flow_lift
    C->>L: async_release_vent
```

**Invariants:** the order above; one closed interval for all fabric learners; when each save happens; the document's keys and values; `_publish_params` as the one writer of the parameters. The freeze stays one predicate: `_learning_frozen` and its facts remain in the coordinator, since hot water, accuracy and the drift watch ask it too. The meter, the room records and `_observe_hybrid_interval` stay with their owners.

**Generality.** The step has no branch on the kind of house beyond those it moves, and this design adds no gate, threshold or constant. One zone, two zones and zone groups go through the same call, so emitter part 3 and the engine edit one file, not two. The objective function and the solver are untouched; the plan is compared, not assumed.

## Architecture score

`python3 tools/audit/archscore/vector.py .` on both trees, then `score.py --delta`. The score has no absolute value: it compares two vectors.

| metric | today | after | dS |
|---|---|---|---|
| `coord_footprint` | 2482 | 2064 | +0.2659 |
| `coordinator_multiassigned_attrs` | 96 | 77 | +0.3145 |
| `literal_clone_copies` | 88 | 86 | +0.0328 |
| `computed_attr_access`, weight 0 | 26 | 25 | 0 |
| all others | | same | 0 |

Verdict IMPROVES, dS +0.6132, no rise. "After" is measured on the prototype. The plan's +1.65 was a ceiling for this move and the store schema together; this half gives +0.61. `tests/structure.py` on the prototype refuses nothing. These budgets go down and the fixer records them: `class_excess_loc` by 239, `coordinator_attrs` by 22, `coordinator_multiassigned_attrs` by 19, `max_class_loc` by 881, `module_excess_loc` by 1421, `name_kept_members` by 1, `seam_cut_total` by 93. `coordinator.py` goes from 10214 to 8793 lines; `thermal_learning.py` has 1494. No raise is needed or allowed.

## Setup matrix

`bash proto/bits.sh BASE HEAD OUT` runs the real coordinator for 384 quarter-hours per install. Each cycle updates the state, settles the last interval and runs the drift watch; two real solves, a rollback, a parameter call, a learner reset, a stuck open-window latch and a reload are in the run. It compares the document, all parameters, the state, the freezes, the learning view, the saves, the frequency map, the hybrid replay and the plan (less its solve time), and every 32 cycles the whole diagnostics download. **All 23 installs: the same, 783 of 783 lines.** So one rule serves every row: behaviour stays as today.

| setup | install in `proto/bits.py` | what folded (highest sample count) |
|---|---|---|
| one zone; all learning options on | `plain`, `flags` | house 95, COP 154; aperture 68 |
| two floors, both read; lower floor unread | `two`, `twoblind` | lower-floor split 126; none, the floor is carried |
| zone groups on slabs, callings unknown | `groups` | house 85, no group's split |
| **zone groups that learn their own split** | `ownsplit` | **g1 121, g2 121**, house 98 |
| **hybrid source, always available** | `hybrid` | **361 intervals replayed with the source, 41.7 kWh from it, 383 settled**; house 89, COP 109 |
| **hybrid source with an on/off entity** | `hybridflag` | **88 replayed, 4.6 kWh, 128 settled**; house 68, COP 92 |
| mixing valve read, set by hand on two floors, written | `valve`, `twovalve`, `write` | house 125; split 148; house 125 |
| buffer, supply and heat sensors | `heat` | buffer 28, flow bias 249, 5 baseline and 5 capacity buckets |
| hot-water tank; wood tank with hot water; combi store with a valve | `dhw`, `wood`, `combi` | COP 174, 174, 168 |
| heat and power counters; COP sensor; no power sensor | `counter`, `cop`, `nopower` | counter span, COP 27; flow bias 245; house 133, no COP |
| heat curve commanded; frequency control | `curve`, `freq` | flow bias 248; 4 frequency buckets |
| external heat with a flag; stove with a power reading | `extheat`, `roomsource` | house 77; house 95 |
| no cooling circuit | `nocool` | as `flags` |

- In `ownsplit` the history's verdict per group is given as separable, not computed from weeks of history; the callings come from the groups' thermostats. Everything after that verdict is the production path.
- Radiators and floors, the compressor's kind, the house's age and the units change parameters or readings before the step; no moved line reads them by kind. A room source's own coefficient, the hot-water, comfort, price and defrost learners do not move.
- Not shown: a replay that fails (the review ran one on the round 1 prototype: the same), an install without an indoor sensor (likewise), a house that cools. The fixer adds the three to `proto/bits.py` before the move.

**Controls.** The round 1 prototype under this script differs in all 12 diagnostics lines and in nothing else, on the five keys the review names. One added house sample changes 116 of 783 lines on `hybrid` and on `ownsplit`. `proto/oneway.py` refuses seven places on the round 1 prototype and none on this one.

**One visible change:** the learners' log lines carry the logger name `thermal_learning` instead of `coordinator`. A user's log filter on the old name misses them; the release note says so.

## Work, in two parts of one pull request

**1. Tests only, on today's production code.** The moved names occur 2354 times in 19 files of `tests/`, 1590 of them in `tests/features.py`. Renaming alone is not enough: after `proto/tests_map.py`, `tests/features_model.py`, `tests/guard_pins.py`, `tests/features_inputs.py` and `tests/features_cycle.py` still fail: they import the moved helpers and constants, or pass stand-in objects that are no coordinator. So `tests/harness.py` gets one accessor, `learning(coord)`, with the new names over today's attributes, and the suites use it. Green on unchanged production code with the same check count is this part's null control.

- **Names as text,** which `proto/tests_map.py` does not rewrite: `tests/nightly_ha.py:1837` and `:1838`, `tests/features.py:78735`, `:79058` and `:79082`, and the detector census at `tests/features.py:74907`. By hand, through the accessor and without a default, so a lost field raises.
- **New check** in `tests/entities.py`: on a real coordinator that has folded, `cop_scale`, `cop_samples`, `house_heat_loss_scale`, `cop_learner` and `curve_learner` in the download equal the learners' own values. Green today; red on the round 1 prototype.

**2. The move.** The accessor returns `coord._learned`. The checks of part 1 judge it with no other edit.

- **Failing test first:** in `tests/features_model.py`, a `ThermalLearning` built on plain ports, no coordinator, folds one dark interval and gives today's scale. It fails today because the module is absent.
- **Boundary check** in `tests/entities.py`, from `proto/oneway.py`: `thermal_learning.py` does not import the coordinator, and outside it a learner object is only read through. A set, a call of a method that changes its object, a learner passed as an argument or given another name, and a bare `_learned` handed on are refused. The changing methods are derived from the learner classes, not listed, so a new learner is covered. Limit: a plain dict of the document handed to a reader (`machine_score`, `_watched_cop_buckets`) is not followed; the bit comparison covers that.
- **Mutation targets:** the order in `async_learn`; the clearing in `restore`; `load_memory` called from `restore`; a port read again after a publish; the save in `async_release_vent`; the bounds and gap in `advance_coupling`; the every-tenth-sample saves.
- **Goldens:** none move and both claim files stay untouched. One moved value stops the work.
- **Bookkeeping:** `tests/seam_map.json`, `tests/closures.json` for the new file, the mutation ledger's rows for moved lines, the harnesses under `dev/audit/harnesses/` that name moved members (33 files, 395 places). The prototype adds three typing errors on optional arguments; the fixer closes them and types the ports now typed `Any` (M8-DR5), dropping any with one reader that can take the value as an argument. The comments at `accuracy.py:845`, `accuracy.py:938` and `sysid.py:2271` take the new names (M8-DR6).

If part 1 alone fills an L, it becomes a pull request of its own; the move does not split.

## Alternatives that lost

- **The four outside calls kept as a list of exceptions:** the check would hold a list instead of a rule, and it would have missed the fifth.
- **Cut A,** functions that take the coordinator: they would write its private state from another module, which `coordinator_private_reach` counts.
- **A mixin or base class:** the score measures the whole class hierarchy (counter C4), and state would still have every method as a possible writer.
- **One class per learner behind a common interface:** the folds share one interval, one replay, one document and each other's results. The interface would carry all 34 ports to each. The engine group may split it later, inside one file.
- **One frozen record per cycle in place of callables:** stale after the first fold, which publishes parameters the next one reads.

## Order and conflicts

Hot file: `coordinator.py`, one slot, after the handoff of R12-SIMPLIFY-P06 and before emitter part 3 and R12-ONE-ENGINE.

- **R12-OWNER-CIRCULATION-PLANNING** (head 0d93479e41e9, not merged) changes 21 of the functions this move takes or edits, and the group's `after` list did not name it at the review. `decision: orchestrator` (M8-DR4), still open: add the edge and start on its merge, as the review recommends. The round 2 scripts build on that head, `proto/oneway.py` passes there, and `flags`, `heat`, `ownsplit` and `hybrid` give the same bits. Its score is not measured: `vector.py` did not finish in 230 s there, on the unmoved tree either.
- **M2 part P3** (head 7c0516c9522b, not merged) changes none of the functions moved here. It branched before the zone learner's second part, so the scripts do not run on it.
- **R12-SIMPLIFY-P06:** no published head found. By its plan entry it changes the longest-cycle rule and the experiment gate, so re-read `_longest_h`, `_close_fabric_interval` and `_adopt_system_identification` before the fixer starts.
- **R12-MOVE-M7-STORE-SCHEMA:** after this move the document has one producer and one parser, both in `thermal_learning.py`.

`bash proto/build.sh ROOT PROTO` (absolute paths) redoes the move on a checkout, so a base that moved costs a re-run and a read. It resets that checkout's tracked files first.

**Stops:** a differing line in `proto/bits.sh`; a budget raise; a port that hands over the coordinator; a branch on the kind of house.

Carries received: M8-DR1 to M8-DR7, answered above; M8-DR7 is the P06 re-read. Sent: emitter part 3 and R12-ONE-ENGINE write learner code in `thermal_learning.py`.
