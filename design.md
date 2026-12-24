# R12-SEAM-learners-sysid-F: architect note (design, revision 3)

Size L, seam learners. Answers `Design review: revise 34d9d4cb`: point 1 in D, point 2 in C, the stack below, dr-4 to dr-7 at the end. Revision 3 answers `Design review: revise 63737f26`, item dr2-1, in D, the searches, the matrix and the evidence; nothing else moved. New since revision 1: the texts of D2-s3-05, D3-s1-03 and D7-s2-01 are on origin (`design-input/r12-finding-texts` `f6b271e88e`), so they are designed here (A, G, H). Shape spiked: `proto/shape.patch`, evidence only, never merged.

**Stacked on** the pull requests' heads, on main `9f4fa043ef`: #4843 `c0d43e053a` (arm, resume, persistence), #4845 `81a35b0c1a` (`_fold_flow_lift`, `_observe_heat_energy`, `_propagated_slab`) and #4859 `1959104b71` (the heat of a step sample). Main and the first two merge clean; #4859 then conflicts in one import line of `sysid.py` and one hunk of `tests/features_model.py` (keep both sides). The fixer starts from these heads, or from main once they merge, and says `stacked on <head>`. #4854, #4855, #4858, #4809, #4879, #4880 and R12-NZONE-SCHEMA were not merged into the spike.

## Owners

`fabric_learning.py` owns the joint fit and the longest usable sample. `sysid.py` owns the experiment's interval, window, texts and adoption. `flow_lift.py` owns the flow-bias parts, the entities behind them and their restore. `coordinator.py` only calls; `store.py` only declares the stamp. No concern has two owners.

## Shape

| finding | on the stack | change | on the spike |
|---|---|---|---|
| D2-s3-81 | learned/true hourly shape 0.2279 | A | 1.0000 |
| D2-s3-82 | scale +0.2005 at 0.1 degC room noise | A | +0.0080 (-0.0369 to +0.0871) |
| D2-s3-05 | scale -0.1797 at 1 K outdoor noise, -0.4707 at 2 K, 0 without | A | +0.0085, +0.0263, 0 |
| D2-s3-83 | 49 samples to within 1 K | B | 2.5 |
| D5-s3-09 | bad entry before the window accepted; a refusal keeps 6 stale samples | B | 0 samples in both |
| D6-s1-88 | no-sample intervals 1; sweep 3; probe cells 5 | C, D | 0; 0; 0 |
| D6-s11-10 | 5 false texts | C, E | 1, a harness residue (Evidence) |
| D7-s2-01 | 10 of 78 stress nights adopt a fit over 10 % wrong; 1 applies over 10 % after the blend | G | 10; 0 |
| D3-s1-03 | the half-width figures reproduce (1.5595, 1.3541); "tests still green" holds for a halved prior, not a doubled one | H | tests only |

**A. Joint fit** (`fold_joint_heat_loss_and_gains`, `JointGainsMoments`; signatures unchanged). The moments become decayed sums per hour of day of `(1, dT, w, z, w*dT, w*z)`, `w` being the dT one interval earlier. UA is the pooled within-hour slope `-S(w,z)/S(w,dT)`: centring per hour removes the time of day that gains and dT share, and the noise in `w` is not in `z`. Each hour's gain is `mean(z) + UA*mean(dT)`; hours never sampled in the dark move with the joint level. The sample and variance gates (now on `S(w,dT)`), the decay, the clip and `HOUSE_LOSS_ALPHA` stay. After a gap longer than D's function of this sample's own length, the first interval only seeds `w` (dr-6: the flat 2.5 h is gone). Where dT moves only with the hour of day the fit has no evidence and the legacy fold stays in charge.

**B. Flow bias.** One table in `flow_lift.py` maps an entity to the parts folded from it: supply -> all (`bias_k`, `samples`, `charge_space`, `charge_dhw`, `coupling`); buffer -> `charge_space`, `coupling`; hot-water tank -> `charge_dhw`; wood top and bottom -> `coupling`. The payload gains one additive key, the stamp of those entity ids, beside `flow_bias`. `_load_t4b_learners` voids the parts whose entity changed or was removed, so a setup load and `_apply_learner_payloads` (undo) share it. No stamp voids nothing and is written at the next save, as `heat_loss_entity_voids` does. Its `store.py` domain carries a `whole=` reason: without one `tests/finite_boundary.py` refuses the spike. Both `restore` methods call one helper: validate the whole list, then cut; on refusal empty the samples.

