# R12-MOVE-M2-SOLVE-PIPELINE: the solve step leaves the coordinator in five parts

Read at fb6a588c058e (actuation-step on #4908's 1a9285d3d9af, on main 744e9a7735ba, v11.0.7). Plan ADR-R12-041. Finding texts at 270ae5a772cb. Paths without a directory are under `custom_components/heatpump_optimizer/`; a name that is not in the tree is said to be new. Probes are in `proto/`, the prototype as one patch per part, applied in the order P1, P5, P4, P3; P2 is tests only and has none.

| part | finding | edits `coordinator.py` | lines leaving it, net | may start |
|---|---|---|---|---|
| P1 solved payload | none | yes | 322 | approved |
| P5 one horizon | D9-s2-01 | **no** | 0 | approved; at P1's handoff |
| P2 fuse-guard pins | D3-s1-02 | **no**, tests only | 0 | approved |
| P4 a write belongs to its step | D16-s2-01, and a lost supply "off" found in design | yes | adds 10 | after cycle-lifecycle part 1 |
| P3 pipeline, write buffer, solve record, fuse advisor | none | yes | 236 | after P1, and the groups named there |

P1, P4 and P3 edit `coordinator.py` and never run at once, so M2 holds one slot at a time. P2 and P5 hold none and run beside anything. If P1 is the only part that lands, the tree is whole; the same holds after each other part.

## P1. The solved half of the payload is built outside the coordinator

**Owner:** published_plan (new module). It owns what one plan looks like in the payload. Pure: it holds no state, reads no clock, no `hass` and no coordinator. `payload.py` keeps the types, `sensor.py` keeps the entities, the coordinator keeps the assembly of the other views.

**Interface.** One entrance for a solved plan and one for none; both return a `SolvedSlice` where today's two functions write into the caller's dict:

```python
def solved_payload(result, current_action, *, active: tuple[bool, bool], params: ThermalParameters, dt_hours: float,
                   dhw_accuracy: AccuracyTracker, source_field: SpaceForecastStep, cooling: bool) -> SolvedSlice
def unsolved_payload() -> SolvedSlice
```

**Moved:** `_build_plan_views` (as plan_views), `_dhw_confidence_band`, `_apply_result_payload`, `_apply_unsolved_payload`, `_plain_types`, each public there because a private name read across modules is counted. `_build_data_dict` stays and ends in one `return {**data, **slice}`. `active` is `action_heating_channels` of the running action, read by the caller, so the module does not import `entity.py`.

**One simplification, checked:** the rows took their zone flag from the payload key `two_zone_enabled`, which `_thermal_view` copies from the same `ThermalParameters`; no later view writes that key. They now read `params.two_zone_enabled` directly.

**Imports, corrected after the approval.** The first patch raised two gated counts: `layer_violations` 2 to 4, because published_plan imported `OptimizationResult` and `AccuracyTracker` at run time and so reached the solver and Home Assistant, and `unloaded_package_imports` 0 to 1, because `coordinator.py` kept its import of plan_slots. The two types are now imported under `TYPE_CHECKING` and the unused line is gone: 2 and 0 again, on P1 and on every later part.

**Files:** `coordinator.py`, published_plan (new), `payload.py` (two docstrings), `entity.py` (one docstring), `tests/seam_map.json` (two entries leave), a closure for the new module, the module map in `docs/architecture.md`. Tests that name a moved function change the name and hand in the arguments: `tests/features.py` (22 lines), `tests/features_plan.py` (9), `tests/plan_view.py` (4), `tests/guard_pins.py` (2), `tests/entities.py` (1). Killed-by records of `tests/mutation_ledger/killed_by/coordinator.py/` for the five functions move with them. `tests/features.py` takes no new line; new checks go in `tests/features_plan.py`.

**Pins** (new checks): the solved and the unsolved slice carry the same key set (kept, now on return values); `solved_payload` called twice on one plan returns equal slices and changes neither the plan nor the action; the module imports neither `coordinator.py` nor Home Assistant.

**Null control.** No behaviour changes, so the control is the payload itself. `proto/payload_probe.py` runs one real solve per setup and hashes the whole published dict, `solve_time_ms` left out: table below, equal at the base and on P1 in each.

**In flight:** R12-SEAM-money-settlement (snapshot 84872743a370, not handed off) changes one moved function: `_build_plan_views` prices slots and totals from the unrounded plan. Whichever lands second carries that hunk into plan_views, no new argument needed, and the payload comparison is read again on the merged base. Otherwise, `proto/touch.py` lists the functions each open head changes. None of learners-admission-F 184f5c22, actuation-release 1099650a, entry-config-F 12d93629, services-repairs-F 72a1ee4c, config-validation 81c6c8d9 or the cycle-lifecycle snapshot 07eac4e9 changes a function P1 moves. P1 relies on nothing of cycle-lifecycle.

## P5. The payload carries the horizon once (D9-s2-01)

**A measured deviation from the plan.** The plan takes D9-s2-01 as three keys over the size the recorder stores. The payload holds each planned step four times, in `schedule`, `dhw_schedule` and the two plans' `forecast`. The recorder half does not hold at this base: `schedule`, `dhw_schedule` and `forecast` are all in their sensors' `_unrecorded_attributes`, so none reaches the database. What is left, and what its severity should be read as, is size and memory only: the state machine keeps its own copy of every attribute (`entity.py`, `_finite` rebuilds each list on each write), so the payload's rows are a second set of the same dicts.

**Owner:** published_plan builds the horizon, plan_rows (new module, pure) projects it.

**Shape.** The payload gains one key, `horizon`, a `PlanHorizon` (new TypedDict in `payload.py`): one list per series, each on the solve's own unrounded value. It loses `schedule`, `dhw_schedule` and the `forecast` inside `space_plan` and `dhw_plan`; those two keep slots, totals and `active_now`. An unsolved payload carries an empty `horizon`.

```python
def horizon_of(data) -> PlanHorizon                 # {} before a plan
def schedule_rows(h) -> list[ScheduleStep]          # ScheduleSensor
def dhw_schedule_rows(h) -> list[DhwScheduleStep]   # DHWScheduleSensor
def space_forecast(h) -> list[SpaceForecastStep]    # SpaceHeatingPlanSensor
def dhw_forecast(h) -> list[DhwForecastStep]        # DHWHeatingPlanSensor
```

**No entity changes.** `ScheduleSensor` documents that its attribute stays as shipped, and automations read it. Every attribute keeps its name, rows, order, rounding and unrecorded flag; an entity asks the projection where it read the key.

**Every reader of the four keys** (`git grep -nE '"(schedule|dhw_schedule|space_plan|dhw_plan)"'` over the package): `sensor.py` (`ScheduleSensor`, `ScheduleStepsSensor`, `DHWScheduleSensor`, `_PlanSensorBase` and its two classes, `_next_slot_start`, the "first plan" reason), `binary_sensor.py` `_plan_outdoor_now`, `notifier.py` `_comfort` (it joined two row lists by time; the columns already are aligned, so `_comfort_cause` goes), `diagnostics.py` (step count). `debugger.py` reads neither. The card reads entity attributes only. The reload handover passes the payload inside one process, so it never meets the older shape.

**Failing test first**, in `tests/features_plan.py`: the compact JSON of a solved payload at the default horizon is under 50,000 bytes, and a planned step's time stands once in `horizon`, `space_plan` and `dhw_plan` taken together, their slots left out (today 80,458 bytes, and four times over the four old keys). `current_action` and `why_now` carry the running step's time and are not counted.

**Null control:** the four projections equal, row for row, what the base publishes, in every setup of the table; an empty horizon gives the four empty attributes and "no schedule", "no plan". **Mutation targets:** the hot-water fill (0.0 in `schedule`, absent row in `dhw_schedule`), the one-decimal tank temperature, `schedule_steps` as the shortest series, the known-price fill, `heat_source_price` absent and present.

**Counts, one cycle at the default horizon (96 steps, four plan entities):** row dicts the payload retains fall from 384 to 0; the state machine keeps its 384 in both. Rows built: base 384 for the payload and 384 on each of the cycle's three entity writes, 1536; P5 builds 768 on each write (the projection, then `_finite`'s copy), 2304, all short-lived. Nothing in the solve changes.
Kept simple on purpose: a cache per entity would bring 2304 back to 1536 and keep a second set of rows alive again, which is the finding.

