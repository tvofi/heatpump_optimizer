# R12-MOVE-M8-LEARNER-STATE: the learners get one owner, the thermal-learning store's

Read and prototyped at ab7f45c2ad69 (main). Plan ADR-R12-055, size L, seam learners. No finding and no finder harness: this is a planned move, so the evidence is bit equality. Paths without a directory are under `custom_components/heatpump_optimizer/`; `thermal_learning.py` is new. The working prototype is `proto/shape.patch`.

**Verdict.** The learners' step leaves the coordinator, and it takes its state with it. The seam is the thermal-learning store's document: whoever loads, saves and rolls back a learner also folds it. The prototype gives the same bits on ten installs, raises no metric and scores dS +0.6118.

## Why this seam

`proto/cut.py` counts, for a set of coordinator functions, the attributes nothing else writes, those both sides write, and the traffic across the cut.

| cut | functions, lines | written only inside | written on both sides | reads out | read or called from outside |
|---|---|---|---|---|---|
| A: the step alone | 27, 817 | 5 | 4 | 40 | 4 |
| **B: the document and the step** | 52, 1315 | 14 | 10 | 37 | 25 |
| C: B, the snapshot ring and the drift watch | 61, 1544 | 24 | 8 | 42 | 37 |

- A leaves every scale and sample count behind, so the new module would write the coordinator's state.
- B's ten shared fields have three causes. Four are learners the rollback clears, and that half of the rollback belongs to the document. Two are sample counts that a service call and an experiment set. Four are the detectors' memory (below). With these settled, no learner field has a second writer.
- The hot-water, comfort, price and defrost learners already have owners of their own; they are not touched.
- C adds state of the price, comfort, hot-water, defrost and duty-switch owners. A rollback spans all stores, so it stays with the caller that spans them.

## The shape

`ThermalLearning(hass, entry_id, meter, ports)`, built once in `_init_learned`. It follows the contract `DhwProfileLearner` and `LegionellaGuard` already have: callables in, no coordinator held.

- **State:** the house scale, buffer rate, COP scale, zone splits, COP baseline and health watch, measured COP, open-window detector, capacity envelope, solar aperture, gains profile, curve learner, frequency map and flow bias, with their sample counts and interval baselines. Public names, without the underscore.
- **Step:** `async_learn(prior, slab_unsensed=)`, `async_learn_buffer(temp)`, `track_comfort(now)`, `fold_flow_lift(split)`.
- **Document:** `async_load()`, `async_save()`, `payload()`, `restore(stored)`.
- **Named writes for the other callers:** `reset_house()`, `reset_buffer(rate)`, `adopt_house(scale, weight)`, `async_reset(learners)`. `async_update_thermal_params`, `_adopt_system_identification` and the reset action call these, `_apply_learner_payloads` calls `restore`, and none sets a field.
- **`LearningPorts`**, a frozen dataclass of 34 callables: 25 read the cycle, 9 act (`publish`, `advance_rooms`, `off_loop`, `held`, `interval_closed`, `interval_learned`, `cop_watch`, `refresh_corrections`, `load_memory`).

They are callables, not one record of the cycle, because the step feeds itself. The house fold publishes parameters the COP fold reads, and it can trip the open-window freeze that the COP fold asks about. A function that bound the context once today binds each part once, at the same line.

Three things in the document are no learner's: the immersion events, the snow memory and the frequency watchdog's latch. They stay with the coordinator and pass through `memory` and `load_memory`. A rollback never calls `load_memory`, so it still cannot re-arm a watchdog that stood down.

```mermaid
sequenceDiagram
    participant C as coordinator _update_current_state
    participant L as ThermalLearning
    participant P as LearningPorts
    C->>L: track_comfort, async_learn_buffer
    C->>L: async_learn(prior)
    L->>L: close the interval, carry unread zones
    L->>P: interval_closed (hybrid source, settlement)
    L->>L: splits, house, COP, counter span
    L->>P: publish after each fold; async_save on its cadence
    L->>P: interval_learned (room sources' store)
    L-->>C: the state fields the replays seed
```

**Invariants:** the order above; one closed interval for all fabric learners; when each save happens; the document's keys and values; `_publish_params` as the one writer of the parameters. The freeze stays one predicate: `_learning_frozen` and its facts remain in the coordinator, since hot water, accuracy and the drift watch ask it too. The meter, the room records and `_observe_hybrid_interval` stay with their owners.

**Generality.** The step has no branch on the kind of house beyond those it moves. One zone, two zones and zone groups go through the same call, so emitter part 3 and the engine edit one file, not two. The objective function and the solver are untouched.

## Architecture score

`python3 tools/audit/archscore/vector.py .` on both trees, then `score.py --delta`. The score has no absolute value: it compares two vectors.

| metric | today | after | dS |
|---|---|---|---|
| `coord_footprint` | 2482 | 2066 | +0.2645 |
| `coordinator_multiassigned_attrs` | 96 | 77 | +0.3145 |
| `literal_clone_copies` | 88 | 86 | +0.0328 |
| all others | | same | 0 |