**C. Experiment interval.** While an experiment settles, steps or relaxes, updates run at the longest of 10, 15 and 30 min that is not above the configured interval (20 and 25 -> 15; 35 to 120 -> 30; 10, 15, 30 kept). So the interval in force never exceeds the configured one, and `CYCLE_HOURS`, `cheap_night_cycles`, `draw_range.py`'s 30 minutes and the documented "half an hour each" hold at every interval. The one accessor is a method of `SystemIdentification`, the interval in force for a configured one, read from the phase; nothing is stored. The coordinator sets `update_interval` from it after each `_run_system_identification`, whatever its exit. `_sweep_level` counts from the first command with a quarter-level tolerance. An armed experiment still waits at the configured interval.

Rule: *when is the next cycle* takes the interval in force; *how long may a gap still be one cycle* takes the configured one, its upper bound.

| reader | takes | why |
|---|---|---|
| `_next_optimization` | in force | it publishes the next cycle |
| `_record_quiet_comfort_period` | in force | the credits then sum to the elapsed time |
| `early_cutoff.arm`, `cycle_end` | in force, passed in | `min_off` asks how long until the next cycle writes |
| `_predicted_next_room_temp` | in force; files no temperature while the two differ | `heat_loss_refit` gives every pair one configured length, so a 30 min pair in a 120 min log would count four times too long |
| `_settle_defrost` | lower bound in force, upper configured | the window that closes at the start ran the configured length. The last window of an experiment may be refused: one lost sample |
| `heat_energy.observe_cycle` span close | configured | the next gap may be the long one; closing late loses the span |
| D's limit; `_external_heat_config`; `score_lead_predictions` | configured | upper bounds on a gap; a promise is scored once, at the first cycle past it |
| `supply_hold.freeze_span` (and `frost_hold.py`) | configured | two of them always cover the open cycle: fail-closed |
| `heat_curve.write_cap_per_day` | configured | at 120 min the cap is 24 a day; a 5 h experiment night publishes at most 20 |
| `plan_stale_limit_minutes`, `_handover_interval_minutes`, `InputReturnWatch`, `restart_advice` | configured | three missed cycles; set at setup, before a phase exists; a request spacing; the log's pair length |
| `room_source.observe_cycle` | configured | only the first cycle's default; later ones use the elapsed time |

```mermaid
sequenceDiagram
  coordinator->>sysid: _run_system_identification (120 min)
  sysid-->>coordinator: settling, in force 30 min
  coordinator->>coordinator: next update, cut-off end, quiet credit: 30
  coordinator->>sysid: step, every 30 min
  sysid-->>coordinator: done, aborted or frozen, in force 120 min
```

**D. Longest sample.** One function in `fabric_learning.py`: `max(floor, 1.25 * configured interval)`, floor `HOUSE_LOSS_MAX_SAMPLE_HOURS`. It replaces every fixed limit on a cycle's length:

| site | today | then |
|---|---|---|
| `_close_fabric_interval`, `_propagated_slab`, `_observe_heat_energy` (its bounds; `HOUSE_LOSS_SAMPLE_BOUNDS_H` goes) | 1.5 h | floor 1.5 h |
| `boost.settle_tail` | 1.5 h | takes the floor as an argument, default 1.5 h (dr-7). `BoostState` holds it, unpersisted; the coordinator sets it from its config |
| `accuracy.pairs_interval`, and through it `_settlement_span` | 2.0 h | floor 2.0 h; the interval is a trailing argument, default 30 min |
| `flow_lift.COUPLING_ANCHOR_MAX_H` | 1.0 h | floor 1.0 h, passed in |
| `_outage_reading` (`OUTAGE_GAP_MINUTES`; `_detect_outage` runs at every setup, a reload included) | 90 min | floor 90 min, so nothing moves up to 72 min; 112.5 min at 90, 150 min at 120. The limit is a trailing argument, default the constant; `_detect_outage` passes it from its config |
| `external_heat.account_provenance` | 1.0 h | the detector's own `max_sample_hours`, already derived (1.5 x interval, floor 1 h) |

With each cycle 5 s over its interval, joined tanks for 12 h: at 60, 90 and 120 min the pump-origin heat is 0.00 kWh and the fire share 1.000 on the stack, 6.0 kWh and 0.700 on the spike; at 120 min the pair is lost and then kept. At 60 min the fault is there too: the review's 6.00 kWh is for exactly 60 min. Null: 10 and 30 min equal; a 2 min re-run and a 4 h gap still refused.