**Files:** published_plan, plan_rows (new), `payload.py`, `sensor.py`, `binary_sensor.py`, `notifier.py`, `diagnostics.py`, `docs/architecture.md`, a closure for plan_rows. Tests that build a payload by hand (`tests/entities.py`, `tests/features.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/replay.py`) go through one helper in `tests/harness.py` that turns rows into a horizon; `tests/guard_pins.py` calls the plan views and changes with them.

**The plan file.** `tests/plan_view.py` writes the two views to the file the card suites draw from. It stands for what the plan sensors publish, so it puts the rows back with plan_rows and the file keeps its shape. Its readers therefore do not change: `tests/card.mjs`, `tests/card_browser.mjs`, `tests/card_drift.mjs`, `tests/card_rig.mjs`, `tests/setup_qa_render.mjs`, `docs/img/model/make_model_figures.py`, `docs/img/model/make_card_weekly_figure.mjs`, `docs/img/card/make_card_figures.mjs`.

**Goldens: six move.** `tests/golden.py` records the published dict, so `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor` and `coord_two_zone` each lose `data/schedule` and `data/dhw_schedule` (both `[]`) and gain `data/horizon` (`{}`). No number moves and every recorded sensor is equal. The six are claimed by name, one line each with those three keys as the reason, in `tests/golden/claimed_drift.txt` under a `claims-for:` equal to `VERSION`; the fixtures are not edited and the stamp empties the claims. A `shape:` line does not fit, since keys leave and enter rather than change value. The card's claim file is untouched.

