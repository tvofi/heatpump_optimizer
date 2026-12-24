Design review: revise 34d9d4cb33d30aad57d0b3d365cd37410995dad8 class-open: section D leaves two fixed cycle-length limits in place, and section C leaves the readers of the configured interval unlisted

Round 1. Read against `origin/main` `c9c5b96f`. The spike was run on a scratch stack of `3fd246fc` and `3209bc88`, and part of it again on the three parents' present heads. The shape is sound: owners, sections A, B, E and the measurements hold. Two points on siblings are to be answered, and both fit size L.

## Revise points

1. **class-open: two sites of N-fixed-cycle-length are missed.** The note's enumeration greps constant names, so it cannot see a literal.
   - `external_heat.py:293`, `account_provenance`, `if not 0.0 < dt_h <= 1.0`. Driven for 12 h with the coupling patched to 0.5 kW and a 20 kWh tank: at 10, 30 and 60 min the pump-origin heat is 6.00 kWh and the fire share 0.700; at 61, 65, 90 and 120 min it is 0.00 kWh and 1.000. On joined tanks the pump's own heat is then all booked as fire. The detector's other window is already derived from the interval (`max_sample_hours`, `_external_heat_config`).
   - `accuracy.py:803`, `pairs_interval`, `0.05 <= elapsed_h <= 2.0`. It admits 2 h exactly and refuses 2 h + 1 s. The interval runs from one cycle to the next, and Home Assistant schedules the next refresh after the last one ends, so at 120 min a cycle of more than about a second loses the pair. That scheduling is read from how Home Assistant works, not run here. The block it guards in `coordinator.py` holds the accuracy sample and `_accumulate_energy`.
   Wanted: both in section D with the derived limit, or a reason each is out of scope; a matrix row for joined tanks above 60 min; a failing test each, at the interval plus some seconds; and an enumeration that also finds literal hour limits on an elapsed time.
   Carry: R12-SEAM-learners-sysid-F (item dr-1)

2. **class-open: section C makes the real interval differ from the configured one, and does not trace who reads the configured one.** None of these is gated by a running experiment. At 120 min configured and 30 min in force:
   - `_next_optimization` (`coordinator.py:6027`) publishes the next update 120 min ahead; it comes in 30. This is a new false statement, of the kind D6-s11-10 names.
   - `_record_quiet_comfort_period` (`coordinator.py:10688`) credits the configured interval each cycle, so 4 quiet days per real day at 120 min and 2 at 60.
   - `_predicted_next_room_temp` (`coordinator.py:9959`) stores the plan's temperature 120 min ahead, and the pair closes after 30.
   - `early_cutoff.py:179`, `cycle_end`, is 120 min ahead, so its `min_off` test passes in the last 10 min before a cycle.
   - `_settle_defrost`'s window opens at 0.25 of the configured interval, which is exactly the 30 min cycle.
   - Also to rule on: `heat_curve.write_cap_per_day`, `supply_hold.freeze_span`, `plan_stale_limit_minutes`, and the span close in `heat_energy.observe_cycle`.
   Wanted: one named accessor for the interval in force, owned with `experiment_interval`, and a table of these readers saying for each whether it takes that or the configured one, and why. The live-coordinator C test then also reads the published next update and the quiet-period credit. Section D's limit must say which of the two it takes; the configured one is right there, since the interval before the step was that long.
   Carry: R12-SEAM-learners-sysid-F (item dr-2)

## What the fixer stacks on

All three handoffs the note names are now ancestors of their pull requests' heads, so the fixer stacks on the heads, or on main once they merge:

| pull request | head now | handoff in the note | why |
|---|---|---|---|
| #4843 | `c0d43e053a` | `3fd246fc` | required: arm, resume and persistence in `sysid.py` |
| #4845 | `81a35b0c1a` | `886198c5` | required: `_fold_flow_lift`, `_observe_heat_energy`, `_propagated_slab`; `coordinator.py`, `store.py` and `boost.py` differ between handoff and head |
| #4859 | `1959104b71` | `3209bc88` | required: the heat of a step sample in `sysid.py` |