The outage gap, `proto/outage_gap.py`, a stored heartbeat loaded by a real coordinator with recovery on: at 120 min a save 115 or 125 min old opens the 2 h window on the stack and not on the spike; at 90 min the same for 95 min. Null: 30, 60 and 72 min equal (90 min old none, 91 an outage); 240 min old is an outage at every interval; recovery off reads none. Two costs. A real cut that leaves the save 90 to 150 min old at 120 min no longer reads as one: it cannot be told from a normal cycle. And the limit takes the interval configured now: lowered from 120 to 30 with the save 115 min old, the one reload still opens the window, as today. Accepted: once per change, and closing it needs the old interval stored.

**E. Texts.** The finished result states hours and levels from the commands sent. The warm-water reason becomes "the band between the water and the heating ceiling is too narrow for a sweep"; the drift reason says that the settle's own heat loss disagrees with the fit.

**F. Probe window** (lead, reproduced; not judged). The sweep's start gate covers the probe too (two cheap cycles after the settle), and `_begin_bounded` caps its length by the cheap cycles left. Cheap hours 23:00-05:00 at 30 min: armed 04:00 the stack commands 05:30-07:00, the spike waits; armed 02:00 it commands 03:30-04:30, not to 05:00.

**G. Adoption** (D7-s2-01, subject to its decision). `adoption_decision` caps the blend weight at 0.5 when the night's heat was not metered (the fit's per-sample measured flags, carried on `SysIdResult`). The gate itself stays. A COP told wrong is invisible in one night and enters UA one to one.

**H. Prior pins** (D3-s1-03, narrowed). With either prior doubled, `tests/features.py` on the stack fails one check it passes at the shipped values: the 6 of 8 derived presets that must stay live. Halved, nothing catches it: that count stays 6, the R9-P5 sweep still adopts 41 of 96 nights with none over 10 % wrong, scaled errors or literal ones, and the #4564 check asks only for an order. So one pin in `tests/features_model.py`, beside that check: the told half-width of its night against literals, 0.0266 unmetered and 0.0192 metered, within 5 %. The COP prior halved or doubled moves the first 0.8014 or 1.5595 times and the second not at all (control); the outdoor prior moves them 0.8907 and 0.7778, or 1.3541 and 1.6105.

**Kept**: the joint level, legacy folds before the joint gate, no store version bump, sweep levels, bounds and reasons at 30 min.

## Alternatives that lost

- The interval's residual folded into its own hour: scale bias stays +0.0456 (judge). Per-hour centring without the lag: +0.2225. Wider clip or the per-hour pair: refused by the judge's figures.
- Experiments counted in the configured interval: at 120 min a sweep needs 8 h of a 6 h window, and `draw_range.py` ends a run at 30 min.
- 30 min in force at 20 and 25 configured (revision 1): the interval in force then exceeds the configured one, and every upper bound above needs the larger of two.
- Dropping all of `flow_bias` on any change: a new wood sensor would discard supply evidence it never touched.
- G by a wider `COP_PRIOR_LOG_SD`: at 0.02, 8 of 78 nights still adopt over 10 % wrong, and `dev/audit/harnesses/sysid_told_keep.py` keeps 4 of 8 derived presets, not 6; at 0.05 no wrong night adopts and none of the 6 truly told ones either.

## Siblings and D12 matrix

Enumerate at the fixer's base with these three. The second finds a literal limit on an elapsed time or a gap, compared or as a `min` cap; the third a named one:

- `git grep -nE 'optimization_interval|update_interval|CYCLE_HOURS|_flow_bias' -- custom_components`
- `git grep -nE '(dt(_h)?|elapsed(_h)?|spacing|gap(_min(utes)?)?) *<=? *[0-9]|(dt(_h)?|elapsed(_h)?|spacing|gap(_min(utes)?)?) *> *[0-9]|min\((dt|elapsed|spacing|gap)[a-z_]*, *[0-9]' -- custom_components`
- `git grep -nE 'MAX_(SAMPLE_)?H(OURS)?\b|SEGMENT_MAX_MIN|PAIR_GAP_MIN|_GAP_MINUTES' -- custom_components`