**A card of the previous version** (a browser cache after the update) sees no difference: it reads entity attributes, never the payload, and names none of the four keys; the attributes are equal row for row.

**Order:** before R12-NZONE-CYCLE-SURFACE, which adds zone views to the payload: a zone's trajectory is then one more column, not a fifth row list. M1 also edits `payload.py`, in other types; either order.

### Alternatives that lost

- **Retire the two legacy sensors' attributes.** Smallest payload, but it takes away an attribute the code promises to keep. An owner's decision, not this finding's.
- **Derive `schedule` from the two forecasts.** Those are rounded to two decimals and `schedule` is not, so its values would change.
- **Put an object with cached rows in the payload.** The byte count would fall because the serializer no longer sees the rows, while they stay in memory.

## Readings, P1 and P5

One real solve per setup, prices and weather injected, clock frozen, worker replaced by the in-process solve (`proto/payload_probe.py`). The hash is over the payload with the rows projected back into the four old keys.

| setup | payload hash at base | P1 | P5 | bytes base / P1 / P5 | plan row dicts held, base / P5 |
|---|---|---|---|---|---|
| single zone, hot water | 81f644160de3ac37 | equal | equal | 80,458 / 80,459 / 32,493 | 391 / 7 |
| two zones | be20d1f14373bd4d | equal | equal | 85,678 / 85,677 / 37,442 | 393 / 9 |
| no hot water | 39d8dbc430d18828 | equal | equal | 69,742 / 69,742 / 27,208 | 291 / 3 |
| combi store active (`manual` valve, 500 l) | 9642af25313139a6 | equal | equal | 82,204 / 82,204 / 34,227 | 395 / 11 |
| heat meter, pump and house power configured, unread | 7e4d145275888d3d | equal | equal | 80,456 / 80,455 / 32,491 | 391 / 7 |
| duty mode observe | 81f644160de3ac37 | equal | equal | 80,458 / 80,458 / 32,493 | 391 / 7 |

