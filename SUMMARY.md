STATUS: FINAL
# D14 slice k2 (seat s2) -- R12 pre-intake finder

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktrees). Seat s2 = scopes.json D14 `seats` index 1 (1 mod 3 = k-1 = 1).
Cells (`python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9 --seat D14-s2`):
M1+M5 over open,prototype-only,detector,barriered; M2+M3+M4 over detector,barriered.

## Coverage
| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M1 | `for s in open prototype-only detector barriered; do python3 tools/audit/enumerate.py d14-classes --status $s; done` | 86 | 86 | none |
| M2,M3,M4 | `for s in detector barriered; do python3 tools/audit/enumerate.py d14-classes --status $s; done` | 41 | 41 | none at class level; per-class sub-gaps below |
| M5 | as M1, barriered and detector classes carry a barrier/detector | 41 with a barrier or detector (45 open/prototype-only classes have none to cost) | 41 | none |

M1 method: `python3 dev/audit/rounds/round12/D14/k2/m1_ledger.py` plus a consistency script over every axis class (total = len(instances), sum(per_round), max_per_round, rounds vs per_round keys, instance round prefixes, status vs detector/barrier fields, every tests/tools/dev path in detector/barrier exists): 83 of 86 consistent, 3 inconsistent (finding D14-k2-1).
M2-M5: five parallel sub-seats (A: P1 N-future-instant N-no-expiry N-staleness N-restart N-unload-return; B: P2 P3 P5 P6 N-confounded-learner N-shared-config; C: P4 P7 P9 P11 N-solve-recompute N-unmetered-reference N-log-flood; D: I1-I5 N-structure-blind N-silent-zero N-move-stale-path N-vocabulary-drift R9-ROW-STALE; E: the 12 governance/selftest/relay classes). Every class's barrier/detector passed at baseline, and 40 of 41 were shown firing on a planted one-line re-introduction. N-log-flood's M3 plant was run on the barrier function on its own plus the script's own planted self-test, not the whole tests/entities.py, for time.

## Findings: 25 (high 1, medium 5, low 19)
Medium or higher: B1 P5 sysid adoption not priced by told COP/outdoor reading (high); A1 N-future-instant epoch-number instants escape the lead bound; C2 P4 certificate never runs DHW-enabled cells (2 of 5 over the 0.1 % bar); C3 N-unmetered-reference scenario meter floor reads the primary lines; D2 I1 no mutation operator for except handlers (229/269 handlers carry no mutant); E1 N-provisional-gate-red-read-final record_row automerge guard reads a provisional gate red as final.
DX0 (security/privacy) items: 0.

## Leads (not findings)
- check_scopes.py at the baseline exits 1: five D5/D6 seats are over ledger.max_units 4500 (a Prepare at this baseline would refuse D5/D6). The self-test stays green.
- relay_handoff_lag.py over the last 14 days of local refs: late=9 candidates (a committer-date proxy, not verified).
- The ledger's commands: I2's `closure.py check` needs `--in-dir`; I4's bare `node agreement.mjs` needs `--py-json`, and the working form is `python3 -I tools/policy/agreement_py.py --run`.
- The `ha-card .chip` CSS rule selects no element the card renders. The P11 stub returns None for an unpadded ISO string that real HA parses (no production misuse).
- The what-if path accepts wood_price_sek_m3=inf, and live spot prices have no plausibility window (no consequence measured).

## Gate cost
Every wall time is provisional: the box was shared, load1 1-25. Each barrier is a section of a whole script. Whole-script walls: entities.py 2759-3152 s, features.py 2669-2737 s, finite_boundary.py 207 s, optimality.py 727 s, dst_checks.py 215 s, browser lane 907 s, doc_claims.py 719 s, field_coverage.mjs 788 s, arch_score_head.py 226 s, structure.py 52 s, merge_train self-test 212 s, check_scopes 335 s. AST class checks take under 1 s each. Per-class figures are in the appendix.

## Harness location
Harnesses were written in the worktrees under dev/audit/rounds/round12/D14/{A..E,k2}/. Each finding's full harness source is embedded in findings.jsonl (`harness_source`), so it survives the worktrees.

# Appendix: per-sub-seat coverage (M2-M5 per class, commands, numbers, non-findings, gaps)

## Sub-seat A
# D14 round 12 -- group A coverage (P1, N-future-instant, N-no-expiry, N-staleness, N-restart, N-unload-return)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree /home/user/wt-A, every command from the worktree root with
`PYTHONPATH=tests/hastub`. Harnesses: `dev/audit/rounds/round12/D14/A/` (their sources are also in A.jsonl,
`harness_source`). Exposure: bugclasses.json class entries read (D14's permitted exception). No GitHub, no docs/.
Every count below is contention-immune. Every wall time is provisional: the box ran other seats' entities/features
copies at the same time (load1 10-25).

Totals: 4 findings (1 medium, 3 low). On-disk plants went into three throwaway copies of the tree under the scratchpad
(`A/plant/{absurd,lead,arm1}`), never into the worktree. In-memory plants ran inside the harnesses.

## Barrier commands at baseline (M2), cost (M5, provisional)

| command | result | wall s | load1 at start/end |
|---|---|---|---|
| `python3 tests/finite_boundary.py` (P1, N-future-instant) | PASS, "ALL 138 FINITE BOUNDARY CHECKS PASSED", exit 0 | 206.5 | 0.58 / 10.44 |
| `python3 tests/entities.py` (N-no-expiry, N-unload-return) | PASS, "ALL 3231 ENTITY CHECKS PASSED", exit 0 | 2758.8 | 18.13 / 6.66 (run in parallel with features.py; a first sequential attempt was stopped at the 30-min background limit before it finished) |
| `python3 tests/features.py` (N-staleness, N-restart) | PASS, "ALL 6488 FEATURE CHECKS PASSED", exit 0 | 2737.1 | 18.13 / 6.92 |

There is no isolated gate-second figure per barrier: each barrier is a section of a script that runs as a whole. The
cost of the class check alone is the in-memory harness cost below, well under 1 s for each AST census (thread_factor 1.000).

---

## P1 -- non-finite / malformed / out-of-domain value crosses an input boundary

- **M2**: `tests/finite_boundary.py` PASS at baseline (above).
- **M3, fires**: one-line plant `store.py:92 ABSURD = 1e15 -> float("inf")` in copy `plant/absurd`; finite_boundary
  exit 1, `FAIL the boundary quarantines an absurd magnitude as it does a non-finite (class P1)`, then an OverflowError
  at line 205. Wall 24.4 s (load1 24.4). Baseline reading: PASS, exit 0.
- **M4**:
  - **Finding D14-k2-A3 (low)**: Arm 1's raw-Store census (`_boundary_sites`, the store set both P1 and N-future-instant
    derive from) reads only the bare name `Store(...)`. `p1_arm1_raw_store.py`: escaped_spellings=3 (attribute,
    alias, subclass) -> 0 with `--bare`; null_raw=0, null_quarantined=23. Whole-script check: copy `plant/arm1` with
    `storage.Store(hass, 1, ...)` planted in a fault_log.py function: finite_boundary exit 0, "ALL 138 FINITE BOUNDARY CHECKS PASSED" (wall 831.3 s, load1 24.4), the same as baseline, so the raw store escapes the whole barrier command.
  - Service inputs (N-service-clamp alias): enumerator
    `grep -nE "vol\.Coerce\((float|int)\)" custom_components/heatpump_optimizer/services.py` -> 31 lines; the fields with
    no vol.Range are services.py:178-179 (simulate wood_price_sek_m3 / wood_furnace_efficiency), 220-221 (boost
    duration/extend), 260-261 (apply_topology positions). Boost: `_boost_minutes` refuses nan/inf/1e300 and out-of-range
    (services.py:759-775) -> guarded. Positions: persisted unclamped into entry options, but the only consumer, the card,
    drops non-finite values and clamps to the drawing (www/heatpump-optimizer-card.js:7356-7363) -> guarded downstream, not
    an instance. Wood what-if: `wood_fuel_ready` refuses efficiency outside 10..95 and NaN price, but `price > 0.0` admits
    `inf` (wood_fuel.py:182-186) on the what-if path only. **Gap, not reached**: driving `async_simulate` end to end
    with `wood_price_sek_m3=inf` needs a full solve rig; no harness, no claim.
  - Live attributes (the ledger's named blind spot):
    `grep -nE "(attributes|attrs)(\.get\(|\[)" custom_components/heatpump_optimizer/*.py` filtered to numeric reads
    without coercion -> coordinator.py:3170 (fabricated-forecast wind; windowed by `_plausible_forecast_rows`),
    freq_control.py:118 (number min/max through finite_float; finite-but-swapped bounds pass into np.clip, but HA's
    number entity enforces its own range on the write, so this is bounded and declared residue, card C1),
    price_model.py:865 (price series; `_raw_value` -> finite_float, no magnitude window). **Candidate, not a finding**:
    the spot-price path has no plausibility window (grid fees have `IMPLAUSIBLE_FEE_SEK_PER_KWH`, warn-only), so a
    finite absurd entity price reaches the plan. No consequence harness was built (a solve rig is needed), so this is
    not claimed.
  - Persisted-boundary universe: `grep -nE "storage\.Store|import Store|Store as|async_get_last_state|json\.load|open\("`
    -> store.py:40 (the one Store import), debugger.py:238 (raw read of `.storage` documents for the debug bundle export,
    never fed back to control), assistant.py:444 and services.py:462 (no persisted input). No RestoreEntity anywhere.
- **M5**: barrier at tests/finite_boundary.py (gate script), 206.5 s whole-script at load1 0.58 -> 10.44.

## N-future-instant -- persisted instant from a clock that ran ahead trusted on load

- **M2**: same script, PASS.
- **M3, fires**: one-line plant `store.py:1036 if self._lead is not None: -> if False:` in copy `plant/lead`:
  `FAIL no stored instant reaches a loader beyond the clock plus its store's lead [escaped=['thermal_learning:updated_at', ...]]`.
  Exit 1, wall 828.6 s (load1 24.4, three plant copies run in parallel). Baseline reading: PASS.
- **M4**: **Finding D14-k2-A1 (medium)**: instants stored as epoch numbers or epoch text skip both the lead bound
  (`_bound_instants` reads str leaves only) and the barrier's instant arm (`_instants` yields str leaves only).
  `nfi_epoch_leaves.py`: probe_refused_days 407 -> 7 under `--bound`, ring_rows_2d 0 -> 94, epoch_leaves_bounded=0,
  iso_leaves_bounded=1, barrier_arm_instants_seen=1 of 4; nulls 6 and 95 under both readings. Enumerator (in A.jsonl)
  prints 11 epoch leaves; two are demonstrated, nine are listed but not probed (draw sweep start_s/last_s and approach
  entered_s/ended_s/seen_s: by reading, approach.py:102-115 subtracts them from start_s; fault_log since_s/episodes/open:
  by reading, `since` is published, fault_log.py:369).
- Other instant paths checked: config-entry writes (`grep -n async_update_entry`, 16 sites) store no instant;
  `__init__._plan_handovers` stamps are memory only. off_restore and number_restore go through QuarantiningStore.
- **M5**: same script/cost as P1.

## N-no-expiry -- last-known value published as current with no age bound

- **M2**: entities.py check "R10 N-no-expiry barrier: every 'entry covering now' lookup goes through
  plan_step.covering_index ..." -- ok (entities.2.out line 3933).
- **M3, fires**: `nnoexp_barrier_escape.py` control plant (the literal `bisect_right(...) - 1` in plan_step_index):
  control_flagged=1 (barrier verdict `('plan_step.py','plan_step_index')`). Baseline unplanted: baseline_mismatch=0.
- **M4**: **Finding D14-k2-A2 (low)**: four other spellings that behave the same pass (escaped_plants=4 -> 0 with `--literal`).
  Live-tree sweep for hand-rolled covering selections: `enum_covering.py` -> 9 candidates, 5 flagged UNBOUNDED by the
  static rule. Each was read and is bounded: `_solar_forecast_view` (window `t < now or t > horizon`),
  `_immersion_dhw_margin` (14-day count, not a covering lookup), `manual_plan.channel_pins` (expires_at bound),
  `open_meteo.latest_before` (max_age), `wood_fuel._scan_wood_night` (horizon window). Covering helpers read:
  covering_forecast_row / forecast_outdoor_now / current_weather / _current_spot_price / pump_arbiter._covering_step /
  open_meteo.current_irradiance / mean_over all expire. bisect/searchsorted sites:
  `grep -n "bisect\|searchsorted" custom_components/heatpump_optimizer/*.py` -> coordinator.py:7166 and plan_step.py:69
  (both on the allow-list), cop_law.py:200-201 (grid interpolation over temperatures, not time), optimizer.py:2454-2455
  (next-run index, not a covering lookup). No live escape.
- **Gap**: the class mechanism (a last-known value with no age bound) is wider than covering lookups. Last-value caches
  were enumerated (`grep -noE "self\._last_[a-z_]+"`, 14 attribute names), and the coordinator learner-pair caches were
  read; neither form was probed further.
- **M5**: tests/entities.py, 2758.8 s whole-script; the AST census alone runs in under 1 s.

## N-staleness -- staleness limit shorter than an on-change source's quiet interval

- **M2**: features.py section "R10 N-staleness" -- both checks ok ("every age-limited key declares ...", and "all 40 age-limited keys: ...").
- **M3, fires**: `nstale_barrier_plant.py`: declaration check over the live const tables with `_r10st_same` lifted by AST.
  Baseline declaration_failures=0; plant (on-change power limit set to its 30-min polling limit) -> 1.
- **M4**: **Finding D14-k2-A4 (low)**: the DHW inlet probe's 24 h limit sits outside the barrier's universe.
  `nstale_dhw_inlet.py`: quiet_declared_stale 3 -> 0 under `--onchange-limit`; polled_dead_refused 3 both;
  census_reaches_key=0. Enumerator for age limits outside the reader's table:
  `grep -nE 'age_of\(|state_age\(|state_stamp\(|max_age_minutes *= *[^U]' custom_components/heatpump_optimizer/*.py | grep -v inputs.py`
  -> 1 site (coordinator.py:2985). The other explicit-limit reads pass UNBOUNDED (coordinator.py:5218/5261,
  disinfection.py:276, fault_hold.py:87, hybrid_source.py:259, room_source.py:464/472). `read_room` passes
  QUIET_STORE (360) = the indoor key's limit in both tables, so it agrees with the barrier's rule. Other age comparisons
  (`__init__` plan handover, `_plan_is_stale`, diagnostics `_over_age`, open_meteo, fault_hold, supply_hold) age plans,
  stamps or durations, not quiet on-change readings.
  The "fails safe" equal keys (pv_production 30 min etc.) were read: they are named in `_r10st_same` with reasons,
  so they are not escapes.
- **M5**: tests/features.py, 2737.1 s whole-script.

## N-restart -- user-set state does not survive a restart

- **M2**: features.py RC2 block, check "every entity action and coordinator setter is a durability row or says where its
  state lives" -- ok (features.2.out line 4927).
- **M3, fires**: `nrestart_census_plant.py`: unclassified_setters baseline 0 -> 1 with an in-memory `async_set_planted`.
- **M4**: universe checks. The coordinator's async_ methods outside the RC2 regex number 7 (request_refresh,
  run_optimization, shutdown, publish_ecl110_command, publish_current_action, diagnose_interval, simulate); none sets
  user state. PLATFORMS = sensor, binary_sensor, button, climate, switch, datetime (const.py:17-19); the four with actions
  are all in `_rc2_defined`. The census does not enumerate module-level setters reached from services
  (boost.set_channel / set_block / set_extheat_block_ignored / set_hybrid_source). Each was read: each awaits
  `persist`/`save_held` before the refresh (boost.py:950-1033), so none is an instance. `record_setpoint_override` and
  `arm_system_identification` change learned or experiment state, not user-set state. No escape found.
  **Gap**: the census is a regex over coordinator method names. Module-level setters and service handlers are classified
  only by this reading, not by a check.
