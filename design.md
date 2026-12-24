# R12-NZONE-LEARNER: each zone's own share of the heat loss

Size L, CORE, no findings and no finder harness: the group builds ADR-R12-034's learner, and the evidence is this note's probes.
Read at batch B `f452357c7f` (its later head `4623d0ed` changes no product file; it holds R12-NZONE-SCHEMA and learners-admission-F). Also read: R12-NZONE-PHYSICS `11c74a8b` (its r2 is being built), learners-sysid-F's snapshot `520c8e5a6d8d` (not handed off), and the umbrella design `78359e6f99` section 3.5, called "the umbrella" below.

**In short**

- Two parts. Part 1 moves today's lower-floor learner out of `coordinator.py` with the same numbers. Part 2 makes it learn any number of zone groups.
- Three departures from the umbrella. The groups its gate admits are those whose thermostats open at different times, and there the replay heats closed rooms: ratios up to 63 % wrong. Weighing each group's heat by its calling brings that to 1 %. The house's level is learned from all groups together, not from the first. And a group whose calling is unknown stops the ratios, also where it has only a thermometer.
- A house without zone groups keeps every number it has today. No store migration, no budget raise.
- Revision 3 answers design-verdict `84f54b6f`. No decision is open.

## 1. Owner of the seam

`zone_learning.py` (new, pure, under 700 lines) owns every ratio on a zone's configured loss: which zones can be measured, the step, the gates per group and the report. `coordinator.py` asks the freeze question, replays, applies and saves. `fabric_learning.py` keeps the level, the re-anchoring and the sensor table. `room_history.py` keeps the thresholds and helpers, and its own report is unchanged.

Unlike in the umbrella, the module imports `thermal_model`, for `learner_newton_step` and `is_sunlit_interval`; a copy of either is refused. No import cycle arises.

```mermaid
sequenceDiagram
    participant C as coordinator (cycle)
    participant Z as zone_learning
    participant M as thermal model (off the loop)
    C->>Z: split_zones(params, config)
    C->>C: freeze, dark interval, heat measured (_replay_gate)
    C->>Z: measurable(zones, opening, verdicts)
    C->>Z: replay_params(params, call shares)  [Part 2]
    C->>M: one replay
    M-->>C: predicted state
    C->>Z: fold_splits(zones, splits, level, observed, predicted)
    Z-->>C: new ratio and count per zone
    C->>C: publish, save every tenth sample
```

**Kept true**

- One and two floors: the level (`house_heat_loss_scale`) on the first zone, the ratio on the other, as today.
- Groups: the level on the heat balance of the whole house, one ratio on every group but the first.
- The conductance between groups comes from the configuration and is never fitted.
- Groups: one replay per interval gives the level and the ratios, and every replay of an interval splits the heat by one rule.
- A zone without its own thermometer keeps ratio 1.0.

## 2. What the learner can and cannot tell

Probes in `proto/`, on the physics head's own step; half-hour steps, 0.05 K sensor noise, 20 days unless stated, three seeds. "Error" is the learned ratio against the true one. Four equal groups, coupled by 0.05 kW/K, as much as one group's own loss.

**The step.** Today's bounded Newton step, applied per group (`est.py`):

| House | Worst error |
|---|---|
| Null: configuration right | 0.011 |
| Two groups, ratios off by up to 40 % | 0.006 |
| Four groups, same | 0.018 |
| Eight groups, same | 0.015 |
| One group's share of the heat configured 20 % low | 0.151 |
| Coupling configured at half its true value | 0.187 |

A joint fit of loss and heat share per group is worse everywhere, 0.28 to 0.73.

**The gate** (`gate.py`, `gate2.py`), true ratios 0.7, 1.4 and 1.0 for the learned groups:

| Rooms | Room report says | Worst error, fixed heat shares | Worst error, shares weighed by calling |
|---|---|---|---|
| Always calling | `always_calling` | 0.018 | 0.011 |
| All call together | `collinear` | 0.013 | 0.022 |
| Call apart, same duty | `separable` | 0.276 | 0.011 |
| Call apart, duties 0.5, 0.3, 0.7, 0.5 | `separable` | **0.628** | **0.010** |
| Same, one group reports no calling | `separable` | | 0.362 |
| Same duties, configuration right | `separable` | 0.484 | |