The setups without a meter are the null for the meter row. The finding read 81,409 bytes, and 47,411 with half the horizon. The one-byte differences are `solve_time_ms`. The dicts P5 still holds are the plans' slots. The design reviewer read the store with a `smart_write` valve as well: equal, 82,209 against 34,232 bytes. The P5 column was read on all parts together, which gives the same hashes as P1 and P5 alone in the other five rows.

## P2. The fuse guard's wiring is pinned (D3-s1-02)

Tests only, so it needs no slot and no other part. `proto/fuse_probe.py` drives the real `_solve_record` with a 22 A one-phase fuse (5.06 kW) and reads the lowest ceiling handed to the solver:

| | guard on, house 8 kW | guard on, house 2 kW | guard off, house 8 kW |
|---|---|---|---|
| base | 0.0 kW | 3.06 | none |
| clamp removed | **-2.94** | 3.06 | none |
| flag flipped | none | none | **0.0** |

**The checks**, in `tests/features_cycle.py`: the three cells of the first row. The first dies with the clamp, all three with the flag; the second alone holds the house load in the sum. The finding is a gap in the tests, so the failing test is each check against its mutant, and both mutants are recorded as pins. The null control is the unmutated row. An independent prototype of this group read the same: 6 of 6 checks, 1 lost with the clamp off, 4 with the flag negated, 2 with the house load dropped.

## P4. A step-derived write is sent in the step it was cut for (D16-s2-01)

**What #4410 closed, and what it left.** At this base `_actuate_plan` cuts again once, before the first write. `proto/step_probe.py` runs the real write half on a device that is slow at one call. A write is stale when it leaves in step 1 with step 0's value:

