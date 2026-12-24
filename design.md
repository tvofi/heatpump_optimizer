# R12-SEAM-learners-sysid-F: architect note (design, revision 1)

Size L, seam learners. Findings re-measured at main `7fb57fa32c`. Shape spiked on the stack below: `proto/shape.patch`, evidence only, never merged.

**Stacked on**: `handoff/r12-merge2-4843` `3fd246fc` (#4843: arm, resume and persistence in `sysid.py`), `handoff/r12-fix-4859-r3` `3209bc88` (#4859: the heat of a step sample) and `handoff/r12-fix-4845` `886198c5` (#4845: `_fold_flow_lift`, `_observe_heat_energy`, `_propagated_slab`). #4843 with #4859 conflicts in one import line of `sysid.py`; #4843 with #4845 only in `tests/features_inputs.py` and `tests/features_model.py`. The spike tree held the first two, not #4845. #4854, #4855, #4858, #4809 and R12-NZONE-SCHEMA change none of the functions below. The fixer starts from the three handoffs, or from main once they merge, and says `stacked on <head>`.

## Owners

`fabric_learning.py` owns the joint fit and the longest usable sample. `sysid.py` owns the experiment's interval, window and texts. `flow_lift.py` owns the flow-bias parts, the entities behind them and their restore. `coordinator.py` only calls; `store.py` only declares the stamp. No concern has two owners.

## Shape

| finding | today at main | change | on the spike |
|---|---|---|---|
| D2-s3-81 | learned/true hourly shape 0.2279, shaped scale error up to +0.1098 | A | 1.0000, scale error 0.0000 |
| D2-s3-82 | scale +0.2005 at 0.1 degC white noise | A | +0.0080 (-0.0369 to +0.0871) |
| D2-s3-83 | 49 samples to within 1 K | B | 2.5 |
| D5-s3-09 | a bad entry before the window is accepted; a refusal keeps 6 stale samples | B | 0 samples in both |
| D6-s1-88 | samples in 16 h at 120 min: 0; sweep cells wrong 3; probe cells wrong 5 | C, D | 7; 0; 0 |
| D6-s11-10 | 5 false texts | C, E | 1, a harness residue (Evidence) |

**A. Joint fit** (`fold_joint_heat_loss_and_gains`, `JointGainsMoments`; signatures unchanged). The moments become decayed sums per hour of day of `(1, dT, w, z, w*dT, w*z)`, where `w` is the dT one interval earlier. UA is the pooled within-hour slope `-S(w,z)/S(w,dT)`: centring per hour removes the time of day that gains and dT share, and the noise in `w` is not in `z`. Each hour's gain is `mean(z) + UA*mean(dT)`; hours never sampled in the dark move with the joint level. `JOINT_GAINS_MIN_SAMPLES`, `JOINT_GAINS_MIN_DT_VAR` (now on `S(w,dT)`), the decay, the clip and `HOUSE_LOSS_ALPHA` stay. The first dark interval after a gap only seeds `w`.

**B. Flow bias.** One table in `flow_lift.py` maps an entity to the parts folded from it: supply -> all (`bias_k`, `samples`, `charge_space`, `charge_dhw`, `coupling`); buffer -> `charge_space`, `coupling`; hot-water tank -> `charge_dhw`; wood top and bottom -> `coupling`. The payload gains one additive key, the stamp of those entity ids, beside `flow_bias`. `_load_t4b_learners` voids the parts whose entity changed or was removed, so a setup load and `_apply_learner_payloads` (undo) share it. No stamp voids nothing and is written at the next save, as `heat_loss_entity_voids` does. Its `store.py` domain carries a `whole=` reason (an unreadable stamp vouches for no sample): without one `tests/finite_boundary.py` refuses the spike. Both `restore` methods call one helper: validate the whole list, then cut; on refusal empty the samples.

**C. Experiment interval.** `experiment_interval(configured, phase)` in `sysid.py`: while an experiment settles, steps or relaxes, updates run every 30 min unless the configured interval divides 30 (10, 15 and 30 are kept); otherwise the configured one. A `sysid.py` function applies it to the coordinator after each `_run_system_identification`, whatever its exit, so an abort, a freeze or a finish restores it. Then `CYCLE_HOURS`, `cheap_night_cycles`, the 30-minute limits in `draw_range.py` and the documented "half an hour each" are true at every interval. `_sweep_level` counts from the first command with a quarter-level tolerance; `round()` gave 30/45/15/45/15 min at 15 min. An armed experiment still waits at the configured interval. The fit also gets 30-min rows on such installs: this moves with the change.

```mermaid
sequenceDiagram
  coordinator->>sysid: _run_system_identification (120 min)
  sysid-->>coordinator: settling, next update in 30 min
  coordinator->>sysid: step, every 30 min
  sysid-->>coordinator: done or aborted, back to 120 min
```

**D. Longest sample.** One function in `fabric_learning.py`: `max(HOUSE_LOSS_MAX_SAMPLE_HOURS, 1.25 * interval)`; nothing changes up to 72 min. Its readers are the four sites of the 1.5 h constant: `_close_fabric_interval`, `_propagated_slab`, `_observe_heat_energy` and `_SETTLE_FLOOR` in `boost.py` (a settle tail must outlast the longest sample). Sibling: `COUPLING_ANCHOR_MAX_H` (1.0) gives no coupling rate at 65 min or more; its limit becomes `max(1.0, 1.25 * interval)`, passed in. The spike's flat 2.5 h there fails the 90-minute check in `tests/features_model.py`; the derived limit keeps it.

**E. Texts.** The finished result states hours and levels from the commands sent. The warm-water reason becomes "the band between the water and the heating ceiling is too narrow for a sweep"; the drift reason says that the settle's own heat loss disagrees with the fit.

**F. Probe window (lead, reproduced; not judged).** With cheap hours 23:00-05:00 and an arm at 04:00, main runs the probe 05:30-07:30 at the default 30 min; armed at 00:00 at 120 min it runs 04:00-06:00. The hour and price are read only at the start. The sweep's start gate then covers the probe too (two cheap cycles after the settle), and `_begin_bounded` caps its length by the cheap cycles left. On the spike at 30 min: armed 02:00 it runs 03:30-05:00, armed 04:00 it waits.

**Kept**: the joint level (flat 0.6 kW reads 0.600, scale error 0), legacy folds before the joint gate, no store version bump, sweep levels, bounds and reasons at 30 min.

## Alternatives that lost

- The interval's residual folded into its own hour: shape 0.8590, scale bias stays +0.0456 (judge).
- Per-hour centring without the lag: noise bias +0.2225 (measured). Wider clip or the per-hour pair: refused by the judge's figures.
- Experiments counted in the configured interval: at 120 min a sweep needs two levels after a two-cycle settle, 8 h in a 6 h window, and a probe's two cycles exceed its 2 h; `draw_range.py` also ends a run at 30 min. Both experiments would be refused there.
- Dropping all of `flow_bias` on any change: a new wood sensor would discard supply evidence it never touched.

## Siblings and D12 matrix

Enumerate at the fixer's base with `git grep -nE 'MAX_(SAMPLE_)?H(OURS)?\b|SEGMENT_MAX_MIN|PAIR_GAP_MIN' -- custom_components` and `git grep -nE '_flow_bias|CYCLE_HOURS|update_interval' -- custom_components`. Out of scope: DHW (6 h) and buffer cooling (3 h) limits admit 120 min; `PAIR_GAP_MIN` equals 120 and admits it.

| setup | behaviour |
|---|---|
| gains learning off (default) | A never runs: scale and profile identical (null control) |
| two-zone | A reads the upper zone through `house_loss_terms`, unchanged |
| no supply sensor, never had one | B: empty parts, priors 0, payload differs by the stamp only |
| supply sensor changed / removed | B: all parts void; removed prices 0.0, not 14.0 K for ever (judge's figure; not run on the spike) |
| buffer / hot-water / wood sensor changed | B: its own parts void, `bias_k` kept |
| separate tank, combi, no hot water | B: `charge_dhw` follows the hot-water sensor only |
| extra heat, mixing valve | no path touched; `coupling` still stops while external heat runs |
| interval 10, 15, 30 | C, D: interval and limits identical (null); 15 min gets even levels |
| interval 20, 25, 35-120 | C: 30 min while an experiment runs, configured after |
| no flow set-point or power meter | no probe or sweep, as today |

## Evidence the fixer builds

Failing test first, each red at the base: A `tests/features_model.py` (the #4668 check must put the noise in dT too), B the same file and `tests/finite_boundary.py`, C, E and F `tests/features_actuation.py`, D `tests/features_model.py`. One C test drives a live coordinator at 120 min through settle, step, finish, abort and freeze and reads `update_interval` after each; the spike did not drive this.

Finder harnesses at both ends: `m5_joint_gains.py` (default; `--seeds --only w0.1`) and `m5_cells.py` at `79c95552`; `findings2.py` at `12b16f09`; `f_false_rows.py sysid` at `1d903ae031`. `findings2.py` reads the interval once at setup, so on the spike unaided it prints sweep 2 and probe 5; `proto/cadence_arm.py` gives it C's interval and prints 0 and 0. `f_false_rows.py` keeps `sweep_unit_minutes`: it expects 60-minute commands, which C removes. Also `proto/noise_mix.py` (shape with noise: scale +0.2683 at main, +0.0091) and `proto/leads.py`.

Mutation targets: the per-hour centring, the lag, each table row of B, the refusal's emptying, the 30-divides test, the tolerance in `_sweep_level`, the 1.25 factor, both probe gates. No golden or claim is expected to move (gains learning is off by default); if one does, stop and explain it. Existing checks that move: those quoting the warm-water text or calling `_sweep_start_refusal`.

**Budgets**: the spike breaches `class_excess_loc`, `coordinator_attrs`, `functions_cc_over_15`, `max_class_loc` and `module_excess_loc`. Pay by moving the flow-bias restore and stamp out of the coordinator into `flow_lift.py`, applying the interval from `sysid.py`, and splitting the fold into accumulate and solve. Ask for no raise.

**Text in the same pull request**: `docs/how-it-works.md` (internal-gains row "Ridge-tethered", probe window, the quoted sweep reason, the reset-on-sensor-change rule extended to the charging offset, the interval during experiments), the *Recalculate every* rows of `docs/configuration.md`. The README's "half an hour each" becomes true and stays. From the text rule's list, name in the body only those whose sentence the diff changes; #4526 and D5-s4-14 are the likely ones.

## Limits, carries and decisions

- In calm weather (2 K spread) the new fit is worse on 0.1 degC quantised readings: -0.1074 against +0.0235 at main; at the 5 K spread it is +0.0147 against +0.0189, and white noise in calm weather goes from +0.5797 to -0.0786. The fixer reports both rows. Carry: #4750
- The moments are not stored, so a restart returns to the per-hour fold until 192 samples. Carry: #4750
- **decision: orchestrator**: the outdoor-sensor lead reproduces (scale 1.3 and 400 samples kept after the change), but no judged finding names it and the documentation promises no reset. Recommended: add it, one more entity voiding both heat-loss learners. Not in the shape until ruled. Carry: #4732
- **decision: orchestrator**: F is an unjudged lead that reproduces. It is in the shape because the brief routes it here; drop F alone if it must be judged first.
- Lead (7), sweep levels skipped at 60 and 120 min, reproduces and is the same defect as D6-s1-88: closed by C.
- D2-s3-05, D3-s1-03 and D7-s2-01 have no readable text on origin: unbuilt, open carries of round 12, to be named so in the body.
- The class id N-fixed-cycle-length is not in `dev/audit/config/bugclasses.json`. Carry: R12-CLASS-CLOSE-PRODUCT
- Hot files, in order after #4843, #4845 and #4859: `sysid.py`, `fabric_learning.py`, `flow_lift.py`, `coordinator.py`, `store.py`, `boost.py`. #4732 and #4750 close after this group, in R12-CLASS-CLOSE-PRODUCT. No restoring-job grader changes, so there is no p1/p2 split.