So `separable` is the condition under which fixed shares are wrong. Hence three rules for the ratios, all in Part 2:

1. The replay weighs each group's `emitter_share` by the part of the interval its rooms called. Behind a valve the circuits' total conductance shrinks by the same open part, because a closed circuit draws nothing (`emitter_design_delta_t` over the open part, for the replay only). Measured behind a manual valve with the buffer's heat metered (`valve.py`): worst error 0.81 with fixed shares, 0.20 with the shares alone, 0.007 with both, and 0.007 on the null.
2. One rule for unknown: a group with an emitter whose calling is not known over the whole interval stops every ratio of the house. That is a group whose thermostats Home Assistant cannot see, one that reports no calling, and one with only temperature sensors. No group counts as always open. The umbrella's section 3.5 lets a group with a thermometer and no rooms learn; this design does not. The level still learns.
3. The mandated gate stays: a group with rooms learns only at `separable`. It then also proves that the rooms mapped to a group respond to that group's calling.

Reports cost this much (the reviewer's plant): 15 to 45 minutes late, ratios 5 to 6 % off; one in ten half misread, 15 %.

**The level** is learned in `_async_learn_house_heat_loss`, which also feeds the solar aperture, the internal gains, the open-window detector and `room_source.fold_coefficient`. With groups it takes the ratios' replay and one residual: the groups' own thermometers less the prediction, weighed by thermal mass, over the groups that have a reading. Its temperature difference is weighed by configured loss; its loss and mass are the whole house's. It needs no calling report, because heat sent to the wrong group cancels in the sum; only today's gates apply: freeze, dark, 6 K, 1 K. All five consumers take this residual, with the whole house's mass. `whole.py`, set-points apart, own thermostats, nothing known of the calling, no ratio learned:

| House | Level error, first group | Level error, whole house |
|---|---|---|
| Null: like set-points | -0.10 | -0.02 |
| First group 2.5 K warmer; 4 K warmer | -0.22; -0.28 | -0.01; -0.02 |
| First group 2.5 K cooler | +0.16 | -0.01 |
| Ratios 0.7, 1.4, 1 | -0.11 | -0.02 |
| Warmer, third group unread; first unread | -0.22; +0.03 | -0.02; +0.02 |

**One replay, one slab.** Heat sent to the wrong slab cancels only if that slab gives it back in the next interval. So the heat is split by one rule everywhere: weighed when every group's calling is known, by the configured shares when one is not, and then only the level is learned. The slabs follow the same rule: `_propagated_slab` runs every cycle with groups, returns each group's slab, and `zone_learning.observed` writes them to `zone_slab_temperatures`. After a gap in the calling reports the ratios wait three slab time constants (mass over transfer), since the slabs then hold heat split by the configured shares. The reviewer measured, ratios off: two replays on one stored slab, level 40 to 42 % low; one weighed replay, 2 % low and ratios within 0.03; with the first group also warmer, +0.05 and 0.10.

**The open-window detector** stays quiet on the whole house's residual in every row above, 0 false trips in 20 days, three seeds. My plant does not trip falsely on the first group either, so it does not show the difference. The reviewer's does: warm first group, one false trip per seed on the first group's residual, none on the whole house's, by a change of that one line. The price is a real window, three hours, eight times that group's loss, nine events: in the first group 9 of 9 found before and 5 of 9 now; in the third group 0 of 9 before and 7 of 9 now.

**Two floors stated as two groups** learn the ratio within 0.01 of today's learner (`valve.py floors`), but only where both report calling. Without thermostats, rule 2 stops the ratio there, while the two-floor setting keeps learning it.

**A neighbour without a thermometer** moves the ratios next to it by 0.13 and 0.11 (`level.py`), one of them right before. So a group learns only while every group it borders is read.

**Sun.** The brief asks for a solar response from `room_history.py`. That record has no sun column, and the umbrella rejected one. With one added (`sun.py`), a group with twice the sun reaches t = 2.6, under the gate of 3.0. So the solar split stays configured, and learning stays on dark intervals. The report's `a_per_h` is not loss over mass (0.001 to 0.015 where the truth is 0.025); its description says so.

## 3. Part 1: the move, same numbers

`_async_learn_lower_floor_loss` and `_apply_lower_floor_loss_ratio` leave the coordinator. `zone_learning.py` gets `Split`, `split_zones`, `measurable` and `fold_splits`; `coordinator.py` keeps `_async_learn_splits` and `_apply_split` as module functions and one `_splits` in place of two attributes. The 6 K and 1 K gates move to `fabric_learning.py`, beside the step they share. Measured on `proto/part1.patch`: the same bits in 180 of 180 random intervals for each of four layouts (`equal.py`), no structure metric up and six down. The tests reach the learner through three helpers in `tests/harness.py`. The fixer owes the architecture score.

## 4. Part 2: zone groups

| Step | Files | What |
|---|---|---|
| 1 | `zone_learning.py`, `inputs.py` (called, not changed) | `observed(state, params, readings, carried)`: each group's `sensor_entity` through `inputs.read_room`; a group without a reading carries the model's figure; the slabs are `_propagated_slab`'s, one per group |
| 2 | `coordinator.py` | `_update_current_state` calls it, only with groups configured |
| 3 | `zone_learning.py` | `split_zones` for groups; call shares over the interval; `replay_params`; rule 2, the verdict and neighbour gates |
| 4 | `fabric_learning.py`, `thermal_model.py` | The re-anchor law and the anchors for any number of ratios; `house_evidence` gives `_async_learn_house_heat_loss` its residual and temperature difference; `house_loss_terms` the whole house's loss and mass |
| 5 | `coordinator.py` | Load, save, void and snapshot restore of `zone_loss_*` |
| 6 | `zone_learning.py`, `room_history.py` | `group_identifiability_report` as the umbrella defines it, with its carry dr2-5; `room_history`'s helpers get public names |
| 7 | `learner_progress.py`, `sysid.py` | A row per group; section 5 |

**Where a group's temperature comes from.** Nothing reads `sensor_entity` today, and R12-NZONE-CYCLE-SURFACE, which the umbrella gives the reading to, comes after this group. This group cannot learn without it, so it owns the reading, and CYCLE-SURFACE uses what is in the state. The indoor thermometer stays the house's reading: where the first group has no thermometer of its own, that one stands for it, as on a one-zone house.

**Call shares.** `rooms.readings_of` holds each room's `calling` for the cycle. A bounded list of (time, share per group) is kept beside `rooms.advance`, and a pure function gives its time-weighted mean over an interval. `FabricInterval` and `heat_energy.close_span` stay as they are, and a heat-meter span over several cycles works. After a restart the list does not cover the interval, so nothing is learned from it.

**Re-anchoring.** Today's law with sums over the zones where it has one lower zone: `proto/law.py`. With one ratio it gives the same bits as `reanchor_heat_loss` in 200 000 of 200 000 draws, 68 445 of them resets. With 2 to 31 ratios, no evidence lands on the configuration exactly, and full evidence keeps every zone's measured loss to 8e-14. The order of the factors in `const` matters: the other order differs in 750 draws.

**Store.** `zone_loss_{ratios,samples,anchors,entities}` are already declared by R12-NZONE-SCHEMA. Only added keys, so no version step and no migration. An older version ignores them. With groups configured, the lower-floor keys are saved as they were loaded, so removing the groups brings the old ratio back. A group whose `sensor_entity` changes loses its own ratio, count and anchor; a removed group's keys are dropped at the next save; a renamed label changes nothing, because the key is the id.

## 5. System identification on a house with groups

At the physics head a house with groups is treated as one zone, which is wrong in both uses (`proto/probe.py`, 40 random houses each, 2 to 8 groups):

| Groups' emitter, mass and loss | Hottest group, asked for 0.80 K |
|---|---|
| Null: equal | 0.80 |
| Within a factor 1.5 | 1.11 median, 1.50 worst |
| Within a factor 2.5 | 1.73 median, 3.62 worst |

- **The fit** (`KIND_FIT`): refused by name on a house with several groups. It would adopt one thermometer's answer as the whole house's, and the passive learner reaches the level anyway. A fit over groups was not measured.
- **The pump probe and the sweep**: predicted on the groups, and bounded by the hottest one. `_two_zone_plant` becomes the plant of any `several_zones` house, and `_held_equilibrium` gets the groups' linear balance.
- **One group** counts as one zone, as `several_zones` already says.
- `adoption_decision` and `seed_from_plant` read `house_heat_loss_base`'s parts for groups. Two floors keep today's lines.

## 6. What people see

| Install | Behaviour |
|---|---|
| No zone groups | Exactly today's |
| Too little data | The ratio stays 1.0, the count 0; the group's row says `short_history` with the pairs it has |
| Rooms that always call together | Ratio stays 1.0, `collinear`, and which group it cannot be told from |
| Rooms that always or never call | Ratio stays 1.0, `always_calling` or `never_calling` |
| A group whose calling is unknown | Every ratio of the house stays 1.0; the level learns. `calling_unknown` names the group that holds the others back |
| One group stuck at heating | It stops itself (`always_calling`); its neighbours learn up to 13 % wrong. Documented, as is a valve that modulates while it says heating (45 %) |
| No thermometer in the group, or in a neighbour | Ratio stays 1.0; `no_sensor` or `neighbour_unread` |

What is shown with today's texts: each group's learner row is `frozen`, and the card then says "Paused until its inputs are usable again." The Room Separability sensor already lists `no_action` for each room without a calling report. No new text is needed; the row itself comes with CYCLE-SURFACE.

The report is cached under a key of its own in `room_record.report_of`'s dict. The room sensor picks its three keys and does not change. `diagnostics.py` line 400 exports the dict whole, so the export gains the group ids, never the labels.

## 7. Setups (D12)

Every row runs in `tests/features_cycle.py` on a real coordinator. "Same" means the same bits as the base.

| Setup | Claim | Null control |
|---|---|---|
| One zone; two floors with and without a lower thermometer | Same | The pin fails if a gate is dropped |
| Two floors stated as two groups, both reporting calling | The learned ratio agrees with the lower floor's to 0.02 | Ratios right: stays within 0.02 of 1.0 |
| 3, 4 and 8 groups; radiators, slabs, mixed | Error under 0.03 after 20 days | Ratios right: under 0.03 |
| Rooms call apart, duties apart (heat split by share alone) | Error under 0.03; under 0.20 where emitters draw by water less node | Weighing off: over 0.25 |
| First group 2.5 K warmer, and cooler; no calling reported | Level within 0.04; the detector does not trip | Like set-points: within 0.04. The first group's residual: over 0.12 |
| Ratios off, first group 2.5 K warmer, calling reported: level and ratios learned together, slabs carried | Level within 0.08, ratios within 0.15 | The same house configured right: the same bounds |
| Calling lost for a day, then back | The ratios do not move until the slabs have settled | No gap: they learn throughout |
| A window open three hours in one group | The detector trips | No window: it does not |
| One group without rooms, without calling, or with sensors only | Every ratio stays exactly 1.0; the level learns | The same group reporting: ratios learn |
| Rooms: collinear, always, never, too short, no calling | Ratio stays exactly 1.0 | The same house at `separable` learns |
| One group unread; its neighbour | Both stay exactly 1.0 | Read again: both learn |
| Valve, buffer, wood tank as its own store, circuit around the valve | Learns with a heat meter; error under 0.05 | No meter and no power reading: frozen as today |
| Hot water or diverter in the interval; stove or solar heat; away; defrost | Frozen by the reason the lower floor gives today | The same interval without it folds |
| Sunlit interval; under 6 K; residual over 1 K or NaN | No fold | Just inside each limit folds |
| Store from before; group added, removed, relabelled; its sensor swapped | Only the touched group changes | Reload with nothing changed: same |
| 100 steps of learning | The conductance matrix is unchanged | The ratios did move |

`tests/features_surface.py` holds the diagnostics row, `tests/config_flow_steps.py` nothing: no form changes.

**Cost.** Two replays per cycle, the learning one and the slabs', as on two floors, off the event loop. The group report runs where the room report runs, on a changed ring only. The fixer measures both at 32 groups.

**Mutation targets:** each gate in `measurable`; the clip and the finite check in `_apply_split`; the call weight and rule 2; each weight in `house_evidence`; the share rule in both replays; the wait after a gap; the neighbour gate; the reset loop and the factor order of the law; the NaN row filter; the drop of a removed group's keys.

## 8. Other sites, and why they stay

`git grep -nE 'lower_floor_loss|two_zone_enabled|house_loss_terms|learned_zone_temperature|reanchor' -- custom_components/heatpump_optimizer`

- `topology.py`, `sensor.py`, `payload.py`, `assistant.py`: show the lower floor. Groups are CYCLE-SURFACE's.
- `entry_config.py`, `store.py`, `const.py`: keys and bounds, already there.
- `tools/audit/archscore/planted/perturb/G2` and `G5` name the retired method on a frozen older tree.

**Rejected**

- *A replay of its own for the level*: right only if it also keeps its own slabs, a second stored state.
- *Fit the level on the first group with weighed heat*: the reviewer measured -0.09 with a cool first group, and it needs every group's calling.
- *Refuse groups whose rooms call apart, instead of weighing*: leaves only the groups the mandated gate already refuses, so nothing would ever learn.
- *Drop the verdict gate*: collinear groups learn well in the model, but the brief mandates it, and refusing costs only a ratio left at 1.0.
- *Let a group learn beside an unread neighbour*: average error 0.18 against 0.24 unlearned in the case above, but it moves a group that was configured right by 11 %.
## 9. Against the groups in flight

**learners-sysid-F** touches none of the functions Part 1 moves. A trial merge with `520c8e5a6d8d` conflicts in two import lists in `coordinator.py`. It owns the joint fit, the sample bounds, `_slab_drift_bias_halfwidth` and `SENSOR_LEARNERS`'s new rows; this group the two residual gates, section 3 and, in `adoption_decision`, only the `base_u` lines.

**R12-NZONE-PHYSICS**: Part 2 uses its `zone_groups`, `zone_loss_ratios`, `several_zones`, `zone_heat_losses` and `with_zone_temperatures`.

**R12-NZONE-SOLVER** reads the ratios through the parameters only.

## 10. Decisions and carries

Decided by the coordinator: two parts; Part 1 on batch B, merging learners-sysid-F before its handoff if that exists; Part 2 also after R12-NZONE-PHYSICS; one coordinator slot, above the cap; the reading of `sensor_entity` is here; the level on the whole house; one rule for unknown.

Received carries: `_slab_drift_bias_halfwidth`'s two mutation tests go into Part 1, the joint fit's two are re-read at learners-sysid-F's head, `CMP_BOUND 90acd163` goes to `survivor_triage`; dr2-5 is step 6; the text rule (ADR-R12-049) applies.

- Carry: R12-NZONE-CYCLE-SURFACE (item nzl-1): the state holds each group's read temperature; do not read `sensor_entity` again. Emit the group report from `room_record.report_of`; label `a_per_h` as not a loss.
- Carry: R12-NZONE-CONFIG-FLOW (item nzl-2): the group editor says that a group without a thermometer, or beside one, does not learn its loss, and that a wrong emitter share (20 % gives 15 %) or a wrong coupling (half gives 19 %) shows up as a wrong loss, and that ratios need a calling report from every group.
- Carry: R12-NZONE-CARD-DOCS (item nzl-3): document section 6's codes.

**Not run:** the architecture score, the test suites on the prototype (the retired names fail there by design), a wood tank as its own store or a circuit around the valve, and a real installation's record.