Out of scope, each with its reason: `legionella.py:328` (`min(gap_min, 90.0)`) caps the credit of one gap towards a 20 min hold (`DHW_LEGIONELLA_HOLD_MINUTES`), so a longer cap changes no completion; the snow store's 6 h `min` cap admits 2.5 h; the two 2.0 h limits in `sysid.py` see experiment samples only, at most 30 min apart under C; `_on_power_event`'s 0.25 h is the spacing of meter events, not cycles; `dhw_learning.py`'s charge-settle limits count from a charge's end, not over one cycle; the DHW (6 h) and buffer cooling (3 h) limits admit 2.5 h; `PAIR_GAP_MIN` (120) compares rows floored to a 30 min grid, so only a cycle that slips a whole slot is refused.

| setup | behaviour |
|---|---|
| gains learning off (default) | A never runs: scale and profile identical (null) |
| two-zone | A reads the upper zone through `house_loss_terms`, unchanged |
| no supply sensor, never had one | B: parts empty, priors 0, payload differs by the stamp only (null) |
| supply sensor changed / removed | B: all parts void |
| buffer / hot-water / wood sensor changed or removed | B: its own parts void, `bias_k` kept |
| joined tanks (wood coupled), 10, 30 min | D: pump-origin heat and fire share equal (null) |
| joined tanks, 60 to 120 min | D: the pump's own heat is no longer booked as fire |
| separate tanks, no wood tank | D: provenance returns 0 and 1.000 as today |
| separate hot-water tank, combi, no hot water | B: `charge_dhw` follows the hot-water sensor only |
| extra heat, mixing valve | no path touched; `coupling` still stops while external heat runs |
| interval 10, 15, 30 | C, D: interval, readers and limits identical (null); 15 min gets even levels |
| outage recovery off (default) | D: no window at any gap (null) |
| outage recovery on, up to 72 min | D: an outage from 90 min, identical (null) |
| outage recovery on, above 72 min | D: an outage only past 1.25 intervals (150 min at 120); a reload or a restart inside one cycle opens no window |
| interval 20, 25, 35 to 120 | C: 15 or 30 min while an experiment runs, configured after |
| heat metered / not metered | G: weight unchanged / at most 0.5 |
| no flow set-point or power meter | no probe or sweep, as today |

## Evidence the fixer builds