| the quarter begins | base, stale writes | right frequency lands | P4, stale | lands |
|---|---|---|---|---|
| never during the cycle (null) | 0 | minute 20 | 0 | 20 |
| before the write half (the solve's own tail) | **0** | 15 | 0 | 15 |
| during one of the mode, set-point or supply calls (calls 1 to 4) | **5** | 20 | 0 | 15 |
| during one of the four calls after them: two displace topics, offset, frequency (calls 5 to 8) | 4, 3, 2, 1 | 20 | 0 | 15, 15, 15, 20 |
| while one of the cycle's 8 restore records is saved, worst | 5 | 20 | 0 | 15, or 20 where it had gone out before |

The first case is the finding as filed, and #4410 closed it: it stays as a pin. The class is open in the write half itself, at the finding's own figure of 5, and so is its second half: a stale frequency blocks the right one for five minutes. In the last case of row four the frequency had already gone out in step 0, so the wait is the rate limit doing its work. A cycle sends 10 calls in the first four cases on both sides, and 11 to 14 on P4 where a second pass had something to correct. The independent prototype read the same residual with fewer outputs configured: up to 4, the right frequency 305 s late.

**A lost "off", found in design.** If the quarter begins during the supply switch's own call, `note_supply` stamps the new step with the old step's command. The step tick then sees the step as served, and an "off" of the new step is **never sent in it** (read to minute 30; P4 sends it at minute 16). Same class, same seam, so P4 fixes it (the round's orchestrator ruled it in scope).

- *What a user sees today:* now and then, when a control cycle straddles a quarter, a supply the plan switches off stays on for the whole of the next step.
- *Owed by P4's pull request:* the body names it as **found in design**, beside D16-s2-01; it has its own failing test; and one release note line, for example: "A heat pump supply that the plan switches off at a quarter boundary is now switched off in that quarter; before, it could stay on for one more step when the boundary fell during the switch's own command."

**Owner.** `pump_arbiter.py` owns the step record, the re-cut and the tick; the rule goes there, once, for cycle, tick and peak guard alike.

```python
def in_step(held, inputs, now) -> bool             # the running action is still the one for now
async def run_writers(held, inputs, recut, writers) -> bool   # True: one still owes its write
```

- run_writers re-cuts before each writer when a step has begun. If the cut changed after the first writer, all run once more, since the re-cut has stamped the step and the tick would pass over it.
- Two passes at most. If the second did not end in the step it was cut for, run_writers answers **True, still owes**, and the next minute tick runs the tail again, where only changes are sent. Without that answer the tick would find the step stamped and pass over it.
- A released entry ends it: run_writers asks `entry_released` before each writer, and in_step answers False once it is set, so neither a second topic nor a write whose restore was being saved goes out.
- A writer whose restore must be saved first asks in_step once more between the save and the send: frequency and valve through one small coordinator method, the displace through a `still` argument of `heat_curve.publish`, asked before each of its sends. The tail hands `still` down through the two publish methods; asked from inside them it would cost one crossing of the seam budget (410 against 409). A publish outside the tail (a mode change, the peak guard) is not asked, as today. A refused send is not recorded.
- `_apply_action` hands `note_supply` the instant the command was read, not the instant the call returned.

**When two steps begin inside one write half.** The design reviewer's probe (`proto/two_boundary_probe.py`, theirs), re-run here on the final patch: the first long call ends at 15:01, the second at 30:01, with the minute tick running beside them. Output-minutes in which a topic, the frequency or the valve stands on another step's value, over the 32 cells where the cycle spans both boundaries:

| | sum | worst cell | cells worse than the base |
|---|---|---|---|
| base | 1516 | 64 | |
| P4 without "still owes" | 1373 | 86 | 9 |
| P4 | **883** | 58 | **0** |

The 32 cells are in `proto/two_boundary_cells.json`. The builder's test drives them and holds the rule rather than P4's totals: no cell above its base count, and the sum below the base's.

**Release during the write half**, the release begun in each of the 10 calls, with and without the boundary (20 cases). Sends by the write half afterwards:

| | entry's flag set, at the call | real unload, at the call |
|---|---|---|
| base | 9 down to 0 | 9 down to 0 |
| P4 | 3, 2, 1 for calls 1 to 3, then 0 | the same |
| cycle-lifecycle snapshot 46a894f8040a alone | 9 down to 0 | 0, but 1 (the second topic) at call 5 |
| P4 on that snapshot | 3, 2, 1, then 0 | **0 in all 20** |

The three left on P4 alone are the set-points and the supply switch, which are not run_writers' and which cycle-lifecycle's unload refuses. On the snapshot the 32 cells read the same as above, 1516 and 883. The snapshot conflicts with P4 in `coordinator.py` (3 places) and `heat_curve.py` (3): in_step goes inside its in-flight block, beside `async_arm`.

**Known limit, accepted by the orchestrator.** The supply is written after the tail. When one device takes 10 minutes per call, the tail that still owes runs again first, and the next step's "off" goes out 10 to 20 minutes later than it could (minute 45 to 55 instead of 35, the reviewer's reading). Today that "off" can be lost for the whole step.

**Failing tests first**, `tests/features_actuation.py`, five checks: one boundary in each pass, over the 32 cells (no cell above its base count, where 9 fail without "still owes"; and the sum below 1516, which fails on the base); a release in each call at the boundary, no send by the tail afterwards; call 1 (5 to 0); the frequency at call 1 (20 to 15); and, on its own, the lost "off": call 4 with a step that stops the pump (never to minute 16). **Null controls:** the quarter begins never, and before the write half: calls and values equal to the base. During an experiment `step_gate` refuses the re-cut, and all 20 cases read the same on P4 as on the base, call for call; the same gate refuses in a mode without a plan and on a stale plan, which the builder reads too. **Mutation targets:** the re-cut inside the loop, the second pass, the "still owes" answer, the release question before a writer and in in_step, the in_step answer after each save, the supply's instant. **Also pinned** (the reviewer's notes): the follower, the topics and the pumps answer nothing, so counting every writer's answer as owed changes nothing; and the docstring claims no more than that a repeated topic carries the same value.

**Relies on cycle-lifecycle** (approved 3dfeec06887d, snapshots 07eac4e932ee and 46a894f8040a), which rewrites the same writers: `async_arm` answers False once the unload has begun, and each write runs inside one in-flight block whose first act is that question. in_step is asked inside the same block, directly after it, so an unload still wins over a step. P4 therefore starts from that group's part 1 and not before. The tail runs inside the task the cycle or the tick owns; it spawns nothing.