- **M5**: tests/features.py, 2737.1 s whole-script.

## N-unload-return -- async_on_unload callback returns a truthy non-coroutine

- **M2**: entities.py census "R11-HOTFIX-10416 class barrier: every on_unload registration returns None" -- ok, with its three preconditions and both controls ok (entities.2.out lines 1945-1950).
- **M3, fires**: `nunload_census_plant.py`: census_violations baseline 0 -> 1 with `return bucket.pop(eid, None)` in
  scenario_offer `_drop`.
- **M4**: every registration site
  (`grep -n "async_on_unload\|on_unload(" custom_components/heatpump_optimizer/*.py`, 12 sites in __init__, away,
  coordinator x2, early_cutoff, debugger x2, fault_log x2, notifier, scenario_offer x2) was read against its callee. All
  are sync `-> None` defs, HA unsubscribe factories, or `away._watch` annotated `Callable[[], None]`, which returns
  `async_track_state_change_event(...)`. No escape. Census blind spot: a `yield` added to a `-> None` callback (a
  generator, so a truthy non-coroutine) passes the census (census_violations_yield_plant=0). The dynamic backstop
  `tests/harness.py:_process_on_unload` schedules every truthy return, and entities.py's scenario-savings unload tests
  drive that callback, so the gate as a whole would still go red. Not a finding.
- **M5**: tests/entities.py, 2758.8 s whole-script; census under 1 s.

## Harness readings (all from the worktree root)

| harness | default | perturbed |
|---|---|---|
| nfi_epoch_leaves.py / --bound | probe_refused_days=407, ring_rows_2d=0, null 6/95 | 7, 94, null 6/95 |
| nnoexp_barrier_escape.py / --literal | escaped_plants=4, control_flagged=1 | 0, 1 |
| p1_arm1_raw_store.py / --bare | escaped_spellings=3, null_raw=0 | 0, 0 |
| nstale_dhw_inlet.py / --onchange-limit | quiet_declared_stale=3, polled_dead_refused=3 | 0, 3 |
| nstale_barrier_plant.py | baseline 0, plant 1 | -- |
| nrestart_census_plant.py | baseline 0, plant 1 | -- |
| nunload_census_plant.py | baseline 0, return plant 1, yield plant 0 | -- |
| enum_covering.py | covering_candidates=9, unbounded_candidates=5 (all read as bounded) | -- |

## Sub-seat B
# D14 round 12, group B: coverage

Worktree `/home/user/wt-B` at `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`. Every command runs from the worktree root with
`PYTHONPATH=tests/hastub`. Harnesses are in `dev/audit/rounds/round12/D14/B/`. Plants (M3) were made in throwaway copies of
the tracked tree under the session scratchpad (`.../scratchpad/B/plant_<class>/`), never in wt-B. wt-B's tracked files were not
edited (`git status` shows only the new harness directory).
Box: shared, 4 cores, other finder groups running. Load1 was 9-25 for the whole session. **Every wall
number here is provisional** and goes with its load1 reading.
Exposure: I read `dev/audit/config/bugclasses.json` (the six classes) and
`dev/audit/rounds/round11/sweep/P5/sweep-P5.json`. That second read checked whether B1 had already been
recorded (it had: R11 sweep instances `step[cop]` and `step[outdoor_temp]`).

Findings (B.jsonl): B1 (P5, high), B2 (N-shared-config, low), B3 (P2, low), B4 (P3, low), B5 (N-confounded-learner, low).

---

## P2 (one fact, two divergent predicates)

- **M2 (barrier at baseline):** `PYTHONPATH=tests/hastub python3 tests/entities.py`, section "P2: one fact, one owner".
  Result: 44 ok, 0 FAIL (`runs/ent_base.log` lines 254-309). The whole script: rc=0, `ALL 3231 ENTITY CHECKS PASSED`,
  wall 3151.9 s, load1 1.01 at start and 13.82 at end (provisional).
- **M3 (plant):** in copy `plant_p2`, `draw_range.py:764` `threshold = float(on_threshold_kw(params))` became
  `threshold = float(params.min_electrical_power * 0.5)`. Result: `FAIL P2 owners: on_threshold_kw ... [SEAM ['draw_range.py:764 in meter_on_kw']]`,
  and the null-control check also failed. **The barrier fires.**
- **M4 (sweep for escapes):**
  - fenced_cycle_step: `python3 dev/audit/rounds/round12/D14/B/p2_fence_tail.py` found 5 steps fenced outside `_P2_CYCLE`
    (all in `_async_step_tail`). 3 of them are in no list. Unfencing the valve step or the follower step stays green (0),
    while the controls go red (1). **Finding B3.**
  - Shape variants of registered matchers, all dry:
    - state_age stamp reads: `grep -n '"last_updated"\|\["last_...' custom_components/heatpump_optimizer/*.py` found only `getattr` spellings, which the matcher covers.
    - on_threshold `min_electrical_power / 2`: 0 hits.
    - channel line 0.05 held in a local: an inline AST scan (bash history) found no power-line seam. The hits were config_flow step values and one floor in each of fabric_learning, presets and thermal_model.
    - mixing-valve throttling re-derivations: `p.mixing_valve_mode in mixing_valve.THROTTLING_MODES` at thermal_model.py:3387 and :4186 behaves the same as `is_throttling` (None maps to the same answer). Not divergent.
  - Gap: P2 is the catch-all class ("guard present at a sibling"), and no command lists its unregistered facts. I checked
    only the registered facts' matchers and the fence universe. Unregistered facts across the 128 modules are `not_reached`.
