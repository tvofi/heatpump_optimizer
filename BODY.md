R12-NZONE-LEARNER, part 2 of 2: a house with zone groups learns its heat-loss level from all groups together, and one ratio on every group's configured loss but the first. A house without zone groups keeps every number it has. The design is `design/r12-nzone-learner` at `899771ef`, approved.

- **Heat goes where it was called for.** A replay on fixed heat shares books the heat of a closed group to an open one, up to 63 % wrong in the design's probes. Every replay now weighs each group's share by the part of the interval its thermostats called. Where one group's calling is unknown, the shares stay as configured and only the level learns.
- **The level** is fitted on the groups' own thermometers together, by mass, so a first group set warmer than the rest no longer pulls it.
- **A ratio learns** only for a group with a thermometer, beside groups that read, whose rooms' record says `separable`. Each group held back says why and which group holds it (`calling_unknown:g3`, `collinear:g1`, `neighbour_unread:g2`).
- **One replay per interval** serves the level, the ratios and the slabs; a heat counter's span is replayed on its own heat. Each group's slab is carried from cycle to cycle.
- **Store:** the added `zone_loss_*` keys, no migration. The lower floor's own keys are kept, so removing the groups brings its ratio back. A changed thermometer empties that group's ratio alone. A damaged entry leaves its own group unlearned and the other learners load.
- **Experiments:** a step is bounded by the hottest group, and the fit is refused by name on several groups.
- **Moved to pay the size:** `learner_progress_view` to `learner_progress.py`, two predicates to `fabric_learning.py`, and the re-anchoring out of the coordinator class, one rule in `zone_learning.reanchored` for the lower floor and the groups. A replay takes its interval instead of its four parts.

- **What a user sees until R12-NZONE-CARD-DOCS:** nothing new. The card draws the house, lower-floor, solar and gains rows and no row for a group. Why a group is held back (`collinear:g1`) stands only in the model status sensor's `learner_progress` attribute, beside codes such as `colder`.

Different from the design, on purpose: no wait after a gap in the calling reports. The design asked for three slab time constants; the design reviewer's own plant shows no gain from a wait, and the check on a lost day agrees.

### Setups (D12)

On a real coordinator in `tests/features_surface.py`, three to five days a run unless stated.

| Setup | Behaviour | Null control |
|---|---|---|
| One zone, two floors | Same bits as part 1 | Part 1's digest |
| Four and eight groups; radiators, slabs, both | Ratios within 0.05, level within 0.04 | Configuration right: the same bounds. Shares fixed: over 0.25 wrong |
| First group 2.5 K warmer or cooler, no calling reported | Level within 0.04, ratios exactly 1.0, open-window detector shut | The first group alone: over 0.12 wrong |
| First group warmer, calling reported | Level within 0.08, ratios within 0.15 | The same house configured right |
| Calling lost for a day | Ratios stand still, then learn on | The days before and after move |
| A window open three hours in one group | The detector trips | No window: it does not |
| A group without rooms, with a plain sensor only, or silent; two verdicts other than `separable` | Every ratio exactly 1.0, the level learns | Every group reporting: all learn |
| A thermometer unread or missing | That group and its neighbour stand still | The third group learns |
| Defrost, a stove, a window, cooling, no outdoor reading | Frozen by the lower floor's own reason | A plain day, away, and a valve on commanded heat teach both |
| Behind a mixing valve, heat metered | Ratios within 0.05 | |
| Two floors stated as two groups | The lower floor's own ratio to 0.06 | Off by 1.15 and right |

The section first simulated ten days a run and took 131 s on a loaded Mac; it now takes 22.5 s of CPU with the same 44 checks, because every mutant in these files runs it. Given up for that: a house of three groups and one with four like set-points in the learning runs, three of the five verdict codes (`held_back` passes any code through one line), and the two floors off by 1.4. `tests/features_model.py` drives three groups through one interval and its carry.

Not run on the coordinator: a wood tank as its own store, a circuit around the valve, hot water in the interval.

## Head

`f988e0f2ecd8672e66f97a929e92cedbc01649ec`, on part 1 `5da34abdfbfb26a9a574146ef233ab577648a3d1` and batch C `4cc3d7f1dc7a3134c2f9f8e14373175e2c46cda4`. The code is as it was at `1309758f`, where the cloud suites ran; the commits after it change `tests/`, the closure list and D5's seats alone. To read this part alone: `git diff 4cc3d7f1 f988e0f2ecd8`.