Verdict IMPROVES, no rise. The plan's +1.65 was a ceiling for this move and the store schema together; this half gives +0.61. `tests/structure.py` on the prototype refuses nothing. These budgets go down and the fixer records them: `class_excess_loc` by 262, `coordinator_attrs` by 22, `coordinator_multiassigned_attrs` by 19, `max_class_loc` by 873, `module_excess_loc` by 1414, `name_kept_members` by 1, `seam_cut_total` by 92. `coordinator.py` goes from 10214 to 8800 lines; `thermal_learning.py` has 1460. No raise is needed or allowed.

## Measured, and what it does not show

`bash proto/bits.sh BASE HEAD OUT` runs the real coordinator's `_update_current_state` for 384 quarter-hours per install. It includes a snapshot rollback, a parameter service call, a learner reset and a reload. Each cycle compares the document, all parameters, the state, the freezes, the learning view, the number of saves and the last document saved.

| install | folds seen | result |
|---|---|---|
| one zone; the same with all learning options on | house, COP; aperture | same |
| heat meter, supply and buffer sensors | also buffer, flow bias, baseline, capacity | same |
| two floors, both read; lower floor unread | lower-floor split 129; the carried floor | same |
| heat and power counters | counter span | same |
| no power sensor; COP sensor; hot water | house; COP sensor's baseline; COP | same |
| three zone groups on slabs | house only: no group's own split folded | same |

Controls: one added sample changes 116 of 385 lines; swapping the split and house folds changes 342.

Not shown: a solve in the loop, a group's own split, a throttling mixing valve, extra heat, a hybrid source, a combi store, a commanded heat curve, the drift watch, a failed replay. The fixer adds each to `proto/bits.py` before the move. With none configured, today's values must stand.

**One visible change:** the learners' log lines carry the logger name `thermal_learning` instead of `coordinator`. A user's log filter on the old name misses them; the release note says so.

## Work, in two parts of one pull request

**1. Tests only, on today's production code.** The moved names occur 2354 times in 19 files of `tests/`, 1590 of them in `tests/features.py`. Renaming alone is not enough: after `proto/tests_map.py`, `tests/features_model.py`, `tests/guard_pins.py`, `tests/features_inputs.py` and `tests/features_cycle.py` still fail: they import the moved helpers and constants, or pass stand-in objects that are no coordinator. So `tests/harness.py` gets one accessor, `learning(coord)`, with the new names over today's attributes, and the suites use it. Green on unchanged production code with the same check count is this part's null control.

**2. The move.** The accessor returns `coord._learned`. The checks of part 1 judge it with no other edit.

- **Failing test first:** in `tests/features_model.py`, a `ThermalLearning` built on plain ports, no coordinator, folds one dark interval and gives today's scale. It fails today because the module is absent.
- **Boundary check** in `tests/entities.py`: `thermal_learning.py` does not import the coordinator, and no module sets a field through `_learned`.
- **Mutation targets:** the order in `async_learn`; the clearing in `restore`; `load_memory` called from `restore`; a port read again after a publish; the every-tenth-sample saves.
- **Goldens:** none move and both claim files stay untouched. One moved value stops the work.
- **Bookkeeping:** `tests/seam_map.json`, `tests/closures.json` for the new file, the mutation ledger's rows for moved lines, the harnesses under `dev/audit/harnesses/` that name moved members (33 files, 395 places). The prototype adds three typing errors on optional arguments; the fixer closes them and types `config` as the entry configuration.

If part 1 alone fills an L, it becomes a pull request of its own; the move does not split.

## Alternatives that lost

- **Cut A,** functions that take the coordinator: they would write its private state from another module, which `coordinator_private_reach` counts.
- **A mixin or base class:** the score measures the whole class hierarchy (counter C4), and state would still have every method as a possible writer.
- **One class per learner behind a common interface:** the folds share one interval, one replay, one document and each other's results. The interface would carry all 34 ports to each. The engine group may split it later, inside one file.
- **One frozen record per cycle in place of callables:** stale after the first fold, which publishes parameters the next one reads.

## Order and conflicts

Hot file: `coordinator.py`, one slot, after the handoff of R12-SIMPLIFY-P06 and before emitter part 3 and R12-ONE-ENGINE.

- **R12-OWNER-CIRCULATION-PLANNING** (head 0d93479e41e9, not merged) changes 21 of the functions this move takes or edits, and M8's `after` list does not name it. This group must start on that head or after its merge. `decision: orchestrator`. The same scripts applied to that head build and give the same bits on all ten installs. Its score is not measured: `vector.py` did not finish in 230 s there, on the unmoved tree either.
- **M2 part P3** (head 7c0516c9522b, not merged) changes none of the functions moved here. It branched before the zone learner's second part, so the scripts do not run on it.
- **R12-SIMPLIFY-P06:** no published head found. By its plan entry it changes the longest-cycle rule and the experiment gate, so re-read `_longest_h`, `_close_fabric_interval` and `_adopt_system_identification` before the fixer starts.
- **R12-MOVE-M7-STORE-SCHEMA:** after this move the document has one producer and one parser, both in `thermal_learning.py`.

`bash proto/build.sh ROOT PROTO` (absolute paths) redoes the move on a checkout, so a base that moved costs a re-run and a read. It resets that checkout's tracked files first.

**Stops:** a differing line in `proto/bits.sh`; a budget raise; a port that hands over the coordinator; a branch on the kind of house.

Carries: none received. Sent: emitter part 3 and R12-ONE-ENGINE write learner code in `thermal_learning.py`.