- **M5:** the barrier is in `tests/entities.py`, section P2 (PR gate). From the timestamped plant run (`B/cl_ent.log`) the section took
  54.5 s to 161.9 s = **~107 s wall at load1 ~13-15** (provisional). That span includes the D17-s3-51 consumers census inside the section.

## P3 (floor or divisor applied inconsistently)

- **M2:** `block_run.py . "# -- R9-P3: one floor per quantity" "# The one clock keeps a naive start naive"` runs the R9-P3 block of
  `tests/features.py` (lines 73301-73540) standalone. Result: 7 ok, 0 FAIL, block wall 4.85 s at load1 16.95.
  Full `PYTHONPATH=tests/hastub python3 tests/features.py`: rc=0, 0 FAIL lines, all R9-P3 checks ok (log lines 6410-6428),
  wall 2669.4 s, load1 7.85 at start and 13.18 at end (provisional).
- **M3:** in copy `plant_p3`, `heat_energy.py:520` `params.cop_nominal_floored` became `max(params.cop_nominal, 0.5)`. Result: `FAIL R9-P3:
  every floor ... cop_nominal: two constants, floored in two functions`, 6 ok and 1 FAIL. **The barrier fires.**
- **M4:**
  - `p3_shapes.py`: arm (a) keys only 2 of 8 floor spellings. **Finding B4** (the barrier fails to fire on a re-introduction).
  - `p3_sweep.py` looked for unkeyed floor shapes on ThermalParameters leaves next to a raw divisor. It found 5 keys, and all are
    false positives: a `max()` over two rates, not a floor on the quantity. **No real seam** (`RESULT p3_unkeyed_floor_keys_with_raw_divisor=5`, each one a rate-max).
  - `p3_wide.py`: arm (a)'s rule without the field restriction. The only key with two constants is `cop`: 0.1 at battery.py:119
    and sysid.py:1958/2039/2062/2155, against 1.0 in the COP law. Both 0.1 floors take their cop from `compute_cop`, which
    already floors at 1.0 (coordinator.py:10783, 10832), so they can never bind. **Not a seam.**
  - The learned-scale clamps (cop_scale, house_heat_loss_scale, lower_floor_loss_ratio) were compared with
    `grep -n "HOUSE_HEAT_LOSS_SCALE_M\|COP_SCALE_M\|LOWER_FLOOR_LOSS_RATIO_M"` across the clip sites and store.DOMAINS. All use the same constants. Dry.
- **M5:** the barrier is `tests/features.py`, block R9-P3 arm (a) and arm (b), on the PR gate. The arm (a) block ran in ~4.4-4.9 s standalone at load1 ~17 (provisional).

## P5 (sysid adoption gate keyed on another quantity)

- **M2:** `p5_block.py .` runs the #1524 rig and the R9-P5 block of `tests/features.py` standalone. Result: 6 ok, 0 FAIL,
  wall 126.4 s at load1 25.0. In the full `tests/features.py` run (rc=0, 2669.4 s) the six R9-P5 checks are ok (log lines 6475-6480).
- **M3:** in copy `plant_p5`, `sysid.py:1217` dropped the told-slab term
  (`spread = float(np.hypot(profile_halfwidth, prior_halfwidth))`). Result: `FAIL R9-P5: a night whose plant differs ... heavy_old two_zone=False
  true_slab_mass=0.5: scale 0.8970`, 5 ok and 1 FAIL, wall 119.1 s. **The barrier fires.**
- **M4:** `p5_told_cop.py --cop-ratio {1.0,0.9,0.85,1.15}` and `--outdoor-bias {1.5,2.5,-2.5}`. The told COP and outdoor reading are
  not priced, and the barrier's enumerator does not cover them. **Finding B1.** It is a known round-11 ledger instance, still open.
  - Enumerating rule: the told keywords of `SystemIdentification.step` (the command is in B1).
  - Other told keywords not examined: price, price_horizon, learner_samples, max_power_kw, plan_power_kw. The step reads these
    for sizing and planning, not for the fit's thermal input. `not_reached` as adoption-bias axes.
  - Other adoption gates in the package (heat-loss refit adoption, reanchor) were not swept against a bias. `not_reached`, for time.