**Does not need P3:** the readings above are of P1, P5 and P4 alone, and the values equal those with P3 on top.

**Order:** before R12-SEAM-actuation-release-F, which works on the same writers and has not started.

## P3. The pipeline and its write buffer

**Two owners, one new module**, solve_pipeline. It imports `solve_gate.py`, `payload.py` and `plan_step.py`, and never the coordinator.

- **HubWriteBuffer** holds what a solve leaves: plan, its instant, failure count, next run, running action. One method per event writes it (commit, fail, hand_over, run_action, schedule_next). Nothing else can: on the coordinator the old names become read-only views, so a stray assignment raises.
- **SolvePipeline** owns the order: begin, horizon, record, solve, commit, cut, tail, end. It is handed what it reads (9 callables) and what it causes (12), as two frozen dataclasses. It is the only caller of commit and the only one that cuts an action from a plan.

```mermaid
sequenceDiagram
  participant C as coordinator cycle
  participant P as SolvePipeline
  participant W as worker
  participant B as HubWriteBuffer
  C->>P: run
  P->>P: gate, horizon, record (private copies)
  P->>W: solve, the only long await
  W-->>P: result
  P->>P: released, mode changed or failed: leave, buffer untouched
  P->>B: commit
  P->>B: cut for the step of now, adopt
  Note over P,B: no await between commit and cut
  P->>C: tail: experiment, fuse advisor, price tile
  C->>C: write half (P4), then publish once (P1)
```

**Moved from `coordinator.py`:** the body of `async_run_optimization`, `_warm_seeded`, `_cut_action`'s body, the seven fields; `SolveRecord`, `_tariff_fields`, `_solve_band`, `_band_fields` and the fuse ceiling to a second new module, solve_record, pure. `_solve_hubs` and `_solve_record` stay: they read about 25 members of the hub, and moving them would only hand the coordinator over under another name.

**What the buffer does not do** (scope ruled as drawn here). ADR-R12-041 calls it "the only writer of hub state after a solve". That sentence is corrected to: "one HubWriteBuffer is the only writer of what a solve leaves: the plan, its instant, the failure count, the next run and the running action." For the three configuration hubs that already holds: `hub_solve_writes` reads 0 and `_ctx` is replaced whole. It is also not a delay: a learner in the tail reads what the one before it wrote, so holding writes back would change behaviour no finding names.

**Invariants a test pins** (`tests/features_cycle.py`): no await between commit and cut; a released entry, a changed mode, a failed or cancelled solve leaves the buffer as it was; the gate is free after every exit; the module does not import the coordinator; an assignment to a read-only name raises.

**Failure and shutdown paths**, `proto/life_probe.py`, one line per case, **identical on the base and on the prototype in all nine**:

| case | answer | plan taken | failures | action cut for |
|---|---|---|---|---|
| plain | none | yes | 0 | step 0 |
| solver raises | solve_failed | no | 1 | not cut |
| result two steps late | none | yes | 0 | step 2, the running one |
| reload releases the entry during the solve | shutdown | no | 0 | not cut |
| fixed mode set during the solve | none | no | 0 | the fixed action |
| request during the solve | none | yes, 2 solves | 0 | step 0 |
| cancelled in the solve | cancelled | no | 0 | not cut |
| experiment raises after the commit | solve_failed | yes | 1 | step 0 |
| cancelled after the commit | cancelled | yes | 0 | step 0 |

The eighth row is odd (a good plan counted as a failure) and kept: no finding names it. Relied on from cycle-lifecycle: its registry's run cancels the refresh only after the released latch is set, so the re-run in the pipeline's end is not started at an unload.

**Solve time and memory:** solves per run are equal in all nine cases, the inputs are the same record, and the plan is held once, as before.

