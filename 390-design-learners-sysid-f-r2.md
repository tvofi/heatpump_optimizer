Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a designer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/designer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. PRODUCTION group R12-SEAM-learners-sysid-F (size L).
Design only: the architect note on the branch design/learners-sysid-f, never production code; design review reads it at your head before any fixer starts. Name in it which open work the fixer will stack on.
Start from origin/main, EXCEPT where your files overlap an open pull request or a job in flight in the same functions: then stack on that handoff, not on main, and say `stacked on <head>` in the body. Carry the D12 combination matrix (the supported setups, with a null control). Merge main only at a real conflict. Re-verify every finding at your base first; one that no longer reproduces is reported with the number, not fixed. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Instrument freeze: no new tooling. Post DONE and end.

Jobs in flight that touch the same areas: coord-stack-r12 (coordinator.py; handoffs r12-fix-4855-m1, r12-fix-4854-rebuild3, r12-merge3-4809, merge order in that sequence); fix-config-validation (config_flow.py, strings, translations; handoff r12-fix-config-validation); R12-NZONE-SCHEMA (option keys and schema; handoff r12-fix-nzone-schema).

Open pull requests touching your files:
- #4880 (fix/r12-seam-climate-state): coordinator.py
- #4879 (fix/r12-seam-plan-breach-surface): coordinator.py
- #4859 (fix/r12-seam-plant-laws): coordinator.py, sysid.py
- #4858 (fix/r12-seam-structure-counters-r2): coordinator.py
- #4855 (fix/r12-seam-inputs-freshness): coordinator.py
- #4854 (fix/r12-seam-actuation-release): coordinator.py, sysid.py
- #4845 (fix/r12-seam-learners-dhw): coordinator.py
- #4843 (fix/r12-seam-learners-admission): coordinator.py, sysid.py
- #4809 (fix/r12-seam-money-tariff): coordinator.py

## Roster brief
R12-SEAM-learners-sysid-F (plan/r12 revision 11). Seam: learners. Findings: D2-s3-05, D3-s1-03, D7-s2-01 (round-12 register, cited by id). Shape: see the group's architect_note and dev/audit/rounds/round12/plan/PLAN.md at 7f2d990df5 revision 11. Files the fix is expected to touch: custom_components/heatpump_optimizer/sysid.py, custom_components/heatpump_optimizer/fabric_learning.py. Re-measure every figure at your merge base. Finding text (revision 14): the round-12 claim, evidence and harness of D2-s3-05, D3-s1-03, D7-s2-01 are not on origin, which holds only id, class, severity and verdict. The round-11 files on main under the same ids (D2-s3-05, D7-s2-01) are different findings: never build from them. An id without readable text stays an open carry of round 12: name it as unbuilt in the body, and do not guess it, close it or call it dismissed. Late D5 and D6 findings, placed by the plan move of 2026-12-23: D6-s11-10 (low, I5): At an optimization interval above 30 minutes the sweep and probe texts state level minutes, level count and hours that differ from the commands sent, and two reason texts name a cause that is absent. Harness at 1d903ae031; verdict handoff/audit-r12-judge-d5d6-late-b e141f933. Failing test first for each; the text goes with the behaviour in the same pull request. Judged catch-up findings (handoff/audit-r12-judge-catchup-d2-m5 c2fb3ba7, finder handoff/audit-r12-catchup-d2-m5 79c95552; harnesses in both). D2-s3-81 (medium): the pooled heat-loss fit learns an hourly shape of the internal gains at 0.2279 of the true one. Repairing the profile does not repair the scale: its error stays at +0.0456, because the fit has no hour term while gains and dT both follow the time of day. Keep the joint level. D2-s3-82 (medium): outdoor noise of 0.1 degC raises the scale by 0.2005 (-0.0125 with the true dT); a wider or removed clip and the per-hour pair are both no fix. D2-s3-83 (medium): the supply offset survives a change of its sensor, 49 charging samples until it is within 1 K (2.5 when voided), and for ever when the sensor is removed. Void it as heat_loss_entity_voids does, for the buffer sensor, the space offset and bias_k too. The first two are members of #4750 and the third of #4732, which R12-CLASS-CLOSE-PRODUCT closes after this group. D6-s1-88 (medium, N-fixed-cycle-length; handoff/audit-r12-judge-catchup-d6-m2 e0e04b40): no house sample is taken at an interval of 95 minutes or more (7 at 90), the power sweep keeps 5 levels at 30 min, 3 at 60 and 1 at 120, and the probe length is wrong in 5 cells. The control at 30 min gives 31 samples in 16 h. The texts in docs/how-it-works.md and docs/configuration.md are written with it. D5-s3-09 (low, P1), from R12-SEAM-store, whose #4897 does not name it: ChargeOffset.restore and CouplingShare.restore in flow_lift.py cut the sample list to the window before they validate it, and keep stale samples on a refusal (dev/audit/rounds/round12/plan/PLAN.md at 7f2d990df5 revision 12, B4). It is here because D2-s3-83 changes the same restore. Failing test first for each. This group is L.

## Carries
- Unjudged leads of handoff/audit-r12-judge-d5d6-late-c 118d903a (JUDGE.json `leads`, numbered by position): (7) sysid.py:121 _sweep_level / CYCLE_HOURS: A power-response sweep on an install with a 60 or 120 min interval skips levels, including the lowest ones, so the power map it was run for stays unfilled. Reproduce each first; one that does not reproduce is closed with the number, and none is a defect until then.
- Text rule (owner, 2026-12-23; ADR-R12-049): when this diff changes what a sentence of these findings describes, write the sentence to the new behaviour in this same pull request and name the finding in the body. The finding stays with its text group, which corrects what is left. A finding here only shares a file with this group until your diff says more: D5-s4-05, D5-s4-14, D5-s4-20, #4519, #4372, #4526, #4387, #4389. Table: dev/audit/rounds/round12/plan/TEXT-PLACEMENT.md at 7f2d990df5.
- Unjudged lead: (handoff/audit-r12-judge-catchup-d6-m2 e0e04b40) sysid.py: at a 120 min interval the ceiling probe ran 04:00-06:00, past its 23:00-05:00 window; the seam of D6-s1-88. Reproduce it first; one that does not reproduce is closed with the number, and it is no defect until then.
- Unjudged lead: (handoff/audit-r12-catchup-d2-m5 79c95552) coordinator.py `_async_load_thermal_learning`: the heat-loss scale is kept after the outdoor sensor changes; the documentation promises a reset for the indoor and lower-floor sensors only. Reproduce it first; one that does not reproduce is closed with the number, and it is no defect until then.


## Revision 2 (first revise; a third one means a re-cut).
Your predecessor's note is at 34d9d4cb on the branch design/learners-sysid-f. Answer EVERY point of the verdict below, the carries included, and give it back as a new commit on the same branch. The design review follows the turn it lands.

## The verdict, in full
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



LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-learners-sysid-f-r2`