- Conflicts between these heads: #4843 with #4859 in `sysid.py`, one hunk, the import line; #4845 with #4859 in `tests/features_model.py`; #4843 with #4845 none now. Each merges into main without a conflict.
- With the three stacked, `proto/shape.patch` applies cleanly, and the interval harness and the void matrix print the same as on the note's stack. This closes the note's "not #4845" gap for those two. It does not apply to main alone (`sysid.py`).
- Correct the note's stack line to these heads. Carry: R12-SEAM-learners-sysid-F (item dr-3)

## Findings re-verified, main against spike

| finding | main | spike |
|---|---|---|
| D2-s3-81 | shape 0.2279, scale error up to +0.1098 | 1.0000, 0.0000 |
| D2-s3-82 | +0.2005 | +0.0080 (-0.0369 to +0.0871) |
| D2-s3-83 | all parts survive every sensor change | see the matrix |
| D5-s3-09 | 96 samples accepted after a bad entry; 6 stale kept | 0 and 0 |
| D6-s1-88 | wrong sweep 3, no-sample intervals 1, wrong probe cells 5 | 0, 0, 0 with `proto/cadence_arm.py` |
| D6-s11-10 | 5 false texts | 1, `sweep_unit_minutes`, the residue the note explains |
| lead F | probe commands 05:30-07:00 at 30 min armed 04:00; one 120 min command at 04:00 at 120 min | waits at 30 min |

D2-s3-83's 49 and 2.5 sample counts were not rerun. D2-s3-05, D3-s1-03 and D7-s2-01 stay unbuilt, as the note says.

## Combination matrix

| setup | result |
|---|---|
| gains learning off, two seeds with 0.1 degC noise (null) | scale and profile equal to 12 decimals on main and spike |
| nothing configured (null); no sensor changed (null) | flow bias unchanged |
| supply sensor changed / removed | every part empty, in both |
| buffer changed / removed | `charge_space`, `coupling` empty; the rest kept |
| hot-water sensor changed / removed | `charge_dhw` empty; the rest kept |
| wood top or bottom changed / removed | `coupling` empty; the rest kept |
| store without the stamp, supply changed | kept, as the note says |
| interval 15, 30 | in force unchanged (null) |
| interval 60, 120 | 30 in force; points 1 and 2 are open here |
| joined tanks above 60 min | missing from the note, point 1 |

The void rows went through the coordinator's own save payload and load, removal included, which the note had not run. Two-zone, combi and extra heat were read, not run. No card view changes, so no preview is owed.

## Siblings in flight

`design/r12-nzone-physics-r2` edits `fabric_learning.py` and `sysid.py` and leaves `JointGainsMoments` at house level: no seam is claimed twice, but it follows this group. `design/card-visual-f` lists the 0.05-2 h limit of `pairs_interval` as a known ambiguity: a change under point 1 is told to it. Carry: R12-SEAM-learners-sysid-F (item dr-4)

## Decisions

- `decision: orchestrator` -- section F is an unjudged lead that changes behaviour at the default interval. It reproduces. Recommended: keep it. Carry: R12-SEAM-learners-sysid-F (item dr-5)
- `decision: orchestrator` -- the outdoor-sensor void. It is outside the shape until ruled, which is right. Carry: #4732
- `decision: orchestrator` -- the joint fit is worse on 0.1 degC quantised readings in calm weather. Over three seeds at a 2 K spread the scale error is -0.1435, against +0.0443 on main; at 5 K it is -0.0004 against +0.0023. White noise in calm weather improves from +0.5732 to +0.0297. The note discloses the loss (-0.1074 on its seeds). The gain is larger than the loss, but many room sensors report in steps of 0.1. Recommended: accept, with both rows in the body. Carry: #4750

## Notes for the fixer

- `JOINT_GAINS_MAX_LAG_H` is a flat 2.5 in the spike; take section D's function, so the two cannot part. Carry: R12-SEAM-learners-sysid-F (item dr-6)
- `_SETTLE_FLOOR` is a module constant and `settle_tail` has no interval argument, so D needs a signature change in `boost.py`. Carry: R12-SEAM-learners-sysid-F (item dr-7)
- The spike indents `store.py`'s two new domain rows inconsistently; do not copy it. Carry: dismissed: spike formatting only

No seat token count is reported by this harness.