**Tests:** `tests/solve_state.py` (new, from the independent prototype) gives the suites a setter for the read-only names, so their some 440 lines that set or read those names stay. Suites that patch `_warm_seeded` (`tests/dst_checks.py`, `tests/features.py`) or name `SolveRecord` on the coordinator module change the name. Killed-by records follow the functions. The debug line with the forecast ranges, which the prototype dropped, stays.

**Fuse advisor.** The monthly what-if's verdict and its instant leave for a module of their own, fuse_advisor (new): `FuseWatch` holds them and is their only writer; the coordinator asks it one `FuseQuestion`. `proto/advisor_probe.py` drives 14 cases (feasible, too cold, failed, cap not echoed, fresh, a week old, month turned, blocked, not admitted, stored, no fuse, smallest fuse): verdict, instant and the caps asked for are identical to the base in all 14. The builder puts the 14 cases in the suite as one check.

**Two budgets, corrected after the approval.** The first patch kept the advisor's two fields in the write buffer. A grid-seam method then reached the pipeline, and `seam_cut_total` read 423 against a budget of 409. An untyped record and a method named like another class's kept two members alive by name only: `name_kept_members` 37 against 35. With the module above, `SolveRecord` typed in the pipeline and the method named run_action, both read 409 and 35, as on the base.

**Taken from the other prototype of this group** (41699d513eb0, 05baa2294c5e): the pipeline module, the read-only names, the test setters and the fuse advisor's module, whole; its class is renamed, since `FuseAdvisor` is already a payload type, and it keeps the log line for a blocked channel. Its first cut had the write buffer and the pipeline apart; here they are one part, since the buffer has no caller without the pipeline.

**Conditions from the design review**, for the builder: structure and score are read first, at the base and on the part; the released pins are recorded **before** the plan is taken, as on the base (the patch now does so, as an effect of its own); the check that an assignment to a read-only name raises runs where `tests/solve_state.py` is not imported; and nine more files name something P3 moves: `tools/audit/enumerate.py`, `tests/features_inputs.py`, `tests/features_surface.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/worker_deadlines.py`, `tests/manual_plan.py`, `tests/optimality.py`, `tests/doc_claims.py`. P2's pins move with the fuse ceiling.

**Starts after** P1, P4, and the three groups that change the same function: money-settlement, services-repairs-F and config-validation.

## Order with the other groups

| group, at the head read | touches of what moves | order |
|---|---|---|
| cycle-lifecycle 07eac4e9 | P4's writers, `async_run_optimization` | its part 1 before P4 |
| money-settlement 84872743 (not handed off) | `_build_plan_views`, `_tariff_fields`, `_solve_hubs`, one line of `async_run_optimization` | either side of P1; before P3 |
| services-repairs-F 72a1ee4c | `_command_frequency`, `_note_solve_failure`, `async_run_optimization` | before P4 and P3 |
| config-validation 81c6c8d9 | `_apply_action`, `async_run_optimization` | before P4 and P3 |
| learners-admission-F 184f5c22 | `_capacity_caps`, which stays | free |
| entry-config-F 12d93629 | nothing | free |
| actuation-release-F, not started | P4's writers | after P4 |
| inputs-freshness-F, not started | reads `coordinator.py` | free by its seam; to be read at its first head |
| learners-sysid-F | not `coordinator.py` | free |
| M1 (its verdict 544e81a3) | `_fold_away`, or nothing; `payload.py` beside P5 | free |
| M3, not started | `coordinator.py`, readers and tariff | after P3 |
| NZONE-LEARNER, not started | learners | free |
| NZONE-CYCLE-SURFACE, not started | payload, writers, cycle | last, after P3, P4 and P5 |

At three holders of `coordinator.py` at a time: P1 with cycle-lifecycle part 1 and one of the four in the middle; then P4; then P3.

## Setups