- **M5:** the barrier is `tests/features.py`, block R9-P5 (with #1524 rig), on the PR gate. ~120-126 s standalone at load1 25 (provisional).

## P6 (a read with no producer, silent fallback)

- **M2:** `tests/entities.py`, section "P6: every read has a producer". Result: 15 ok, 0 FAIL (`runs/ent_base.log` lines 310-325).
- **M3:** in copy `plant_p6`, `sensor.py:493` `coordinator.data.get("solve_time_ms", 0)` became `"solve_time_msec"`.
  Result: `FAIL ... (P6 K) [1 of 104 reads have no producer: ['sensor.py:493 solve_time_msec']]`. **The barrier fires.**
- **M4:** three universes outside the seven arms, all dry:
  - `p6_store_keys.py`: classes with both a writer and a reader. `classes_with_writer_and_reader=19`, `unwritten_reads=0`.
  - `p6_thermal_store.py`: the thermal-learning store read against the payload. `keys_written=21 keys_read=7 read_not_written=0`.
  - `p6_service_fields.py`: service handler `call.data` reads against the registered voluptuous schema. `service_pairs=18 literal_reads=39 schema_keys=99 reads_outside_schema=0`.
  - Gaps:
    - Nested payload keys (2nd level under `coordinator.data`): arm K keys only the first level. Not swept, for time. `not_reached`.
    - `hass.data[DOMAIN]` keys: not swept. `not_reached`.
- **M5:** the barrier is `tests/entities.py`, section P6 (PR gate). From the timestamped plant run it took 172.7 s to ~193.0 s = **~20 s at load1 ~13-17** (provisional).

## N-confounded-learner

- **M2:** `cl_census_run.py`, standalone census over the package. Result: `seams=306 refusals=0`, census wall 10.6 s at load1 14.8.
  The full entities run in the plant copy died before this section (copy has no `.git`; the git-dependent checks crash at ~519 s).
  In the baseline full `tests/entities.py` run (rc=0, 3151.9 s) the census section is ok: 306 seams (consumer 137, mutator 111,
  tripwire 125), and the controls are ok (`runs/ent_base.log` lines 3990-3993).
- **M3 (plant):** in copy `plant_cl`, the `accuracy.py:767` settle filter became `if True`.
  - The census reads `refusals=0`: **the census does not fire.**
  - The gate's `tests/features.py` #1936 block (`cl_1936_block.py`) reads `checks_failed=2` of 22, so the gate as a whole does fire.
  - **Finding B5** (the census arm's token rule, low).
- **M4:**
  - `cl_token_reach.py`: of 46 guarded entries, 89 tokens each sit in one branch test and 6 sit in two or more tests.
  - `cl_ewma_outside.py` looked for online-update shapes outside the census seams. It found 2 update sites, and only 1 is
    outside the census (`draw_range.SweepRun.take_pass`, a kWh accumulator, not a learner). Dry.
  - Gap: whether a "learner"/"non_parameter" disposition is itself right is judgement, and no static command can check it. Not re-judged. `not_reached`.
- **M5:** the barrier is `tests/entities.py`, the R11 census section, plus value probes in features_model.py and features.py.
  One census pass takes ~10 s at load1 ~15. The section runs about 7 passes (live plus the planted, gutted, sneak, reroute and seedless controls),
  so **~60-70 s estimated** (provisional; the section was not reached in a timed full run).

## N-shared-config

- **M2:** `PYTHONPATH=tests/hastub python3 tests/arch_score_head.py`: rc=0, wall 226.2 s, load1 1.01 at start and 10.45 at end.
  The hub check and its two planted controls pass.
- **M3:** in copy `plant_sc`, `ctx._opt_config.min_temp = ctx._opt_config.min_temp` was inserted in `async_run_optimization`. Result: rc=1,
  `FAIL nothing the scheduled cycle reaches writes a hub but its listed producers (#1736) [unlisted: [('coordinator:...async_run_optimization',
  '_opt_config.min_temp')]]`, wall 226.3 s at load1 9.3-14.8. **The barrier fires.**
- **M4:** `sc_offloop_args.py` found 22 off-loop hand-off sites with 7 live coordinator-held arguments.
  - Among them, `coord._thermal_model` is handed to replay jobs, and in the executor fallback the job writes per-step scratch
    on that shared model.
  - `sc_live_model.py`: live arm 1592 and 2000 of 2000 calls moved, copy arm 0, null arm 0. **Finding B2 (low).**
  - `self._sysid` (`_sysid_step_off_loop`) is also mutated in place in the executor fallback, and `vars(experiment).update(state)` would undo any
    writer that ran during the await. I found no loop-side writer during that window: `arm` returns early while active,
    `stand_down` runs in the same coroutine before the await, and nothing resets it. **Not a seam at baseline.**
  - Gaps:
    - `_current_action` and the what-if cache are outside the three hubs, as the class's own detector_idea notes. Not re-swept.
    - The `features.py` #1736 identity walk and the entities hand-off check were not timed separately.
- **M5:** the barrier is `tests/arch_score_head.py` (hub_solve_writes), the `tests/features.py` #1736 block and a `tests/entities.py` hand-off check.
  arch_score_head takes ~226 s wall at load1 1-15 (provisional).

---

## Not finished
- Whole-script walls were taken under contention: entities 3151.9 s, features 2669.4 s, arch_score_head 226.2 s.
  The section walls come from timestamped plant runs and standalone block runs. The quiet window should re-take all of them.
- `not_reached`: P2's unregistered facts; P6 nested payload keys and hass.data; P5 adoption gates other than sysid; the
  N-shared-config `_current_action` and what-if cache.

## Sub-seat C
# D14 round 12, group C — coverage

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, worktree `/home/user/wt-C`,
`PYTHONPATH=tests/hastub`. Shared 4-core box; every wall number is
**provisional** and quoted with load1 (start/end of the run). The box ran at
load1 10-24 throughout (several finder groups in parallel), so walls are
inflated several-fold against a quiet box. Counts and ratios are exact.

Plants (M3) were made in throwaway copies of `custom_components/` + `tests/` +
`dev/audit/harnesses/` under `/tmp/d14c-*` (never in another tree's import
path), except N-log-flood's, which needs `git ls-files` and was made in
`/home/user/wt-C` — not run (see that class). `git status` in the worktree shows
only `dev/audit/rounds/round12/` untracked.
Harnesses: `dev/audit/rounds/round12/D14/C/` in the worktree.

Findings: `D14-k2-C1` (P7), `D14-k2-C2` (P4), `D14-k2-C3` (N-unmetered-reference),
`D14-k2-C4` (N-log-flood barrier). No finding for P9, P11, N-solve-recompute.

---

## P4 — seed set / stop tolerance does not bracket the optimum (detector)

- **M2** `PYTHONPATH=tests/hastub python3 tests/optimality.py`: rc=0, 97 ok,
  0 FAIL; wall 726.8 s, load1 0.58 -> 17.20. Certificate rows: one|winter_typical
  0.0000 %, two|winter_typical 0.0000 %, one|summer_negative ladder 10.55 %
  (claimed), one|shoulder|winter_cold ladder 0.1218 % (claimed),
  one|winter_narrow|shoulder 0.0000 %.
- **M3** plant (copy): `optimizer.py:1660` `"ftol": 1e-6` -> `1e-3`. rc=1, 4 FAIL:
  starved-budget pin, stop-rule pin, two|winter_typical ladder 1.6476 % > bar
  0.40 %, one|winter_narrow re-polish 0.5793 % > bar 0.10 %. Wall 705.3 s,
  load1 21.67 -> 20.59. Fires.
- **M4** enumerator: `grep -nE "_multi_start_minimize\(|linprog\(" custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/dhw_planner.py`
  -> multi-start call sites optimizer.py:262 (`_relaxed_plans`, priced/operand arm),
  :268 (unpriced arm), :5826 (space-only); dhw_planner.py:1505 linprog (exact LP,
  not applicable). The certificate (`_cert_inputs`) drives only :5826 with
  `dhw_enabled=False`. Swept the DHW-enabled path with the certificate's own
  re-polish + ladder: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/p4_dhw_cert.py`
  -> 2 of 5 cells over the bar (winter_narrow 0.2393 %, summer_negative 0.9094 %)
  = **D14-k2-C2**. `--seeded` -> 0 of 5. `--flat` -> flat|winter_cold 0.1582 %
  (also over the bar), flat|shoulder 0.0000 %. Wall 43-63 s per run, load1 14.5-17.7.
  Not reached: the priced-stop arm (:268) and the operand arm on a DHW cell were not
  certified separately (the DHW seed section of optimality.py covers their seed
  bracketing, not the stop rule); two-zone DHW cells beyond winter_typical.
- **M5** detector location `tests/optimality.py` (PR gate, scoped by closure).
  Gate cost provisional: 726.8 s wall at load1 ~17 (one full script run; the
  certificate section alone was not timed separately).

## P7 — naive wall-clock datetime arithmetic across DST (barriered)

- **M2** `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`:
  rc=0, 142 ok; wall 214.6 s, load1 0.58 -> 10.73. Tracer: "no production seam does
  wall-clock arithmetic" ok in the plain, tariff-15, tariff-60 and straddle arms.
- **M3** plant (copy): `coordinator.py:878` `_utc_age_seconds` ->
  `return (newer - older).total_seconds()`. rc=1; the tracer names
  `('coordinator.py', '_utc_age_seconds')` in spring and autumn in every arm, plus 8
  age-seam checks fail (published 60.0 min vs true 120.0). Wall 430.1 s, load1
  21.67 -> 20.96. Fires.
- **M4** enumerator `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/p7_enum.py`
  -> 15 unguarded datetime-difference sites + 37 unguarded `± timedelta(...)` sites
  (52; many are `date` arithmetic, n/a). Probed: dhw_approach.py:147 and :164
  (both instances, **D14-k2-C1**, `p7_approach_dst.py`: err_spring 60.0 min,
  err_autumn -15.0, stamp_err_autumn 60.0, plain 0.0; `--fix` all 0.0). Read, not
  probed, same-zone candidates: draw_range.py:199/257 (`p.at - first.at`, pass
  stamps from `dt_util.now()`), price_tiles.py:148 (`now - turn.steady_taken`),
  coordinator.py:3168 (`_fabricated_forecast`, constant-valued rows, effect nil),
  coordinator.py:4431 (legionella deadline `.date()` only). The rest not
  dispositioned (time): listed by the enumerator for the next round.
- **M5** barrier `tests/dst_checks.py` on the PR gate; 214.6 s wall at load1 0.6->10.7
  (provisional).

## P9 — card UI clip / colour / hit target (barriered, browser job)

- **M2** `python3 tests/plan_view.py` (HPO_PLANDATA private under /tmp) then
  `node tests/card_browser.mjs` (preinstalled Chromium, NODE_PATH global):
  rc=0, ALL BROWSER CHECKS PASSED, 122 ok; P9 grid MODE: FULL, "441 cells, 26849
  text runs, 1370 box-intersecting pairs inked, 127 colour rules, 719.5 s".
  Whole lane 907.1 s wall, load1 11.15 -> 21.53 (plan_view 3.1 s).
- **M3** two plants in a copy (`/tmp/d14c-p9.*`), same plan payload:
  (1) `ha-card .chip { opacity: 0.3; }` after card.js:7997 -> every P9 grid check
  ok (lane rc=1 only from the copy lacking docs/img/card/pages.json); wall 792.7 s,
  load1 21.1 -> 13.2. Not a barrier miss: chips render only in the expanded
  `<dialog>`, a sibling of `<ha-card>` (card.js:19504-19524; card_browser.mjs:1980),
  so `ha-card .chip` matches no rendered node. (2) `.legend-chips { opacity: 0.25; }`
  -> `FAIL P9 grid: every visible text run clears WCAG AA against what is under it`,
  1 check failed; grid 608.2 s, lane 745.2 s, load1 8.8 -> 13.5. Fires.
  Lead (owner D4/D7, not a finding, no harness): card.js:7992-7996 `ha-card .chip
  {...}` (the R9-UI-3 compact-pill rule) selects nothing the card renders, by
  plant (1).
- **M4** not swept beyond the barrier: the grid measures every rendered node in
  its catalogue, and its reach control covers colour rules only (127 of 127
  rendered). A control no catalogue state renders, and keyboard routes (excluded by
  the barrier's own text, F6.2's lane), were not enumerated: a second 15-minute
  browser pass per probe did not fit the window. Gap, with reason: time/load.
- **M5** barrier: the browser CI job, its P9 grid 719.5 s of 907.1 s lane wall at
  load1 ~11-21 (provisional); `HPO_BROWSER_SCOPE=auto` skips it off the card surface.

## P11 — the only oracle for an external counterpart is a self-written double (barriered)

- **M2** stub provider `PYTHONPATH=tests/hastub python3 tests/ha_contract.py`: rc=0,
  133 ok, wall 1.36 s, load1 10.7. Real provider (Home Assistant 2026.12.2 in
  /opt/hpo/venv-ha) `PYTHONPATH= /opt/hpo/venv-ha/bin/python3 tests/ha_contract.py --contracts-only`:
  rc=0, ALL 80 contracts PASSED, 23 "not runnable against real Home Assistant"
  (registry, recorder, store, event, dispatcher, issue registry, SensorEntity,
  ai_task contracts: their only oracle stays the stub's citation; documented gap).
  (Without `--contracts-only` the real run fails only its "inventory is measured
  against the stub" line, by design.)
- **M3** plant (copy): stub `util/dt.py` `as_utc` aware branch ->
  `value.replace(tzinfo=timezone.utc)`. rc=1, `FAIL util.dt.as_utc ... 1 of 129
  contracts FAILED`; wall 1.25 s, load1 18.9. Fires.
- **M4** differential probe over the dt_util functions production calls (141 now,
  34 utcnow, 34 as_utc, 5 as_local, 4 parse_datetime, 14 DEFAULT_TIME_ZONE):
  `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/p11_dt_diff.py`
  -> 23 inputs, 4 divergent: 3 are `as_local` (declared divergent, #577, D
  disposition) and 1 undeclared: `parse_datetime("2026-1-2T3:04:05")` is None in
  the stub, a datetime upstream (regex fallback). Production readers
  (binary_sensor.py:217-218, heat_curve.py:441, services.py:1394) parse stamps
  production wrote itself, or refuse an unpadded user `expires_at` that upstream
  would accept: no wrong behaviour found, so a non-finding (instrument hygiene:
  parse_datetime's F disposition is wider than the stub's behaviour).
  Not reached: other stub modules (storage, recorder, entity platform) — no
  upstream instance can be driven without a running hass.
- **M5** barrier `tests/ha_contract.py` (PR gate): 1.36 s wall (load1 10.7); the
  floor arm in tests/entities.py rides that script's cost.

## N-solve-recompute (barriered)

- **M2** the channel itself was not run through `tests/stress.py` (it creates a
  baseline git worktree of the merge base and takes the gate lease on a shared box).
  Instead its own code (`stress.CALLS_PROBE_DRIVER`, `calls_population`,
  `calls_drift`, imported) on two temp copies of this tree:
  `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/recompute_channel.py --specs 4`
  -> null: covered 4, over 0, growth 1.0000x on all 4 (heavy_old/winter,
  light_new/winter, summer/1z/dhw/fuse-cap, summer/1z/space/valve); wall 19.6 s,
  load1 12.7 -> 13.0.
- **M3** `--plant-twin` (the #985 per-row cost twin: one scalar `energy_cost_of`
  per batch row in `objective_batch`): over 2 of 4 (heavy_old 1.130x,
  light_new 1.130x; fuse-cap 1.035x and valve 1.026x stay under 1.05x); wall 26.4 s,
  load1 15.0 -> 17.3. Fires. Weaker plants, recorded as the channel's resolution
  (not findings; the CPU they add is of the same order): `--plant` (per-row
  Python recompute in the scalar `objective`) 1.0013-1.0043x, over 0;
  `--plant-batch` (one builtin call per batch row) 1.0052-1.0260x, over 0.
- **M4** population reach: the channel judges 20 families (one cheapest member
  each, `calls_population`); it meters `stress.build_case` solves only, so a per-cycle
  recompute in the coordinator outside the solve (the shape of the R11 instance
  `button.py::RunOptimizationButton.async_press`) is outside it. Enumerator of
  solve invocations: `grep -nE "async_simulate\(|\.optimize\(" custom_components/heatpump_optimizer/*.py`
  -> coordinator.py:8748 (fuse advisor), :10425 (price tiles, one per cycle,
  rotating), debugger.py:515, services.py:1059, optimizer.py:6896 (worker entry).
  Read: no duplicate per-cycle solve found; not measured. No new seam proven.
- **M5** barrier: tests/stress.py work-drift section on solve-closure PRs; cost
  provisional from this harness: ~20-26 s wall per 4-family pair at load1 13-17, so
  ~5x that for the 20-family population (not measured directly).

## N-unmetered-reference (detector)

- **M2** `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r10_rca_sav_estimate.py census`:
  rc=0, 6 of 6 cells in band (single 1.00, unvalved 0.92, valve-at-curve 1.00,
  valve-charged 1.00, wood-warm 1.00, wood-hot 1.00); wall 94.2 s, load1 10.7 -> 9.7.
- **M3** plant (copy): `optimizer.py:6513` thermostat start
  `_thermostat_held_state(...)` -> `initial_state` (the R10 defect). rc=1, 6 of 6
  cells out of band (0.00 on the wood cells); wall 83.2 s, load1 21.2 -> 24.2. Fires.
- **M4** enumerator of published counterfactual figures:
  `grep -ohE '"[a-z_]*(saving|baseline|avoided|counterfactual|reference_)[a-z_]*"' custom_components/heatpump_optimizer/{sensor,payload,coordinator,scenario_savings,price_tiles,ledger}.py | sort | uniq -c`
  and `grep -n below_meter_floor custom_components/heatpump_optimizer/*.py`.
  The meter floor guards the month row only (ledger.py:691). The scenario column
  passes its own line names into build_savings_row but the floor reads the primary
  lines: **D14-k2-C3** (`scenario_meter_floor.py`: misjudged 2 of 4 arms, `--fix` 0).
  Not proven, listed: predicted_savings / savings_percentage / baseline_cost
  (horizon forecasts; the meter of that interval arrives later and is not compared),
  price_tiles what-if figures, advisor savings — no harness built (time).
- **M5** detector location `dev/audit/harnesses/r10_rca_sav_estimate.py` (not on the
  gate); 94.2 s wall at load1 ~10 if moved into tests/ (provisional).

## N-log-flood (barriered)

- **M2** barrier `PYTHONPATH=tests/hastub python3 tests/entities.py` (check "R10
  N-log-flood barrier ..."): the check reads `ok` at baseline (log line 3934, beside
  the R11 reach check, also ok); the whole script was still running at 16:38 UTC,
  over 43 min wall from its 15:55 start at load1 9-24 (provisional; 3260 ok lines,
  0 FAIL so far). The barrier's own function,
  extracted and run alone (`logflood_latchword.py`): 80 counted sites across 128
  modules, matching the reasoned list.
- **M3** no in-tree run of tests/entities.py with a plant: a second run of that
  script would not finish inside the window at this load (gap, reason: time). The
  barrier check carries its own planted control (`_r10_log_planted`, part of the ok
  line). Extracted-function arms:
  `--control` 80 -> 81 (fires); `--plant` (`if self._price_fetch_failed:`) 80 -> 80
  and `--plant2` (`if reported is None:`) 80 -> 80 (blind) = **D14-k2-C4**.
- **M4** enumerator `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/C/logflood_latchword.py`
  -> 6 sites excused by the latch word at baseline (config_flow.py:2014,
  coordinator.py:5201, coordinator.py:10535, disinfection.py:148, fault_hold.py:101,
  room_source.py:515): each read — real latches (flag set in the branch or a
  one-shot trip in freq_control.note_report) or not per cycle. 0 in an `else`
  branch. 42 package if-tests match a latch word (seen 16, report 14, latch 7,
  warn 3, logged 1, _failed 1). The 16-entry "latched by a guard the static rule
  cannot read" allow-list group was read for coordinator._update_current_state,
  _weather_fetch_failed, _check_pump_mode_expired, open_meteo.async_refresh,
  curve_learning.record_miss, pump_arbiter._not_held, disinfection.observe: each
  transition-latched, counter-latched or spaced RETRY_MINUTES (pump_arbiter, one
  line per retry while a write is not held: bounded, by its reason). Not run-time
  measured.
- **M5** barrier location tests/entities.py (PR gate); the check itself is an AST
  pass, under 1 s (logflood_latchword.py over 128 modules); the script's wall is
  above (>43 min under load, provisional).

---

## Leads (outside the cells, no harness)

- D4/D7: card.js:7992-7996 `ha-card .chip {...}` matches no rendered node (chips
  live in the `<dialog>`, a sibling of `<ha-card>`); shown by P9 plant (1) moving
  nothing.
- D1/P7 next round: `draw_range.py:199/257` and `price_tiles.py:148` subtract two
  `dt_util.now()`-zoned stamps directly (same property as D14-k2-C1), not probed.
- P11 hygiene: `parse_datetime`'s F disposition in tests/ha_contract.py is wider than
  the stub (unpadded ISO parses upstream, None in the stub); no production misuse found.

## Exposure

Read the ledger entries for the seven classes in dev/audit/config/bugclasses.json
(permitted for D14) and dev/audit/rca/R10-RCA-SAV-ESTIMATE.md (to locate the
N-unmetered-reference defect site for the M3 plant). Ran the real Home Assistant
in /opt/hpo/venv-ha for P11. No GitHub, no gh. No security or privacy matter found.

## Sub-seat D
# D14 round 12, group D: coverage

Seat: D14 finder, group D. Worktree `/home/user/wt-D`, detached at baseline
`20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (= origin/main there). Nothing committed or pushed. Every plant
was reverted (traps in the plant scripts; `git status --short` at the end shows only
`?? dev/audit/rounds/round12/`). Harnesses: `/home/user/wt-D/dev/audit/rounds/round12/D14/D/`.

Exposure: read `dev/audit/config/bugclasses.json` entries for the ten classes (the ledger exception D14
allows), `dev/audit/rca/R11-RCA-CLASS-I1.md` (grep only), `README.md` / `docs/*.md` count sentences (I5 sweep).

Wall numbers are provisional: shared box, load1 was 1 to 23 during the session (other seats running).
They come from `bash dev/audit/rounds/round12/D14/D/run_barriers.sh <name>`. Counts are final.

Findings: `out/D.jsonl`, D14-k2-D1 to D6 (I2, I1, I4, I5, N-structure-blind, N-move-stale-path).

## Per class

### I1 (mutation kill / guard deletion green), barrier `tests/mutation_table.py` (tests.yml mutation job, nightly.yml)
- M2: `python3 tests/mutation_table.py --scope changed --base origin/main`: pass, rc 0, 5.4 s, load1 1.01
  (empty scope at baseline). With plants: 14 to 16 s, load1 about 19.
- M3, `bash .../i1_plant.sh` (drift.py:utc_elapsed_seconds): unplanted rc 0; `if newer is older: return 0.0`
  gives rc 1 `ADDED UNPINNED drift.py:79 GUARD_OFF` (FIRES). Pre-fix re-find of R9 D14-s5-02
  (`i1_prefix_refind.py`, mutation_table.py at 58f867378a^): GUARD_OFF finds 1 of 3 probe guards pre-fix
  and 3 of 3 at baseline.
- M4: FINDING D14-k2-D2. Production except handlers with no mutant in their span: 229 of 269 (the
  in-memory deletion of the `sole` skip gives 142); while tests 5 of 23; asserts 19 of 22; one-line `if` tests 0 of 4336
  (control). End to end, an added `try/except TypeError: return 0.0` guard: rc 0 `PASSED (empty pool)`.
  Enumerator: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/i1_handler_guards.py`
  (DARK_EXCEPT / DARK_OTHER lines).
- M5: in the tests.yml mutation job on a production diff; the ratchet pre-pass costs about 15 s at load1 19
  (5 s on an empty scope at load1 1). An EXCEPT_DEL operator adds inventory sites, not pre-pass seconds.

### I2 (closure diverges from the real dependency graph), barrier `tests/closure.py record/check` (tests.yml closures job, Linux under strace)
- M2: the ledger command `python3 tests/closure.py check` (no `--in-dir`) exits 2 with a usage error; the
  real form needs a recording dir. `closure.py record --out-dir D tests/open_meteo.py` takes 2 s, then
  `check --in-dir D --partial` passes, rc 0, 1 s.
- M3, `bash .../i2_plant.sh`: a Python child reading tests/plants.py from tests/open_meteo.py:22 gives rc 1
  `UNDER-SCOPED ... 1 file(s)` (FIRES).
- M4: FINDING D14-k2-D1. A node child's read is dropped (`strace_files` keeps Python processes only).
  Planted node child: rc 0. Live seam: doc_claims.py, through build_docs.mjs, needs
  tools/policy/vendor/markdown-it.min.js (escaped 1, perturbed 0, null 0). `closure.py select --files <it>`
  gives `MODE: SCOPED -- 2 script(s) run` with doc_claims SKIP. A stub markdown-it makes build_docs.mjs fail
  with `TypeError ... 'ruler'` and build no page.
  Enumerator: the node-spawning gated scripts, `grep -ln '"node"' tests/*.py` (closure.py, doc_claims.py,
  entities.py), each traced by `i2_node_child.py`'s method. Only doc_claims was traced: entities.py's
  record takes 3937 s, so it is not_reached.
- M5: in the tests.yml closures job (post-merge FULL re-derivation). Counting node children adds no runs,
  only the reads the strace output already holds.

### I3 (required check skipped / stale ref / bypassable), barrier `tools/policy/field_coverage.mjs` (governance.yml policy-docs)
- M2: `node tools/policy/field_coverage.mjs`: pass, rc 0, 787.9 s, load1 1.41 at start (read=56 ignored=29
  declared_none=40 blind=0 refused=0 runs=162). `--self-test`: ok, 36 s, load1 10.6.
- M3, `bash .../i3_plant.sh`: one new policy_lint CHECKS entry with no DECLARED row. `--only registry`
  goes from refused=0 (rc 0) to refused=1 (rc 1), `check planted-check is unregistered` (FIRES), 20 s.
- M4: no finding. The derived set is policy_lint CHECKS + codeowners_gap PINNED + stamp rule 4 + carry_audit.
  Workflow-invoked programs outside it: 151 of 167, from
  `python3 -c "import re,glob; ..."` over `.github/workflows/*.yml` run lines, minus the PINNED list of
  `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py`. Most are self-tests. Sorting which ones
  are checks with structured inputs is judgement, and was not done: not_reached.
- M5: about 790 s at low load, of which the census arm is about 666 s (the next class). The policy-docs job
  runs when its inputs change, and on the schedule.

### I4 (two parsers of one concept disagree), barrier `tools/policy/agreement.mjs` via `agreement_py.py --run` (governance.yml wave-script)
- M2: the ledger form `node tools/policy/agreement.mjs` alone exits 1 with refused=7 (`no --py-json FILE`),
  so it cannot run bare. `python3 -I tools/policy/agreement_py.py --run`: AGREEMENT ok, rc 0, 77 s at
  load1 20 (agreement's own time 36.5 s). It saw 874 governance files, 3028 grammars, 37 shared.
  `--self-test`: 233 of 233, 1.1 s.
- M3, `bash .../i4_plant.sh`: a literal `re.compile(r"...")` second copy of postmerge.py's DISPOSED grammar
  gives unregistered 0 -> 1 (FIRES).
- M4: FINDING D14-k2-D3. The same grammar as a module constant gives 0, and through re.split gives 0.
  252 of 1750 Python re.* sites carry a pattern discovery cannot read. 5 live shared grammars escape (2 of
  them archscore red-team plants); widening PY_RE leaves 2.
  Enumerator: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/D/i4_grammar_forms.py`.
- M5: in the governance.yml wave-script job, 36.5 s of agreement (77 s with the Python readers) at load1 20.
  `--only discovery` alone takes 1 s, so an AST extractor costs seconds.

### I5 (docs drift stale against code), barrier `tests/doc_claims.py` (tests.yml gate, tests/run.sh:635)
- M2: `python3 tests/doc_claims.py`: ALL 475 checks PASSED, rc 0, 718.8 s at load1 17.
- M3, `bash .../i5_plant.sh`: README 18 -> 19 services gives rc 1, `README.md:880 services: documented=19
  measured=18` (FIRES, 466 s). README 6 -> 7 languages gives rc 1 through the data-src arm (the product
  page's copy of the sentence), 498 s.
- M4: FINDING D14-k2-D4. The language count is held only against the product page's prose, never against
  the catalogs. `prose_count_census` claims no `languages` row (mismatches 0 -> 0 on 6 -> 7, against 0 -> 1
  on services). Tree-side plant (`i5_plant2.sh`, translations/is.json, so shipped_langs=7): no FAIL names
  the README sentence (readme_language_fails=0). rc is 1 only because two catalogue-content arms refuse
  is.json's Danish text; 499 s at load1 14.
  `PYTHONPATH=tests/hastub:tests:custom_components python3 tools/audit/prose_counts_census.py`: seam_rows=261
  nouns=38 refused=19 dead=2, 12.5 s. Nouns with no disposition: bytes, characters, languages, faults, as,
  items, replaces, months, passes, years, and others. The barrier text names only two remaining limits.
- M5: doc_claims takes about 470 to 720 s at load1 12 to 20 (closures.json records 216.7 s). A languages
  shape is one more prose shape, under a second.

### N-structure-blind, barrier `tests/structure.py` (tests.yml gate; arch-score.yml) + census
- M2: `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, rc 0, 115.8 s at load1 19.6. This reading
  overlapped the I1 plant window (16:10). Clean re-take after every plant was reverted: PASSED, rc 0,
  52.0 s at load1 9.5.
- M3: the census run of the base (N-silent-zero M2) plants one member per row in a tree copy, and each moved
  0 -> 1 and was refused: dead_methods, dead_top_level_symbols, name_kept_members, unloaded_package_imports
  and five archscore rows (FIRES).
- M4: FINDING D14-k2-D5. import_cycle_modules reads only relative ImportFrom. A planted cycle reads 3 when
  relative, and 0 as an absolute `from`, an absolute `import`, or importlib.
  Enumerator: `grep -rnE '^\s*(import|from) custom_components\.heatpump_optimizer|import_module\(' custom_components/heatpump_optimizer`
  (2 importlib sites, 0 absolute).
- M5: the structure ratchet takes about 116 s at load1 20 (closures.json: 57 s). Resolving absolute edges
  is an AST pass, under a second.

### N-silent-zero, barrier `field_coverage.mjs --only census` (governance.yml policy-docs)
- M2: `node tools/policy/field_coverage.mjs --only census`: ok, rc 0, 666.3 s at load1 19.5. read=9:
  every census moved by exactly one and was refused.
- M3, `bash .../nsz_plant.sh`: tests/structure.py `dead_symbols = [] and [...]` gives rc 1,
  `BLIND census structure.py dead_top_level_symbols: ... 0 -> 0` and `BLIND census archscore dead_members:
  0 -> 0`, read=7 blind=2, 707 s at load1 11 (FIRES).
- M4: no new finding. The registry arm demands a census only for rows matching
  `/dead|kept|unused|unread|orphan/` in structure_budgets.json and ci_budgets.json. Rows held at budget 0
  with no census: structure import_cycle_modules and coordinator_private_reach; archscore _inlined_bases,
  family_splits, import_cycle_modules and untyped_payload_keys. Of these, import_cycle_modules is shown
  blind to absolute and importlib edges (D14-k2-D5). It is filed under N-structure-blind (the measure is a
  proxy), not here: a census registered with a relative plant would read the row as moving.
  `python3 -c` over all 11 `*_budgets.json` files: liveness-named keys exist only in the two registered
  tables (9 keys, all registered or exempt).
- M5: about 666 s at load1 19, which is most of policy-docs' field_coverage time.

### N-move-stale-path, barrier `tests/entities.py` #2227 arm (tests.yml gate)
- M2: entities.py as a whole was not run: closures.json records 3937 s, and the batch run was stopped at
  its start. The arm's own source, exec'd in isolation by `nmsp_deferred_import.py`, reads policy_files=58,
  cited 2 (dora_keys.py by D13.md, units.py by COMMON.md), both `runs`, faults 0, stale_run 0. 14 s.
- M3: the same harness on a copy of units.py with a module-level import of a missing module gives
  `_sp_faults` 1 (FIRES). Unplanted copy: 0. Pre-fix re-find of R10 D13-s3-01: dora_keys.py at
  aaaac99d17^ gives prefix_dora_keys_faults=2 (`No module named 'd11lib'`, ...).
- M4: FINDING D14-k2-D6. The same import inside a function gives 0 faults. No live instance:
  live_deferred_unresolved=0 over the 2 cited.
  Sweep for live executables that open a moved path (`stale2.py` method: open-site literals in
  non-historical .py that resolve to nothing): 92 hits. All are fallback pairs (old path first, then new)
  or self-test fixture paths. No live escape.
- M5: inside entities.py (about 3937 s whole); the arm itself takes about 14 s in isolation.

### N-vocabulary-drift, barrier roster_sync.py / roster_edit.py self-tests (governance.yml)
- M2: `roster_sync.py --self-test`: 98 checks, 0 failed, 11.2 s. `roster_edit.py --self-test`: rc 0,
  135.9 s at load1 19.7.
- M3: removing `("absorbed", "disposition")` from roster_lib.STAGE_KIND gives roster_sync `98 checks,
  1 failed: every stage the tree's rosters carry is classified (got: {'absorbed': 'wave-r10-groups.json'})`
  (FIRES), 13 s.
- M4: no finding. Local stage copies outside the registry: tools/plan/replan.py:141 LIVE_STAGES (equal to
  roster_lib.LIVE), tools/audit/seat/sweep_gantt.py:52 CLOSED_STAGES {done, rca-done} (narrower than
  roster_lib.CLOSED_STAGES, but masked: replan marks closed groups via roster_lib.is_open, and sweep_gantt
  skips `g.get("done")` first), owed_watch.py:70, ledger.py:125/678.
  Enumerator: `grep -rnE "STAGES\s*=|KNOWN_STAGES" --include=*.py --include=*.js --include=*.mjs tools .claude`.
  None is a writer that accepts a word its reader cannot close.
- M5: about 11 s plus 136 s in governance.yml.

### R9-ROW-STALE, barrier record_row.py modified_lines/_rewrite_refusal + delivery_status.py open_anchored
- M2: `record_row.py --self-test`: all passed, 3.0 s. `tests/delivery_status.py`: OK, 1 rowed, 3 pending,
  0 overdue, 1.9 s.
- M3: `modified_lines` forced to None (the pre-#2176 refusal) gives `2 self-test check(s) failed: automerge:
  a generated open->merged rewrite passes; ... roster suffix passes` (FIRES).
  `row_plant.py`: `open_anchored` patched to False changes entities.py's fixture states from rowed,pending
  to rowed,rowed, which entities.py:32398's null-control check refuses (FIRES).
- M4: no finding. The reporter arm's only pin is in entities.py (grep `open_anchored|stale_open` hits only
  delivery_status.py), so it is exercised only in the full gate script.
- M5: record_row self-test about 3 s in governance.yml; the delivery_status pin sits inside entities.py.

## Gaps (not_reached, with reasons)
- Pre-fix re-finds were run for I1 (R9 D14-s5-02) and N-move-stale-path (R10 D13-s3-01) only. The other
  eight classes rely on their one-line baseline plant, which re-introduces the pre-fix shape: I2 Python
  child, I3 unregistered check, I4 literal copy, I5 count edit, NSB/NSZ census plants, NVD dropped stage,
  ROW pre-#2176 refusal and open_anchored off.
- entities.py whole-run reading (N-move-stale-path M2, R9-ROW-STALE reporter pin): 3937 s recorded,
  stopped. The arm was driven in isolation instead.
- I2 node-child trace of entities.py (3937 s record) and closure.py: not traced.
- I3 M4: dispositions of the 151 workflow programs outside the derived set.
- N-silent-zero M4: the other zero-budget rows (coordinator_private_reach, untyped_payload_keys,
  _inlined_bases, family_splits) were not planted.

## Sub-seat E
# D14 round 12, group E: coverage

Worktree `/home/user/wt-E`, baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, `PYTHONPATH=tests/hastub`.
Harnesses are under `dev/audit/rounds/round12/D14/E/` (untracked, nothing committed). Plants ran in throwaway
`git clone --shared` copies of the baseline in the scratchpad (`plant`, `plant2`, `plant3`, `plant4`). The
topic_grammar plant was the exception: it ran in wt-E for about 1 s, then `git checkout --` reverted it. wt-E
ends with only `dev/audit/rounds/round12/` untracked.

Every wall time below is **provisional**. The box was shared, and load1 rose from 0.3 to 24 during the session.
Each time is quoted with the load1 at its end. No GitHub or Actions API was read, so every `--fetch` arm and
every detector that needs the API is a gap.

Exposure: I read the ledger's earlier instances (allowed for D14), plus the RCA documents
`R10-RCA-PREPR-DARWIN-SELFTEST.md` and `r10-relay-handoff-starvation.md` (header only).

Findings, in `E.jsonl`:
- E1: N-provisional-gate-red-read-final. `record_row` reads a deferring gate red as final.
- E2: N-host-platform-unrun. No rule covers the planted-HOME shim instance or `sed -i` without a suffix.
- E3: N-host-platform-unrun. Lines already on main are never judged. There are live padded-wc compares in the `bus.sh` and `pr_args.sh` self-tests.
- E4: R10-TOPIC-FAMILY. `replan.production_groups_since` uses a prefix join.
- E5: N-livehead-operator-cancel. `ci_probe.py cancel` checks neither the head nor the namespace.

---

## N-silent-stop (detector)

**M2 (baseline run).** `python3 tools/audit/seat/pulse.py --self-test`: rc 0, 70 checks, 0 failed, 2.61 s, load1 0.36.
A live `pulse.py` run needs `gh`, and `pulse_replay.py --since/--until` needs a full clone plus `gh` for the PR
list. Both are gaps (no GitHub).

**M3 (plant).** In `judge_opener`, `if now - h * 3600 > last:` was changed to `if False:`. Result: `pulse self-test: 68 checks, 2 failed`,
rc 1. Re-finding an instance (the 10-16..10-21 stops) needs `pulse_replay` and `gh`, so it is a gap.

**M4 (sweep).** `git grep -n "pulse\.py" -- .github tools ':!tools/audit/seat/pulse.py' ':!*.md'`. The only
live invocation is the beatd row (`tools/audit/seat/beat_jobs.py:87,583`, `pulse [300]`). CI runs only
`--self-test` (`governance.yml:1263`), and no scheduled workflow runs pulse.py.

beatd is a host daemon. The class's own mechanism is "the only watchdog runs on the host it watches", and the
detector has the same property: if the host stops, the pulse row stops with it. I recorded this as a lead
(owner: orchestrator / R10-RCA-ORCH-CONTINUITY). It is not a finding: the class has no barrier that could fail,
and grep output is not a harness number.

**M5 (location and cost).** The detector is a beatd row, and its self-test is in governance instrument-self-tests.
The self-test costs 2.6 s (load1 0.36).

## N-body-lint-bounce (barriered)

**M2 (baseline run).** `bash tools/pr/prepr.sh --body-check <body>` on the body of `origin/handoff-body/r11-friction-rca-1219`
at the baseline took 10 s (load1 about 15). Every arm ran. pr-body refused, correctly, with "--paths-file is
empty", because the worktree HEAD equals origin/main and so the diff is empty. carry, preflight, figures and
ref_privacy all printed ok.

**M3 (plant and re-find).**
- `python3 -I tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r11-roster check --body`:
  - The real body gives `2 routed, 0 unrouted, 0 bad destination(s)`, rc 0.
  - With one Forward-carry line re-planted as `Carry: R11-NO-SUCH-GROUP`, it gives `1 routed, 0 unrouted, 1 bad destination(s)`, rc 1.
- The five listed instance commits (ae1b71ed, 0854e390, 8f8ed571, d19baa85, bf227ff6) are not in the local
  object store, so re-finding them is a gap.

**M4 (sweep).** `git grep -n -E "refs/heads/handoff-body" -- tools .claude/workflows .github` with push sites
filtered. The only production writer of `handoff-body/*` is `body_push.sh:182`; every other site is a self-test
fixture. One shape was not demonstrated: `body_push.sh:292-293` skips the body check when origin holds no
`handoff/<topic>` (a "result"). A body pushed before its code is therefore published unlinted.

**M5 (location and cost).** `body_push.sh` runs `prepr.sh --body-check` (10 s, load1 about 15). Its pin sits in the
prepr self-test (not run: about 386 s or more under load).

## N-train-only-predicate (barriered)

**M2 (baseline run).** `python3 tools/policy/budget_raise_gate.py --self-test`: rc 0, 305 checks, 0 failed, 9.6 s, load1 7.06.

**M3 (re-find).** `--check-body` over `tools/policy/fixtures/policy-rot/prepr/raise/recorded/*.md`, which are
the five recorded instance bodies:
- c6c8fee16: rc 1 (Payments tried)
- 9b5742049: rc 1 (Payments tried)
- 84e2aaf66: rc 1 (Architecture score)
- f2b98c1df: rc 1 (Architecture score)
- 8f564875d: rc 0 (the null)

This matches the ledger.

**M3 (plant).** In the clone, the `policy_lint.mjs:7527` call was changed to `if (false && raise)`. Then
`node tools/policy/policy_lint.mjs --self-test` gives rc 1 with `FIXTURE VACUOUS: the raise-justification arm on prepr/raise/bare-payments.md drew 0 error(s)`
(310 s, load1 21.4). The baseline run is rc 0, `FIXTURE ok: 97 error(s) hold 285 pins`, 217 s, load1 23.7.

**M4 (sweep).** I grepped for title and body predicates in `merge_train.py`. The train-only reads are
`preflight.sh` on the title (`merge_train.py:4053-4056`) and the raise justification, which is now barriered.
pr-contract runs `preflight.sh` on the body only (`pr-contract.yml:443`, `/tmp/pr-body.md`), so the title
predicate is still train-only. The ledger already names this member, with 0 instances. Nothing new was found.

**M5 (location and cost).** `policy_lint --pr-body` runs it in pr-contract, prepr step 7 and body_push, at about 0.1 s
per `--check-body`. The pin is in the policy_lint self-test (217 s under load).

## N-livehead-operator-cancel (detector)

**M2 (baseline run).** `python3 dev/audit/harnesses/livehead_cancels.py --selftest`: rc 0, `selftest: ok`, 0.22 s,
load1 0.36. The `--fetch` arm, and so the instance re-find (#3241 / #3232 attempts), is a gap (no API).

**M3 (plant).** `attribute()` was changed to always return `@github-actions[bot]`. Result: `selftest: FAILED`, rc 1.

**M4 (sweep).** `git grep -n -E "runs/[^ ]*/cancel|gh run cancel" -- tools .github .claude/workflows` finds three
cancellers:
- `cancel_superseded.py`: carries the live-head rule.
- `ci_pause.py`: a deliberate, logged pause at the live head (the countermeasure).
- `ci_probe.py cancel`: no head or namespace check. This is **finding E5**.

**M5 (location and cost).** The detector runs by hand only. Neither CI nor beatd runs its self-test
(`git grep livehead_cancels -- .github` prints nothing).

## N-relay-handoff-starvation (detector)

**M2 (baseline run).**
- `python3 -I dev/audit/rca/relay_handoff_lag.py --self-test`: rc 0, 1.03 s, load1 0.36.
- Live run, refs only, against the local remote-tracking refs:
  `python3 -I dev/audit/rca/relay_handoff_lag.py --repo . --since $(( $(date +%s) - 14*86400 ))` gives rc 1,
  `late=9 limit=15m` over 12 carried handoffs (the 314 local handoff refs over 14 days), 6 s. The largest lag
  is 200 min (r11-d0-guess-energy-seed). Caveat: lag is measured from the handoff commit's committer date, not
  the push time, so a handoff committed long before its push reads as late.

**M3 (plant).** The `uncarried` branch was dropped (`if False:`). The self-test raises `ValueError: min() iterable argument is empty`, rc 1.

**M4 (sweep).** The detector's own join (`fix/<topic>` or `fix/<topic>-pr`) is a hand-rolled topic relation, not
topic_grammar. It is covered in the R10-TOPIC-FAMILY enumerator below.

**M5 (location and cost).** Run by hand only, with no CI step.

**Lead.** The ledger says to reopen on a fourth instance, and a fourth instance owes a barrier decision. The 9
LATE readings in the last 14 days of local refs are candidates, not verified instances, because of the caveat above.

## R10-TOPIC-FAMILY (barriered)

**M2 (baseline run).** `python3 tools/audit/seat/topic_grammar.py --self-test`: rc 0, ok, 0.096 s, load1 0.36.

**M3 (plant).** `PART = r"(.+)-p\d+"` was changed to `-p?\d+`, which makes a bare `-<N>` a member. Result:
`topic_grammar self-test: FAILED`, rc 1. After the revert: ok. Re-finding the instances (P363, P370, P376) is a
gap: they are proposal ids with no pre-fix sha named in the ledger.

**M4 (enumerator).** The command:

```
git grep -n -E 'removeprefix\(.fix/|removesuffix\(.-pr|\$\{[a-z_]+#fix/\}|\$\{[a-z_]+%-pr\}|-p\\d|-p\[0-9\]|Merge pull request #|replace\(/\^fix\\/|handoff/\(|fix/\(' -- tools .github .claude/workflows ':!*fixtures*' ':!*.json' ':!*.md' | grep -v -E '_selftest|self_test|mutants'
```

It prints 128 lines across 20 files. Files that never import topic_grammar include:
- `replan.py` (12 lines): **finding E4**, demonstrated.
- `review_strength.py` (11): the same pattern, not separately demonstrated.
- `flow_metrics.py`, `orchestrator_tick.py`, `stamp.py`, `agreement*.{mjs,py}`, `policy_lint.mjs`,
  `merge_throughput.py`, `machinery_ratchet.py`, `fold_ledger.py`, `record_row.py`,
  `dependabot-automerge.yml`: not reached (each needs a read of whether it joins across a part rename).
- `relay_handoff_lag.py`: a fix/ join, outside tools/.

**M5 (location and cost).** The grammar's self-test is in governance (`governance.yml:1100`) and pr-contract.yml:120,
at 0.1 s.

## R10-SELFTEST-RED-INTRODUCED (barriered)

**M2 (baseline run).** `python3 tools/audit/seat/merge_train.py --self-test`: rc 0, 952 checks, 0 failed, 212 s,
load1 9.47. `merge_train.py introduced <head> --base` reads the head's check runs and job steps from the API,
so it is a gap. Re-finding the instances (#3361 825f549270, #3425 c93903f075) needs the API too, so it is also a gap.

**M3 (plant).** In `introduced_at`, `names = introduced_reds(hs, unreached)` was changed to `names = []`. Result:
`merge_train self-test: 952 checks, 13 failed`, rc 1, 331 s, load1 19.8. One of the failing checks is
`FAIL introduced_cmd: rc 1, one INTRODUCED line per step...`.

**M4 (sweep).** The readers of instrument-self-tests reds outside classify and review_packet: `orchestrator_tick`
routes the drift red, and `ci-watch` uses classify. Nothing new was found. The class's own scope is a job in no
required set, read only by classify, review_packet and fix-review.

**M5 (location and cost).** `merge_train.classify --pr` is local (bus/dispatch/review wait), and its self-test is
in governance at 212 s (load1 9.5).

## N-provisional-gate-red-read-final (barriered)

**M2 (baseline run).** The same `merge_train.py --self-test` run: 952/0 (the P436 barrier arms pass).

**M3 (plant).**
`merge_train.blind_sites({orchestrator_tick.py: src + "def planted(latest, req): return merge_train.classify(latest, req, merge_train.FINAL)"})`
reports `orchestrator_tick.py:6134 planted classify(.., FINAL)`. The baseline reports `[]`. On `record_row.py`
it also reports `[]`: record_row never calls classify, so the barrier cannot see it.

**M4 (enumerator).** The command:

```
git grep -l -E "statusCheckRollup|check-runs|check_runs|gh pr checks" -- tools .claude/workflows | grep -v fixtures | xargs grep -L -E "classify\(|gate_busy|gate_deferred|CLASSIFY"
```

This lists gate-conclusion readers outside the barrier:
- `record_row.py`: **finding E1**.
- `churn_guard.py:388-397`: its check_reds counts a red `gate` at a main merge while the code run is unfinished. Enumerated, not demonstrated.
- `body_patch.sh:136-138`: drops `gate` by name. Guarded.
- `agy_cloud_admin_merge.py:139-158`: gate is in AGGREGATE_CHECKS, so pending is covered. Guarded.
- `ci-watch.sh:334-339`: its gate_deferred calls classify. Guarded.
- The `.claude/workflows/web-*.js` files have no conclusion compare. Not applicable.

**M5 (location and cost).** The barrier is a run-time check inside classify, pinned in the merge_train self-test (212 s).

## R10-SELFTEST-TABLE-SHRINK (barriered)

**M2 (baseline run).** `python3 -I tools/ci/selftest_scope.py --self-test`: rc 0, 185 checks, 0 failed, 26.6 s,
load1 12.5. `check` and `precheck` need traces or a measured run (`record` runs the job's steps), so they are a
gap at this cost.

**M3 (re-find).** `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/E/shrink_refind.py`:

| merge | read entries dropped as merged | dropped under today's `union_record` |
|---|---|---|
| #3409 (0c868b7d2f) | 659 (ledger: 660; flag kinds are not counted) | 0 |
| #3419 | 8 | 0 |
| #3506 | 10 | 0 |
| null (a non-table merge) | 0 | 0 |

With `--perturb` (plain replacement), the dropped counts are 659 / 8 / 10 again.

**M3 (plant).** `union_record` was changed to `entries[sid] = m`. Result: `selftest_scope self-test: 185 checks, 3 failed`, rc 1, 30 s, load1 20.

**M4 (sweep).** The other measured tables are `tests/closures.json` and `tests/case_closures.json`.
`tests/case_select.py:857 record` replaces a script's whole entry by design (design 708c6fc7, "never a union").
That is the same re-record-at-a-stale-base exposure, but it is in tests/, outside this sweep's dirs, so it is a
lead for the tests/ gate owner. Nothing else was found in tools/.

**M5 (location and cost).** `union_record` and `absorb_entries` run in `record`/`absorb`, and their pin is in the
selftest_scope self-test (26.6 s), plus `selftest_scope_mutants.sh` (not run).

## R11-SELFTEST-TABLE-ADDITIONS (barriered)

**M2 (baseline run).** `python3 -I tools/audit/seat/selftest_absorb.py --self-test`: rc 0, 112 checks, 0 failed, 19.6 s, load1 13.6.

**M3 (plant).** In `window()`, `if st == "clean"` was changed to `if st != "red"`, so owed runs are no longer
absorbed. Result: `112 checks, 4 failed`, rc 1, 28 s, load1 24.6. Re-finding the instances (17 hotfix PRs) needs
the CI artifacts, so it is a gap.

**M4 (sweep).** The only absorbed table is selftest_closures.json. For the tests/ tables see the lead under
TABLE-SHRINK. Nothing new was found.

**M5 (location and cost).** The barrier is the `selftest-absorb.yml` workflow on main (post-merge, not in the PR
gate). Its self-test is in governance (`governance.yml:1455`) at 19.6 s.

## R11-SELFTEST-LIVE-CAP-RACE (barriered)

**M2 (baseline run).**
- `python3 -I tools/audit/check_scopes.py --repo . --self-test`: rc 0, `SELF-TEST passed`, 335 s, load1 12.9.
  Inside it, `default invocation: live rc=0` is read on the hermetic caps.
- The detector, the default invocation `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`, gives rc 1
  in 57 s (load1 11.7). It reports `over ledger.max_units 4500` for D5 s5 (4551) and s8 (5008), and for D6 s1
  (4758), s2 (5055) and s3 (5114).

This is the detector working: the baseline tree is over the committed cap in five seats. The barrier also holds:
the self-test stays green against that live breach.

**Lead.** A Prepare at this baseline would refuse D5 and D6 (owner: the scopes.json / D5 and D6 seat cut). I did
not verify how round 12 was dispatched despite this.

**M3 (plant).** In the clone, `committed, scopes = scopes, hermetic_caps(...)` was changed to `scopes, scopes`,
which makes the self-test read the committed caps. Result: `SELF-TEST FAILED`, rc 1, 790 s, load1 19.1. The failing arms are `ledger arms: live False ... D5 at its cap False` and `default invocation: live rc=1`. This shows the barrier is what keeps the live breach out of the self-test.

**M4 (sweep).**
- `dev/audit/harnesses/owner_only_channel.py`, the SCOPES arm, run at baseline: rc 0, `RESULT arms=48 failed=0`, `OWNER-ONLY CHANNEL HELD`, 312 s, load1 19.1. The SCOPES arm stays green against the live over-cap seats, so the barrier holds.
- `git grep -n -E "(_budgets\.json|max_units|scopes\.json|_caps?\.json)" -- 'tools/**/*.py' 'tools/**/*.mjs' 'tools/**/*.sh'`
  matches 20 files. The self-tests among them that read a committed cap against a live-tree sum:
  - `budget_raise_gate`, `machinery_ratchet` and `structure.py`: per-PR ratchets, graded per diff by design.
  - `finder_overlap.py`: reads scopes.json membership, not caps.
  - `check-wave-script.mjs`: not reached.

**M5 (location and cost).** The barrier is in the check_scopes self-test (335 s under load), and the cap is read
at audit-find Prepare (57 s).

## N-host-platform-unrun (barriered)

**M2 (baseline run).**
- `python3 -I tools/audit/seat/shell_hazard.py --self-test`: rc 0, ok, 0.43 s, load1 4.8.
- `--check --base HEAD` (default base origin/main): rc 0, 0.06 s.

**M3 (plant and re-find).** `bash dev/audit/rounds/round12/D14/E/shell_hazard_reach.sh`, which commits each line in
a throwaway clone and runs `--check` (18 s):
- Of the three instance lines, it refuses 2. wc-compare #3455 is refused, wc-stub 1386441425 is refused, and the
  planted-HOME python3 shim (cb5512741638) is **not** refused: **finding E2**.
- The two repaired lines give 0 refused (the null).

**M4 (enumerator).**
- `hazards()` over every tracked `*.sh` file (45 under tools/, 121 elsewhere) gives 5 wc-compare sites: `bus.sh:1479,1482`,
  `pr_args.sh:1965`, and `prepr.sh:2733,2734` (deliberate stub asserts). It also gives 136 early-pipe sites,
  which are another class's rule. `--check` sees none of them: **finding E3**.
- `host_wc_line.sh`: pad_false 2 of 2, gnu_false 0 of 2, and with `--fixed`, 0 of 2.
- `host_wc_pad.sh bus` runs the whole bus.sh self-test under a padding wc. GNU: 0 FAIL. Pad: 1 FAIL
  (`dispatch under the current HPO_SEAT_GEN records as before (null control)`). 902 s for both passes, load1 20.3.
  The repaired run in the clone (bus.sh:1477/1479/1482 with `| tr -d ' '`): GNU 0 FAIL, pad 0 FAIL, 907 s, load1 10.5. The perturbation moves 1 to 0.
- `host_wc_pad.sh pr_args`: 1802 s, load1 13.2. The pad-only FAIL line is the `host_refusal: two host refusals measured at once ...` arm, which is the pr_args.sh:1965 compare. The GNU pass also failed one different arm, which is load-sensitive, so the counts read 1/1. The harness now prints the GNU-only lines and counts pad-only by set difference; re-run it on a quiet box.
- GNU-only userland outside every rule, from
  `git grep -n -E "sed -i[^a-zA-Z]|stat -c|readlink -f|grep -[a-zA-Z]*P|\btimeout [0-9]" -- 'tools/*.sh' 'tools/**/*.sh'`:
  - `sed -i` with no suffix: `pr_args.sh:978,1080,1124,2216` (self-test mutant arms) and `ancestry_calls.sh:27`.
  - `timeout N` in self-tests: `prepr.sh:4544,4551,4567`, `tick_loop.sh:347,353`, `ci_supersede.sh:61`.
    Stock macOS has no `timeout`; whether the seat has coreutils is unverified.
  - `readlink -f`: `cloud-setup.sh:80` (cloud only).
  - `stat -c`: `prepr.sh:1507`, which falls back to `stat -f`.
- The barrier's scope glob is `tools/**/*.sh` only. The 121 tracked `.sh` files outside tools/ (`.claude/hooks`,
  `dev/audit/harnesses`) have 0 wc-compare sites.

**M5 (location and cost).** The barrier is prepr.sh step 3f8, which is local, at about 0.06 s per check. Its
self-test is in governance (`governance.yml:853`) at 0.43 s.

---

## Gaps

- Everything that needs the API, each skipped and recorded:
  - the `--fetch` arms (livehead_cancels)
  - a live `pulse.py` run and `pulse_replay`
  - `merge_train.py introduced` at real heads
  - the selftest_scope check/precheck traces
  - re-finding the instances of N-livehead, R10-SELFTEST-RED-INTRODUCED, R11-SELFTEST-TABLE-ADDITIONS and N-silent-stop
- Instance commits that are not in the local object store: the five N-body-lint-bounce body commits, and the
  N-train-only-predicate handoff-body shas. The recorded copies were used instead.
- The prepr.sh full self-test was not run (it needs 386 s or more and a quiet box).
- The `selftest_scope_mutants.sh` run was not done.
- The real-history replay of E4 needs the round roster ref, which `roster_lib.default_roster_ref` could not
  resolve offline. Only fixture subjects were run.
- In the enumerators, every file marked "not reached" above.