Failing test first, each red at the base: A `tests/features_model.py` (the #4668 check must put the noise in dT too), B there and `tests/finite_boundary.py`, C, E, F `tests/features_actuation.py`, D `tests/features_inputs.py` (provenance) and `tests/features_model.py`, each at the interval plus 5 s, G and H `tests/features_model.py`.

The outage test goes in `tests/features.py`, beside the #22 checks, through their `_outage_coord` with recovery on and `optimization_interval` 120 and a 115 min old save: no recovery window and no hot-water queue, red at the base. Its nulls, green at both ends: 30 min with the same 115 min old save and 120 min with a 240 min old save open both; 30 min with a 35 min old save opens neither. On the spike the existing #22 checks, `tests/dst_checks.py` and the 90 min pin in `tests/guard_pins.py` stay green. The mutation ledger's `killed_by` records that quote the two edited lines of `_outage_reading` and `_detect_outage` are recorded again.

The C test drives a live coordinator at 120 min, as `proto/live_interval.py` does, through settle, step, finish, abort and freeze. Each cycle it compares `update_interval` with the published next update, `cycle_end` and the quiet credit. Revision 1's spike: 30 mismatches, 2.15 days credited per day. This one: 0 and 1.00 for finish, abort and freeze at 120, and 0 and 0.99 to 1.00 for a finish at 20, 30 and 60.

Finder harnesses at both ends: `m5_joint_gains.py` (default; `--seeds --only w0.1`) and `m5_cells.py` at `79c95552` (after its RESULT lines it stops at both ends: `at_running_floor` gained an argument); `findings2.py` at `12b16f09`; `f_false_rows.py sysid` at `1d903ae031`. `findings2.py` reads the interval once at setup, so unaided it prints sweep 2 and probe 5 on the spike; `proto/cadence_arm.py` gives it C's interval. `f_false_rows.py` keeps `sweep_unit_minutes`: it expects 60-minute commands, which C removes. The harnesses of D2-s3-05, D3-s1-03 and D7-s2-01 are not on origin: `proto/outdoor_noise.py`, `proto/prior_pins.py` (with `proto/prior_sweep.py`) and `proto/stress_nights.py` rebuild them from the metric. The first two land on the finder's figures; the third's axes are this note's, so it counts 10 where the finder counts 9 (21, not 30, at the 50 % limit). Also `proto/limits.py`, `proto/outage_gap.py`, `proto/leads.py`, `proto/noise_mix.py`.

Mutation targets: the per-hour centring, the lag, each table row of B, the refusal's emptying, C's divisor choice and each in-force row, the 1.25 factor and each floor, the limit `_detect_outage` passes, the tolerance in `_sweep_level`, both probe gates, G's cap, both priors.

Existing checks that move, from the spike: `tests/features_actuation.py`, four that quote the warm-water text, one that calls `_sweep_level` without a first command, and one that pins "a probe starts at 03:00 on a night too short for a sweep", which F reverses; two next-room pins in `tests/guard_pins.py`, whose seat needs an experiment. `tests/features_model.py`, `tests/features_inputs.py`, `tests/features_surface.py` and `tests/features_dhw.py` stay green; `tests/features.py` and the goldens were not run on the spike. No golden or claim is expected to move; if one does, stop and explain it. G is not in the spike: its figures cap the recorded weights.

**Budgets**: `tests/structure.py` refuses the spike on `class_excess_loc`, `coordinator_attrs`, `coordinator_private_reach`, `functions_cc_over_15`, `max_class_loc`, `module_excess_loc` and `unloaded_package_imports`. Pay by moving the flow-bias restore and stamp into `flow_lift.py`, splitting the fold into accumulate and solve, setting the boost floor from the coordinator and importing at module level. Ask for no raise.

**Text in the same pull request**: `docs/how-it-works.md` (internal-gains row "Ridge-tethered", probe window, the quoted sweep reason, the reset-on-sensor-change rule extended to the charging offset, the interval during experiments; after "A gap of more than 90 minutes", which `tests/doc_claims.py` pins, that a longer interval raises it to 1.25 intervals), the *Recalculate every* rows of `docs/configuration.md`. The README's "half an hour each" becomes true and stays. From the text rule's list, name in the body only those whose sentence the diff changes; #4526 and D5-s4-14 are the likely ones.

## Decisions, carries, limits

- **decision: orchestrator** (dr-5): F is an unjudged lead that changes behaviour at the default interval and reverses the pinned check above. The review recommends keeping it; so does this note. Drop F alone if refused. Carry: R12-SEAM-learners-sysid-F (item dr-5)
- **decision: orchestrator**: G. Recommended: the cap. It leaves the finder's count at 10 and bounds what is applied (worst 0.107 to 0.085). The alternative that brings the count to 0 refuses every unmetered night, the feature for a house without a heat meter. Carry: #4752
- **decision: orchestrator**: the outdoor-sensor lead reproduces (scale 1.3 and 400 samples kept after the change), but no judged finding names it and the documentation promises no reset. Recommended: add it. Not in the shape until ruled. Carry: #4732
- **decision: orchestrator**: 0.1 degC quantised readings in calm weather (2 K spread) read worse: -0.1074 against +0.0235 on this note's seeds, -0.1435 against +0.0443 on the review's; calm white noise improves from +0.5797 to -0.0786. Recommended: accept, both rows in the body. Carry: #4750
- The moments are not stored, so a restart returns to the per-hour fold until 192 samples. Carry: #4750
- `design/card-visual-f` lists the 0.05 to 2 h limit of `pairs_interval` as a known ambiguity: from D on, the upper end is `max(2 h, 1.25 * interval)`. `design/r12-nzone-physics-r2` keeps `JointGainsMoments` at house level and follows this group. Carry: R12-SEAM-card-visual-F (item dr-4)
- D3-s1-03's doubled case no longer reproduces: the body reports it so, with H's figures.
- Lead (7), sweep levels skipped at 60 and 120 min, is D6-s1-88's defect: closed by C.
- The class id N-fixed-cycle-length is not in `dev/audit/config/bugclasses.json`. Carry: R12-CLASS-CLOSE-PRODUCT
- Hot files, in order after #4843, #4845 and #4859: `sysid.py`, `fabric_learning.py`, `flow_lift.py`, `coordinator.py`, `store.py`, `boost.py`, `accuracy.py`, `external_heat.py`, `early_cutoff.py`. #4732, #4750 and #4752 close after this group. No restoring-job grader changes, so there is no p1/p2 split.