| D12 setup | P1, P5 | P2 | P4 | P3 |
|---|---|---|---|---|
| single zone, two zones, no hot water, combi store, no heat meter, observe | payload table: equal | the guard reads house power, not the plant | the re-cut asks the plan, not the plant | the same six hashes with every part applied |
| no fuse, or no house meter | as above | none; the whole fuse | | |
| no supply switch, no frequency, valve, curve or topic | as above | | a writer with nothing configured returns at once, in either pass | |
| fixed mode, off, stale plan, experiment | as above | | the gate refuses the re-cut: one pass, as today | nine-case table |

## Structure and score, against the plan's figures

The plan's revision 12 projected `coord_footprint` 1900 and `coordinator_multiassigned_attrs` 70. Revision 13 withdrew both as aims without a prototype. Read with `tests/structure.py` and the score's own `vector.py`, one tree per row (`proto/measure.sh`; `proto/counters.py` reads the three counters alone):

| tree | `coord_footprint` | `coordinator_multiassigned_attrs` | `params_over_10` | dS, full vector | budgets over |
|---|---|---|---|---|---|
| base, fb6a588c058e | 2520 | 99 | 7 | | none |
| P1, and P1 with P5 | 2482 | 99 | 7 | +0.022 | none |
| P1, P5 and P4 | 2483 | 99 | 7 | +0.021 | none |
| P1 and P3 | 2418 | 92 | 7 | +0.164 | none |
| all parts | **2419** | **92** | 7 | **+0.164** | none |
| projection, revision 12 | 1900 | 70 | one fewer | +0.90 without the parameter term | |

P5 changes neither counter and P4 adds one statement. Over all parts no other scored metric or tripwire moves, the gate reads admissible, and five structure metrics fall besides the counted one: `class_excess_loc` 16168 to 15821, `module_excess_loc` 21314 to 20808, `max_class_loc` 7315 to 6990, `methods_over_150` 13 to 12, `functions_cc_over_15` 24 to 23. The seam map was completed for the reading with each new method as `core`; the builder records the same.

**What the projection rested on that does not hold:**

- *That the solve step is a third of the coordinator.* 1900 needs 620 statements to leave. The base's 2520 statements are 1931 in the class and 589 in functions that are handed the coordinator, chiefly `pump_arbiter.py` 153, `coordinator.py` 153 and `boost.py` 120. The solve path in the class (the run, the cut, the tail's fuse advisor, the record, the hubs, the capacity caps, the plan views, the payload assembly) is 168. If every one left, the reading would be about 2352.
- *That many shared attributes are the solve's.* 70 needs 29 to leave; the solve owns 7. Of the 99, 68 are written by construction and by at most one other function: they are counted because construction is a function of its own, not because writers compete.
- *That the function over ten parameters is on this path.* `_replay_step` is the interval replay's model step, for the learners. No part here touches it.

**The one further move that is large enough** is the learners' step: their state and their order to an owner outside the coordinator. Counted by method name, not prototyped, it is 35 methods, 1,388 lines and 418 statements, and about 38 of the 99 attributes have only learner writers besides construction. As upper bounds that is about 2000 and 54, so even with it the footprint stays above 1900; every value a learner still reads from the coordinator takes something off. The cost is an XL design of its own and at least one slot on `coordinator.py`, after learners-admission-F and NZONE-LEARNER, which change the same methods. It is **not** added to this group; whether to plan it is for the architect-planner.

## Alternatives that lost

- **Move the methods into a class that holds the coordinator.** The footprint would fall because the counter reads module functions and not such a class; nothing would be decoupled.
- **P4 as a check at the end of the cycle.** The stale values would have been sent, and the frequency blocked.
- **P4 by holding the writes until the quarter has passed.** Every cycle near a boundary would stop actuating.
- **One write per step, sent by the tick alone.** The cleanest end state, but it moves every actuation up to a minute and changes what the cycle does today.

## Not run

The suites on this prototype (the tests are not converted), P4 on part 1 of cycle-lifecycle beyond the snapshot named there. The other prototype's suites: `tests/features_actuation.py` 264 of 264, `tests/features_cycle.py` 14 of 14 on an earlier cut, `tests/features.py` not finished.

## Open questions

None. The buffer's scope and the lost "off" are ruled, and stand in P3 and P4.