## Mutation proof

Failing test first: on the base, `tests/features_surface.py` ends in an error at the new section, since `zone_learning` has no `replay_params`.

122 mutants of the added lines were run on the model sections. 37 lived at first and got a check, or are killed by another script:

- the last two, `df5223b5` (a reset scale) and `dfe68cf6` (no calls to correlate), by `tests/features.py` and `tests/features_inputs.py` (#4360's check)
- every other one by a named check of `tests/features_model.py` or `tests/features_surface.py`, in a process that is green on the head

None is known to live.

## Null control

- One zone and two floors: the same bits as part 1, by the digest in the setup table.
- Every row of that table names its own control.
- `tests/features.py`: 6650 checks, none red, at `1309758f` in the cloud.

## Figures

- `python3 tests/structure.py`: three rows lower and none raised: `class_excess_loc` 15622 to 15620, `max_class_loc` 6860 to 6825, `module_excess_loc` 20251 to 20104
- `python3 tests/closure.py no-copies`: clean.
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD`: passes. The head before it held 4629 units of 4500 in D5's second seat; `dev/audit/config/scopes.json` is batch C's re-cut, byte for byte.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: 1138 checks, all pass; `tests/features_cycle.py`: 28, all pass
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: 672 checks, all pass
- The general law and the anchors give the same bits as the two-zone ones they replace in 200000 of 200000 draws, 68339 of them resets.
- CPU, one run on a loaded Mac: the room report at 32 groups takes 122 ms, of which the groups 78, only when the record changes. One half-hour replay takes 0.4 ms at 1 to 32 groups.

Five audit harnesses that read the old names are repaired. `r10_cop_gate_slab.py` reads the power off the interval a replay is now handed (not run again). `cop_dither_fabric.py`, `learner_inputs_swap.py` and `r10_scores_envelope.py` print the same on this head and on the base. `r10_heat_meter.py` gives the same clamp lines on both; its other arms stop on both trees at a stand-in coordinator older than this change. Five others, `r10_night_folds_learners.py`, `r10_ratio_anchor.py`, `r10_vent_bias_window.py`, `r11_dead_state_mutants.sh` and `r11_no_indoor_learners.py`, stay as records, since no bug class or latest-round verdict cites them.

## Red checks

On batch C alone, one, and it is batch C's: `tests/entities.py`'s learner census does not list `_load_scalar_learners`. Batch D lists it.

Answered since the cloud run at `1309758f`, where `tests/entities.py` was red on more:

- **The frozen script was seven lines over 106168, all from this part.** It is 106166 lines now: two adapters are one line each and two imports are gone. No check changed.
- **The census** has the two new names: `_space_interval`, which reads the interval's draw through the meter's slab split (with `planned`, the commanded draw where nothing was read, for the slab carry alone), and `GroupWatch.observe`, which keeps one cycle's readings and learns nothing.
- **Three closures lacked eight reads**, none from this part. `tests/finite_boundary.py` (the English texts and three stub modules) is not touched here, and `entry_tasks.py` and `worker_pipe.py`, which `tests/structure.py` and `tests/typing_ruler.py` read, are batch C's files. Batch D's head lists all eight; this branch now does too.

- **The learner's test section stood in `tests/features_cycle.py`.** Its home by the freeze's rule is `tests/features_surface.py`, and it stands there now, whole. `features_freeze.py --check` still refuses two sections, both the base's (modes-F, scenario_savings).

The whole `tests/entities.py` was not run again at this head. The census was, alone: 332 seams, the one refusal above.

The architecture score is not read yet and follows.

## Unpinned sites

8 of this part's sites are not pinned in the ledger yet; they are killed as above. The table's total is 1199 sites over the budget's 779, nearly all of it from the predecessors, and is brought down in the batch's own pin run.

## Forward-carry

- R12-NZONE-CYCLE-SURFACE: the state holds each group's read temperature, so do not read `sensor_entity` again. The group report is in `room_record.report_of`; label `a_per_h` as not a loss.
- R12-NZONE-CONFIG-FLOW: the group editor says that a group without a thermometer, or beside one, does not learn its loss; that a wrong emitter share or coupling shows as a wrong loss; and that ratios need a calling report from every group.
- R12-NZONE-CARD-DOCS: a row for each group from `learner_progress["zone_<id>"]`, with a sentence for each code that holds a ratio back and never the code; and no lower-floor row in a house with groups, which can still hold an old lower-floor ratio.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
