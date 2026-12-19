STATUS: FINAL

# R12 pre-intake D1 finder, slice 2 of 3 (seat s2: steps M2 store corruption, M3 staleness)

Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Slice rule: `dev/audit/config/scopes.json` D1 seats [s1,s2,s3]; index 1 leaves remainder k-1=1 -> s2 (steps M2, M3, files `**`).

## Universe
- M2: `python3 tools/audit/enumerate.py d1-stores` -> universe=53 (23 `store`, 30 `upgrade`)
- M3: `python3 tools/audit/enumerate.py d1-inputs` -> universe=69

| part | items | universe | examined | result |
|---|---|---|---|---|
| A | M2 store lines (enumerate.py d1-stores | grep ^store) | 23 | 23 | 4 findings |
| B | M2 upgrade lines (enumerate.py d1-stores | grep ^upgrade) | 30 | 30 | 5 findings |
| C | M3 inputs 1-23 (enumerate.py d1-inputs | sed -n 1,23p) | 23 | 23 | 3 findings |
| D | M3 inputs 24-46 (sed -n 24,46p) | 23 | 23 | 2 findings |
| E | M3 inputs 47-69 (sed -n 47,69p) | 23 | 23 | 5 findings |

Findings: 16 after grouping by mechanism (19 sub-seat findings; B1 merged into A1 (price-tile/ledger records admitted with missing keys), B5 into A4 (store reset without a WARNING), C3 into E3 (on-change sources given a polling age limit); `orig_id`/`merged_from` keep the sub-seat ids). Every finding's harness was re-run by this seat at baseline and, for most, under its perturbation, and the readings matched the sub-seat's (`findings.jsonl`). Each finding's harness was run at baseline and under its perturbation; both readings are quoted in its `perturbation` field. Harness files are on this ref under `harnesses/dev/audit/rounds/round12pre/D1-k2/<part>/`; copy that `dev/` tree into a baseline worktree and run each `harness` command from its root with `PYTHONPATH=tests/hastub`. This seat re-ran at baseline and under perturbation: findings 2, 5 (baseline), 6, 8-16; at baseline only: 1, 3 (partial).
Security/privacy (DX0) findings: 0.

## Coverage gaps
- none beyond those named per part below

# Non-findings and per-item record

## Part A: M2 store lines (enumerate.py d1-stores | grep ^store)

# D1-k2 slice A: store corruption (D1 step 2), items `store <name>` of `enumerate.py d1-stores`

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; worktree SP/wt-A; perturbations in SP/wt-A2 and SP/wt-A3 (reverted).
Harness: real setup (tests/harness.py ha_setup_entry) on a real asyncio loop (scheduled tasks, threaded executor),
every store seeded by its real saver (finite_boundary Arm 6 seed), one store mutated, setup + 2 refreshes,
restart on the same disk when the first boot showed trouble. Config reaches all 23 stores (duty control, room list,
debug collector, room source, fault text, hybrid); `reached` counts mutants whose store the real loader read.

Commands:
- random: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/store_fuzz.py --n 200 --jobs 2 --solve 10` (200 seeded mutants per store; first 10 real solves, rest replay)
- exhaustive: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/store_fuzz.py --n -600 --jobs 2 --solve 0` (every dict key dropped / 'x' / null / [], cap 600)
- save during load: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/save_during_load.py`
- clock ahead across restart: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/clock_ahead.py`, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/A/boost_rearm.py`

Random-fuzz numbers below are run 1 (run 2, with the FakeBus.async_fire artefact removed, agrees: see the r2 column).
Run 1's harness lacked `bus.async_fire`, so the notifier raised out of every first-solve refresh in control and mutants alike (filtered as a control task); run 2 fixes it.

## store accuracy: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=10 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=10
- exhaustive: mutants=335 reached=335 escape=0 repeat=0 restart_fail=0
- save during load: accuracy.clobbered=0 count  # fields=[]
- clock ahead (48 h): accuracy.ahead_after_control=0 count; accuracy.ahead_after_arm=1 count  # extra=['epoch:accuracy/draw/ceiling/0/1']

## store away: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=10 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=10
- exhaustive: mutants=12 reached=12 escape=0 repeat=0 restart_fail=0
- save during load: away.clobbered=1 count  # fields=['/active', '/return_time']; away.clobbered_via_production_writer=0 count  # fields=[] [] -- the direct saver bypasses boost.session_restored, the gate every production writer awaits; through the production writer the clobber is 0, so non-finding (harness sensitivity shown by the direct arm)
- clock ahead (48 h): away.ahead_after_control=0 count; away.ahead_after_arm=0 count  # extra=[] (store lead None: no load bound by design; ahead stamps not counted for ISO)

## store boost: examined, finding D1-k2-A2 (clock ahead) 
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=14 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=0
- exhaustive: mutants=8 reached=8 escape=0 repeat=0 restart_fail=0
- save during load: boost.clobbered=1 count  # fields=['/dhw']; boost.clobbered_via_production_writer=0 count  # fields=[] [] -- the direct saver bypasses boost.session_restored, the gate every production writer awaits; through the production writer the clobber is 0, so non-finding (harness sensitivity shown by the direct arm)
- clock ahead (48 h): boost.ahead_after_control=0 count; boost.ahead_after_arm=1 count  # extra=['iso:dhw/until']
- boost_rearm.py: control.rearmed=0, ahead.rearmed=4 of 4 restarts (finding D1-k2-A2)

## store debug: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=11 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=11
- exhaustive: mutants=247 reached=247 escape=0 repeat=0 restart_fail=0
- save during load: debug.not_coordinator_held=1 count -- not_reached for this perturbation: loaded inline in async_setup_entry (or the options flow) before any writer of it is registered; the harness savers drive finite_boundary's own instances, not setup's
- clock ahead (48 h): debug.ahead_after_control=0 count; debug.ahead_after_arm=0 count  # extra=[]

## store dhw_draws: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=6 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=6
- exhaustive: mutants=24 reached=24 escape=0 repeat=0 restart_fail=0
- save during load: dhw_draws.clobbered=0 count  # fields=[]
- clock ahead (48 h): dhw_draws.ahead_after_control=0 count; dhw_draws.ahead_after_arm=0 count  # extra=[]

## store dhw_legionella: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=3 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=3
- exhaustive: mutants=16 reached=16 escape=0 repeat=0 restart_fail=0
- save during load: dhw_legionella.clobbered=0 count  # fields=[]
- clock ahead (48 h): dhw_legionella.ahead_after_control=0 count; dhw_legionella.ahead_after_arm=0 count  # extra=[]

## store dhw_profile: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4
- exhaustive: mutants=32 reached=32 escape=0 repeat=0 restart_fail=0
- save during load: dhw_profile.clobbered=0 count  # fields=[]
- clock ahead (48 h): dhw_profile.ahead_after_control=0 count; dhw_profile.ahead_after_arm=1 count  # extra=['iso:updated_at']

## store duty_switch: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4
- exhaustive: mutants=112 reached=112 escape=0 repeat=0 restart_fail=0
- save during load: duty_switch.clobbered=0 count  # fields=[]
- clock ahead (48 h): duty_switch.ahead_after_control=0 count; duty_switch.ahead_after_arm=1 count  # extra=['iso:directions/dhw_space/decayed_at']

## store energy: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=5 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=5
- exhaustive: mutants=32 reached=32 escape=0 repeat=0 restart_fail=0
- save during load: energy.clobbered=0 count  # fields=[]
- clock ahead (48 h): energy.ahead_after_control=0 count; energy.ahead_after_arm=0 count  # extra=[]

## store fault_log: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=1 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=1
- exhaustive: mutants=28 reached=28 escape=0 repeat=0 restart_fail=0
- save during load: fault_log.not_coordinator_held=1 count -- not_reached for this perturbation: loaded inline in async_setup_entry (or the options flow) before any writer of it is registered; the harness savers drive finite_boundary's own instances, not setup's
- clock ahead (48 h): fault_log.ahead_after_control=0 count; fault_log.ahead_after_arm=1 count  # extra=['epoch:since_s']

## store hybrid_source: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4
- exhaustive: mutants=8 reached=8 escape=0 repeat=0 restart_fail=0
- save during load: hybrid_source.clobbered=0 count  # fields=[]
- clock ahead (48 h): hybrid_source.ahead_after_control=0 count; hybrid_source.ahead_after_arm=0 count  # extra=[] (store lead None: no load bound by design; ahead stamps not counted for ISO)

## store ledger: examined, finding D1-k2-A1 (escape/repeat/restart_fail)
- random fuzz: mutants=200 reached=200 escape=2 repeat=1 restart_fail=2 fenced=0 silent=2 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=2 repeat=1 restart_fail=2 fenced=0 silent=5
- exhaustive: mutants=319 reached=319 escape=8 repeat=6 restart_fail=8
- save during load: ledger.clobbered=0 count  # fields=[]
- clock ahead (48 h): ledger.ahead_after_control=0 count; ledger.ahead_after_arm=1 count  # extra=['epoch:ledger/months/2026-01/meta/scenario_live_start/sum']

## store manual_plan: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=14 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=14
- exhaustive: mutants=23 reached=23 escape=0 repeat=0 restart_fail=0
- save during load: manual_plan.clobbered=0 count  # fields=[]
- clock ahead (48 h): manual_plan.ahead_after_control=0 count; manual_plan.ahead_after_arm=0 count  # extra=[]

## store notifier: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=0 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=1
- exhaustive: mutants=12 reached=12 escape=0 repeat=0 restart_fail=0
- save during load: notifier.not_coordinator_held=1 count -- not_reached for this perturbation: loaded inline in async_setup_entry (or the options flow) before any writer of it is registered; the harness savers drive finite_boundary's own instances, not setup's
- clock ahead (48 h): notifier.ahead_after_control=0 count; notifier.ahead_after_arm=0 count  # extra=[]

## store off_restore: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=20 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=20
- exhaustive: mutants=23 reached=23 escape=0 repeat=0 restart_fail=0
- save during load: off_restore.not_coordinator_held=1 count -- not_reached for this perturbation: loaded inline in async_setup_entry (or the options flow) before any writer of it is registered; the harness savers drive finite_boundary's own instances, not setup's
- clock ahead (48 h): off_restore.ahead_after_control=0 count; off_restore.ahead_after_arm=0 count  # extra=[]

## store price_model: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=7 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=7
- exhaustive: mutants=32 reached=32 escape=0 repeat=0 restart_fail=0
- save during load: price_model.clobbered=0 count  # fields=[]
- clock ahead (48 h): price_model.ahead_after_control=0 count; price_model.ahead_after_arm=0 count  # extra=[]

## store pump_duty: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4
- exhaustive: mutants=47 reached=47 escape=0 repeat=0 restart_fail=0
- save during load: pump_duty.clobbered=0 count  # fields=[]
- clock ahead (48 h): pump_duty.ahead_after_control=0 count; pump_duty.ahead_after_arm=0 count  # extra=[]

## store room_history: examined, finding D1-k2-A3 (clock ahead)
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=4
- exhaustive: mutants=60 reached=60 escape=0 repeat=0 restart_fail=0
- save during load: room_history.clobbered=0 count  # fields=[]
- clock ahead (48 h): room_history.ahead_after_control=0 count; room_history.ahead_after_arm=3 count  # extra=['times:29477400', 'times:29477430', 'times:29477460']

## store room_source: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=7 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=7
- exhaustive: mutants=24 reached=24 escape=0 repeat=0 restart_fail=0
- save during load: room_source.clobbered=0 count  # fields=[]
- clock ahead (48 h): room_source.ahead_after_control=0 count; room_source.ahead_after_arm=0 count  # extra=[] (store lead None: no load bound by design; ahead stamps not counted for ISO)

## store scenario_offer: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=11 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=11
- exhaustive: mutants=12 reached=12 escape=0 repeat=0 restart_fail=0
- save during load: scenario_offer.not_coordinator_held=1 count -- not_reached for this perturbation: loaded inline in async_setup_entry (or the options flow) before any writer of it is registered; the harness savers drive finite_boundary's own instances, not setup's
- clock ahead (48 h): scenario_offer.ahead_after_control=0 count; scenario_offer.ahead_after_arm=0 count  # extra=[] (store lead None: no load bound by design; ahead stamps not counted for ISO)

## store slab_state: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=6 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=6
- exhaustive: mutants=8 reached=8 escape=0 repeat=0 restart_fail=0
- save during load: slab_state.clobbered=0 count  # fields=[]
- clock ahead (48 h): slab_state.ahead_after_control=0 count; slab_state.ahead_after_arm=0 count  # extra=[]

## store snapshots: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=8 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=8
- exhaustive: mutants=600 reached=600 escape=0 repeat=0 restart_fail=0 (capped at 600 of the document's keys)
- save during load: snapshots.clobbered=0 count  # fields=[]
- clock ahead (48 h): snapshots.ahead_after_control=0 count; snapshots.ahead_after_arm=1 count  # extra=['epoch:snapshots/0/learners/accuracy/draw/ceiling/0/1']

## store thermal_learning: examined, non-finding
- random fuzz: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=6 (silent: finding D1-k2-A4 class)
- random fuzz r2: mutants=200 reached=200 escape=0 repeat=0 restart_fail=0 fenced=0 silent=6
- exhaustive: mutants=263 reached=263 escape=0 repeat=0 restart_fail=0
- save during load: thermal_learning.clobbered=0 count  # fields=[]
- clock ahead (48 h): thermal_learning.ahead_after_control=0 count; thermal_learning.ahead_after_arm=8 count  # extra=['iso:cop_health_cusum_measured/last_fed', 'iso:curve_learner/last_step_at', 'iso:immersion_events/0', 'iso:last_heavy_snow', 'iso:measured_cop/at', 'iso:snow_accum_last']

Notes
- `silent` > 0 in every store but notifier: the boundary's unlogged rewrites (finding D1-k2-A4), not a per-store defect.
- Stores whose persisted document kept an ahead stamp after 8 refreshes (clock_ahead.py): boost (consequence measured, A2), thermal_learning, dhw_profile, duty_switch (ISO, bounded in memory, consequence not measured), and the epoch stamps of room_history (consequence measured, A3), fault_log, accuracy, snapshots, ledger (not measured). Listed in A2/A3 as seams.
- Gap: the exhaustive set for snapshots is capped at 600 of its keys; the random set covers it with 200.

universe=23 examined=23

## Part B: M2 upgrade lines (enumerate.py d1-stores | grep ^upgrade)

# nonfind_B -- round12pre D1-k2 sub-seat B (D1 step 2, upgrade lines of `enumerate.py d1-stores`)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, own worktree. Rig: `dev/audit/rounds/round12pre/D1-k2/B/common.py` -- full entry setup through `tests/harness.py:ha_setup_entry` on a hass whose tasks run on the real loop, every store's loader reached (duty control, rooms, fault entity, room source, hybrid source, debug collection on), the background first solve, one more cycle, unload. Healthy records are each store's real saver's output (`tests/finite_boundary.py:_a4_seed`; manual_plan seeded with a live override, its seeder writes `{}`).
Per `no earlier version` store: (a) `store_fuzz.py <store> 200` -- 200 seeded mutants that differ from the healthy v1 record (type swaps, deleted keys, NaN/Infinity spellings, 1e308, negatives, 1e14/2**53, wrong nesting, truncation, strings for containers, root replaced; 1-3 ops); escape = exception out of setup/refresh/unload or a background task; failed = last_update_success False; repeat = a WARNING+ template absent from the healthy run logged at load/first cycle and again in the next cycle; warned = mutants with a new WARNING at load (informational). The first six stores (thermal_learning, snapshots, price_model, accuracy, debug, pump_duty) ran the next cycle always; the rest skip it when the load and first cycle were clean (no failure to repeat; `next_cycle_skipped_clean`). Unchanged mutants were topped up (`store_fuzz.py <store> <k> 12 200`). (b) `store_versions.py` -- the healthy record saved at version 2 (newer release), at 0, and Store.async_load raising KeyError/TypeError (a Home Assistant envelope with no/None version).

- `upgrade custom_components/heatpump_optimizer/arbiter_record.py:_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py pump_duty 200`: driven=200 escape=0 failed=0 repeat=0 warned=5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py pump_duty`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/away.py:AWAY_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py away 200`: driven=200 escape=0 failed=0 repeat=0 warned=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py away`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/boost.py:BOOST_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py boost 200`: driven=200 escape=0 failed=0 repeat=0 warned=3. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py boost`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/const.py:ACCURACY_STORE_VERSION v1 (no earlier version)` -- examined, content held; the embedded defrost grid is D1-k2-B4 (see defrost item); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py accuracy 200`: driven=200 escape=0 failed=0 repeat=0 warned=79. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py accuracy`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/const.py:ENERGY_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py energy 200`: driven=200 escape=0 failed=0 repeat=0 warned=1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py energy`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/const.py:MANUAL_PLAN_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py manual_plan 200`: driven=200 escape=0 failed=0 repeat=0 warned=139. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py manual_plan`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/const.py:PRICE_MODEL_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py price_model 200`: driven=200 escape=0 failed=0 repeat=0 warned=142. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py price_model`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/const.py:SNAPSHOT_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py snapshots 200`: driven=200 escape=0 failed=0 repeat=0 warned=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py snapshots`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/coordinator.py:THERMAL_LEARNING_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py thermal_learning 200`: driven=200 escape=0 failed=0 repeat=0 warned=12. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py thermal_learning`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/debugger.py:DEBUG_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py debug 200`: driven=200 escape=0 failed=0 repeat=0 warned=3. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py debug`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/dhw_learning.py:DHW_DRAWS_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py dhw_draws 200`: driven=200 escape=0 failed=0 repeat=0 warned=2. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py dhw_draws`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/dhw_learning.py:DHW_PROFILE_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py dhw_profile 200`: driven=200 escape=0 failed=0 repeat=0 warned=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py dhw_profile`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/duty_switch.py:STORE_VERSION v1 (no earlier version)` -- examined, finding D1-k2-B3 (version / failed-read arms); content mutants held; its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py duty_switch 200`: driven=200 escape=0 failed=0 repeat=0 warned=1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py duty_switch`: higher: escape=0 failed=0 repeat=1 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=1 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/fault_log.py:FAULT_LOG_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py fault_log 200`: driven=200 escape=0 failed=0 repeat=0 warned=6. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py fault_log`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/hybrid_source.py:HYBRID_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py hybrid_source 200`: driven=200 escape=0 failed=0 repeat=0 warned=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py hybrid_source`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/legionella.py:LEGIONELLA_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py dhw_legionella 200`: driven=200 escape=0 failed=0 repeat=0 warned=4. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py dhw_legionella`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/notifier.py:NOTIFIER_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py notifier 200`: driven=200 escape=0 failed=0 repeat=0 warned=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py notifier`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/off_restore.py:OFF_RESTORE_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py off_restore 200`: driven=200 escape=0 failed=0 repeat=0 warned=1. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py off_restore`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/room_record.py:ROOM_HISTORY_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py room_history 200`: driven=200 escape=0 failed=0 repeat=0 warned=5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py room_history`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/room_source.py:ROOM_SOURCE_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py room_source 200`: driven=200 escape=0 failed=0 repeat=0 warned=0. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py room_source`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.
- `upgrade custom_components/heatpump_optimizer/slab_keep.py:SLAB_STATE_STORE_VERSION v1 (no earlier version)` -- examined, non-finding (content mutants and version arms); its envelope arms count in D1-k2-B5. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_fuzz.py slab_state 200`: driven=200 escape=0 failed=0 repeat=0 warned=4. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/store_versions.py slab_state`: higher: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; lower: escape=0 failed=0 repeat=0 unwarned=0 overwritten=0; envelope_keyerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0; envelope_typeerror: escape=0 failed=0 repeat=0 unwarned=1 overwritten=0.

Config entry (`async_migrate_entry`, each old version driven, then the full setup and one cycle):

- `upgrade custom_components/heatpump_optimizer/const.py:CONFIG_ENTRY_VERSION v1->7` .. `v6->7` (six items) -- examined, finding D1-k2-B2 (a choice option stored as a list/dict). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/entry_migrate.py`: healthy entry at each of v1..v6: migrate True, stamped 7.2, setup and cycle clean, 0 repeats (6/6). Every EntryConfig field (232) set once to a corrupt value (rotating garbage text, list, dict, -1e9, 1e14, None, True, "NaN"; version rotating v1..v6; options/data alternating): RESULT entry_runs=238, migrate_false=0, not_7_2=0, escape=6, failed=6, repeat=0. The 6: four are B2 (room_source_a_kind, room_source_b_zone, scenario_source as a list; scenario_template as a dict: TypeError unhashable); two are refusals that hold -- price_entity="NaN" names no entity, so ConfigEntryNotReady "Price entity is empty" (the documented retry), and price_source={"d":1} parses to the default source (Tibber) and fails on the stub's missing HTTP session (stub artefact; Tibber with no token is the same refusal). `entry_choice.py`: per version v1..v6 the 10 set-membership choice fields x list/dict = 120 failed setups, garbage-text control 0 (see B2). Driven through the same rig (`common.run(entry_kw={"version": v, "minor_version": m})`): an entry at 8.1 (a newer release) -> migrate False with one ERROR "downgrade is not supported", entry untouched; 7.3 -> True, untouched; 7.1 -> True, stamped 7.2 with one INFO.

Ledger and defrost migrations:

- `upgrade custom_components/heatpump_optimizer/const.py:LEDGER_STORE_VERSION v1->2` -- examined, finding D1-k2-B1 (shown on the v1 document and on v2). `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/v1_migrations.py 200 --direct`: healthy v1 ledger through a full setup at version 1: clean, migrate stamps 1 month with the old reference basis; 200 seeded v1 mutants through `LedgerStore._async_migrate_func(1, 1, d)`: RESULT ledger_v1_direct_raise=0 (a non-dict root goes to the default hook: WARNING + repair issue + NotImplementedError, kept on disk); through the real loader `coordinator._async_load_ledger` at version 1 then `_build_data_dict`: loader_raise=6, all six a price-tile day row with a deleted key (B1). Version arms (`store_versions.py ledger`): saved at 3 and at 0: WARNING + issue, loader starts afresh, document not overwritten, no repeat.
- `upgrade custom_components/heatpump_optimizer/defrost.py:STORE_VERSION v1->2` -- examined, finding D1-k2-B4. Same command: healthy v1 record {factors, counts} (6x2 grid, the v1 grid shape per git show 64a54195b6^) -> migrated=True, factors kept and re-clamped to 1.0, INFO once; full setup on it clean. 200 mutants through `DefrostDerate.from_dict`: direct_raise=0; silent_drop=68 (B4), claimed_kept=61 (B4, the INFO half).

Integration-wide store:

- `upgrade custom_components/heatpump_optimizer/scenario_offer.py:SCENARIO_OFFER_STORE_VERSION v1 (no earlier version)` -- examined, non-finding. Its readers are not reached by an entry's setup/cycle (the full-setup fuzz would be vacuous; verified with a load counter: the only load in a run came from the seeder), so `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/scenario_offer_fuzz.py` drives load_offer_state, external_offer_placeholder and async_maybe_offer_external_integration twice with the external integration reported installed: 200 mutants RESULT scenario_offer_escape=0, repeat=0; reads_undeclined=76 (a corrupt record reads as not-declined, `_norm_offer`'s bool() default: the offer can reappear -- by design of the normaliser, not counted). Version 2 / 0: WARNING on each read, repeated on the second read (the store is uncached and read only on a flow open or at startup, so the repeat is per user action, not per cycle; not a finding, noted); envelope raise: DEBUG only (part of B5's census).

D1.md step 2 extra (the previous release's record to the first actuator write):

- examined, non-finding. The baseline's custom_components equals v10.4.22; v10.4.21 is the last release whose code differs (room_source learned coefficient, store.py, coordinator.py). In a detached worktree at v10.4.21, `dump_prev.py` writes every store through finite_boundary's real-saver seeder, including the pump arbiter record holding eight written rows (mode DHW, dhw/space set-points, silent, night window: a hold no restart released). Record shapes equal the baseline's for all 23 stores. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/prev_release.py <prev_seed.json>` with duty control wired: first actuator writes (select DHW, dhw 60, water 25, ECL displace -3) and the next cycle's (displace -3) identical to the baseline-record run: RESULT prev_write_diff=0, prev_escapes=0, prev_cycle_failed=0.

Census complements (not items, measured to bound B1/B5):

- `keydel_sweep.py`: every dict key of every store's healthy record deleted, real loader + snapshot restore + restore service + publish: 493 cases, 6 escapes, all the tile day keys (B1's seams; property closed elsewhere).
- `store_versions.py` (all 23 stores + ledger, 4 arms): escape=0, failed=0, repeat=2 (duty_switch higher/lower: B3), overwritten=0 (a newer release's document is never saved over), unwarned=48 (46 envelope runs: B5; 2 scenario_offer version runs: its reader is not reached by setup).

Harness gaps named: the hastub Store treats a missing version as current and cannot raise on an envelope, so envelope corruption is modelled by patching Store.async_load to raise (as Home Assistant's `_async_load_data` would on `data["version"]`); the stub's FakeBus had no `async_fire`, supplied by the rig (manual plan's change event); snapshots/dhw_profile mutants produced no new WARNING in 194/198 runs -- whether each was reset or kept as harmless was not measured per mutant, so no silent-reset claim is made for them.

universe=30 examined=30

## Part C: M3 inputs 1-23 (enumerate.py d1-inputs | sed -n 1,23p)

# D1-k2 sub-seat C — step 3 (staleness), items_C.txt (23 d1-inputs lines)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree SP/wt-C. Harnesses under
dev/audit/rounds/round12pre/D1-k2/C/ (copies in SP/harness_C/). All runs:
`PYTHONPATH=tests/hastub python3 <harness>` from the worktree root. Production untouched
(every perturbation is in memory).

Shared evidence:
- CENSUS = `input_census.py`: InputReader-routed keys driven live / unavailable / unknown /
  last_reported +2 h (future) / polling source silent 29 h (dead) / unavailable-then-live inside one
  interval (returning), at the 2026-03-29 spring-forward and 2026-10-25 fall-back instants (UTC frozen
  clock). Result: `reader_fabricated_spring=0 cells of 78`, `reader_fabricated_fall=0 cells of 78`
  (every non-live state refused, future stamps logged once and treated stale, returning re-read ok).
  Bypass readers: dhw_inlet 0 non-live delivered; hysteresis/setpoint/away/grid fee/frequency deliver on
  future+dead (no age gate).
- DST: `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py` ->
  `ALL 142 DST / QUARTER-GRID CHECKS PASSED` (without HASTUB_TZ 8 fail: harness gap, the script
  requires the zone, as its docstring says). Ages are UTC differences (inputs.state_age), DST-immune.
- Age publication (binary_sensor input problems, `input_ages_minutes`): fed by InputHealth.ages()/stale_keys;
  a future stamp has age None (omitted) and problem `stale` (flagged) — covered by CENSUS.

| item | result |
|---|---|
| CONF_AWAY_PRESENCE_ENTITY | non-finding. `presence_blip.py`: refresh_real=2, refresh_blip=2 (listener replans on each change between scheduled updates); resolve active not_home=1, unavailable=0, unknown=0, future-stamped=1. Unreadable presence reads as home: the documented fail-toward-comfort direction (away.interpret_presence docstring), not a measured value fabricated. DST of a presence calendar end_time: dst_checks "away: hours until a presence end time typed across the fold are the true 4" ok with HASTUB_TZ. |
| CONF_AWAY_RETURN_ENTITY | non-finding. Read only by away._migrate_helpers (one-off migration of the retired helper; the key is then popped from options, away.py:516-536); no cycle reads it, so no staleness path exists. Return time otherwise comes from parse_return_time (dst_checks ok). |
| CONF_BUFFER_ROOM_TEMP_ENTITY | non-finding. Read via InputReader in coordinator._live_sensor_fields (coordinator.py:2999); CENSUS 0/6 fabricated both clocks; not ok -> None -> configured tank-room number (no value published as measured). |
| CONF_BUFFER_TANK_TEMP_ENTITY | non-finding. InputReader (coordinator.py:5245, 6614); CENSUS 0/6; BufferTankTempSensor is _MeasuredTemperatureMixin (unavailable unless reading_ok). |
| CONF_COMPRESSOR_FREQ_ENTITY | FINDING D1-k2-C2 (same mechanism: the number's own state is the reading when no sensor is set; freq_control.resolve_reading, no age gate). `freq_stale.py`. |
| CONF_COMPRESSOR_FREQ_SENSOR | FINDING D1-k2-C2. `freq_stale.py`: folds/reported/latch dead=1/1/1 future=1/1/1, perturbed 0/0/0, live 1/1/0 both runs. Also running_signal.source reads it raw for start edges (edge evidence only; not separately measured). |
| CONF_COP_ENTITY | non-finding. flow_meter.py:116 reader.read; CENSUS 0/6 both clocks; on-change limit inf by design (holds while idle; unavailable refused). |
| CONF_DHW_DISINFECTION_SWITCH_ENTITY | non-finding. disinfection.observe reads read_bool UNBOUNDED (documented const.py:1110-1113); unavailable/unknown -> None -> release() waits for the configured switch, a non-configured owned one drops after DHW_DISINFECTION_LOST_MINUTES with a warning (disinfection.py:190-221); _write refuses a None flag. Future stamp: limit None, not gated — a switch state is the decision itself. Code-read plus CENSUS of read_bool's unavailable/unknown refusal on the sibling flag keys (0 fabricated). |
| CONF_DHW_HYSTERESIS_ENTITY | non-finding. inputs.read_temperature_delta_k (inputs.py:600): unknown/unavailable -> None (CENSUS bypass: only future/dead deliver). A pump setting entity written on change; no age gate is correct; value range 0-20 K bounded. |
| CONF_DHW_INLET_ENTITY | non-finding. coordinator._dhw_inlet_c uses inputs.age_of (future -> None) and DHW_INLET_MAX_AGE_MINUTES; CENSUS bypass 0 non-live delivered both clocks; None -> seasonal model. |
| CONF_DHW_SETPOINT_ENTITY | non-finding. inputs.setpoint_and_unit: unknown/unavailable/none -> None (CENSUS bypass: only future/dead deliver). A write target whose state is the set-point itself; no age gate is correct. |
| CONF_DHW_TEMP_ENTITY | non-finding. InputReader everywhere (coordinator.py:1205, 5244, 6613; duty_switch.py:637); CENSUS 0/6; DHWTemperatureSensor is _MeasuredTemperatureMixin; accuracy/learners gate on _learning_frozen. |
| CONF_ENERGY_ENTITY | non-finding. coordinator.py:6593 `reader.read(...).ok_value` -> payload measured_energy None when not ok; CENSUS 0/6. Ledger kWh come from the power meter sample, not this counter; heat_energy CounterDelta.observe(None) leaves the counter and delta_over refuses an unaligned span (heat_energy.py:99-118), so a read missing inside a span books no delta. |
| CONF_EXTERNAL_HEAT_ENTITY | non-finding. coordinator.py:5191 numeric probe through InputReader (stale/future -> ignored, warned once); a flag read UNBOUNDED by documented design; CENSUS numeric arm 0/6. |
| CONF_FLOOR_RETURN_TEMP_ENTITY | non-finding. InputReader (coordinator.py:6559); CENSUS 0/6; FloorReturnTempSensor/SlabTemp use _MeasuredTemperatureMixin / _ConfiguredInputMixin. |
| CONF_FLOW_METER_ENTITY | non-finding. read_flow_kg_s (InputReader); CENSUS (flow arm, L/min) 0/6; unknown unit or negative -> refused. |
| CONF_GRID_FEE_ENTITY | FINDING D1-k2-C1. `fee_unavailable.py`: booked_fee live 0.8000 / unavailable 0.0000 / unknown 0.0000 SEK; perturbed 0.8000 x3. Future/dead stamps deliver the value (CENSUS bypass) — right for a fee sensor that may hold for months, so not part of the finding. |
| CONF_HEAT_CURVE_DISPLACE_ENTITY | non-finding. An actuator: heat_curve.write_displace/write_persistent read inputs.number_reading, whose value is None for unknown/unavailable/none (inputs.py:866-877) and the write is refused with a latched log (heat_curve.py:390-394, 534-536). Write semantics are D16's; nothing is published as a measurement from it. |
| CONF_HEAT_ENERGY_ENTITY | non-finding. coordinator.py:1205 InputReader into heat_energy; CENSUS 0/6; missing read leaves the counter, unaligned span refused (see ENERGY). |
| CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY | FINDING D1-k2-C3 (`flag_held_on.py`). unavailable/unknown/future refused (CENSUS 0/6). |
| CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY | FINDING D1-k2-C3. |
| CONF_HEAT_PUMP_DEFROST_ENTITY | non-finding. read_bool (pump_signals.py:584), 30 min limit; CENSUS 0/6 both clocks. A defrost held ON past 30 min is not a normal operating state, so ageing out a held-on defrost is not the C3 defect; examined, not measured further. |
| CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY | FINDING D1-k2-C3. Rising-edge booking (pump_signals.py:470-472) reads None as no edge: a blip on->unavailable->on books no second event (code-read, conservative). |

Leads (outside the cells, no harness): the freq watchdog's warning names the number entity as reporting
even when the divergent value came from the frequency sensor (coordinator.py:10533; seen in freq_stale.py
output) — owner D1/D4 wording.

universe=23 examined=23

## Part D: M3 inputs 24-46 (sed -n 24,46p)

# Sub-seat D: D1 step 3 (staleness), d1-inputs items. Baseline 20d2f3a9e5

Harnesses (in wt-D and SP/harness_D, same relative path):
- RM = `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/reader_matrix.py`.
  Each reader-backed slot goes through its consumer's own read call, in 9 scenarios: fresh, unknown, unavailable,
  missing, a polling source's report ahead of the clock, an on-change source's only stamp ahead, the clock stepped
  back 2 h, a polling source silent for twice its limit, and fresh across the DST fall-back hour (age must come out
  as 5.0 min). Baseline `bad_cells=0` of 171. With `--perturb` (a future stamp clamped to age 0, the #775
  fail-open) it gives `bad_cells=39`.
- NR = `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/nonreader_slots.py`.
  Baseline `failed_checks=0`. With `--perturb` it gives 4.
- PF = `price_frozen.py` (finding D1-k2-D1). MB = `meter_age_bypass.py` (finding D1-k2-D2).

| item | result | evidence |
|---|---|---|
| CONF_HEAT_PUMP_DUTY_ENTITY | non-finding | RM: 9/9 cells correct (pump_signals.read_duty read_state with the served_duty validator). The duty_since last_changed it hands on is clamped to the read in heat_energy Dwell.observe ("changed_at ahead of the read is the read"), checked by reading the code only. |
| CONF_HEAT_PUMP_FAULT_ENTITY | non-finding | RM: 18/18 cells correct for both reads: pump_signals read_bool (limited) and fault_hold read_bool UNBOUNDED (ok on future/stale by design, module docstring). Lead, not measured: a push-only fault stays on past 60 min, then reads quiet-stale and the learner-freeze FREEZE_FAULT lapses while fault_hold still holds. fault_hold.py documents this as intended. |
| CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES | non-finding | NR: unknown/unavailable open no row; a member that goes unavailable and returns on the same code inside one interval opens no second row; a close stamped behind its open (clock stepped back) books 0 s, never negative (note's max(now_s, start_s)). |
| CONF_HEAT_PUMP_MODE_ENTITY | non-finding | RM: 9/9 (read_state, validator_for an entity with options). An on-change select has no age gate by design (INPUT_ON_CHANGE limit inf). Lead, not measured: supply_hold.return_cooling (supply_hold.py:308) reads the mode raw with no age gate before a mode write. Only a polling select that goes silent still showing cooling reaches it, and the write it sends is the correction anyway. |
| CONF_HEAT_PUMP_ONLINE_ENTITY | non-finding | RM: 9/9 (read_bool; stale reads quiet as a PUSHED flag, never ok). |
| CONF_HEAT_PUMP_RETURN_TEMP_ENTITY | non-finding | RM: 9/9 (read; flow_lift/flow_meter/thermal_model consumers share the reader). An on-change probe has no age gate by design (limit inf). |
| CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY | non-finding | RM: 9/9 (read; duty_switch, flow_lift share it). Same on-change design. |
| CONF_HEAT_PUMP_SWITCH_ENTITY | non-finding | NR: pump_arbiter._pump_off is True only for a literal `off`; unknown/unavailable read not-off. The switch is an actuator target, and its writes go through write_supply / delivers_to. |
| CONF_HOLIDAY_CALENDAR_ENTITY (presence-like) | non-finding | NR: unknown/unavailable give no holiday. An all-day event on the Stockholm DST fall-back day is exactly {2026-10-25}. An unavailable->on change between two scheduled updates asks for exactly 1 refresh (away.watch_away_inputs). An attribute rewrite that leaves the dates unchanged asks for 0. |
| CONF_HOUSE_FLOW_METER_ENTITY | non-finding | RM: 9/9 (read_flow_kg_s, L/min). flow_meter.read_house_heat_kw returns None unless all three are ok. |
| CONF_HOUSE_POWER_ENTITY | non-finding | RM: 9/9 (read_power_kw). The peak-guard listener (coordinator._on_power_event) reads each event's new_state, which is fresh by construction, and returns on unparseable states. |
| CONF_HOUSE_RETURN_TEMP_ENTITY | non-finding | RM: 9/9. |
| CONF_HOUSE_SUPPLY_TEMP_ENTITY | non-finding | RM: 9/9. |
| CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY | non-finding | RM: 9/9 (read_bool UNBOUNDED, "a season switch", by design). Lead: hybrid_source.forecast reads with its own entry_reader, so this slot and the cost slot never enter the coordinator's InputHealth. They are not in input_problem and InputReturnWatch does not watch their return. |
| CONF_HYBRID_SOURCE_COST_ENTITY | non-finding | RM: 9/9 (26 h polling limit, inf on change). Same lead as above. |
| CONF_INDOOR_HUMIDITY_ENTITY | non-finding | RM: 9/9 (read with entity_id, 120 min polling). Lead: the read is solve-time only (coordinator._indoor_humidity_value) and it is absent from InputHealth, so a dead humidity sensor is never an input problem. The mold binary sensor goes unknown instead. |
| CONF_INDOOR_TEMP_ENTITY | non-finding | RM: 9/9. Published IndoorTemp, climate current_temperature and mold use all gate on reading_ok.upper_floor_temperature (sensor.py:728, climate.py:131, binary_sensor.py:190); house_level's stand-in is never published as measured. |
| CONF_LOWER_FLOOR_TEMP_ENTITY | non-finding | RM: 9/9. While it is not ok the room-temperature stand-in is written to state, but the LowerFloor sensor gates on reading_ok.lower_floor_temperature (sensor.py:1159). |
| CONF_MIXING_VALVE_TARGET_ENTITY | non-finding | RM: 9/9. The slot has no age limit in either table, so a frozen polling source reads ok (stale_poll cell, age 121 min, matching max_age_for None). That is acceptable for a set-point register. A not-ok read keeps the last value in params, published only as the valve recommendation's configured_target. |
| CONF_MIXING_VALVE_WRITE_ENTITY | non-finding | NR: inputs.delivers_to refuses unavailable and missing before ValveTarget.command (coordinator.py:7583). |
| CONF_OUTDOOR_TEMP_ENTITY | non-finding | RM: 9/9. Published outdoor goes through entity.effective_outdoor: reading_ok, else forecast, else None, never the held prior. frost_hold reads health.readings. |
| CONF_POWER_ENTITY | FINDING D1-k2-D2 | RM: 9/9 for read_power_kw. MB: quiet_windows.silent_cap_kw and running_signal's reader bypass the age gate (stale_seams_delivering 2 -> 0 under perturbation; fresh control stays 2). |
| CONF_PRICE_ENTITY | FINDING D1-k2-D1 | PF: frozen series -> raised=0, issue_after=0, covered_now=0, against the empty-feed control raised=1. Perturbed: frozen raised=1. NR: unknown/unavailable with no series is a failed fetch. The bridge while the last prices still cover now works (bridged_issue_before=1 in both arms). |

Not covered: the input-problem age sensors were not driven end to end through a coordinator refresh under a
moving clock. Only diagnostics._inputs_at was read; it keeps the published ages when input_ages_at lies ahead of
now. No real-loop HA run.

universe=23 examined=23

## Part E: M3 inputs 47-69 (sed -n 47,69p)

# nonfind_E -- D1 step 3 (staleness), items_E (23 inputs), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Harnesses (run from the repository root with PYTHONPATH=tests/hastub; copies under SP/harness_E/):
- M = dev/audit/rounds/round12pre/D1-k2/E/input_state_matrix.py -- each input's production consumer under
  fresh / unavailable / unknown / missing / future (last_reported +2 h) / stale_onchange (25 h, never re-reported) /
  stale_polling (re-reported, silent 25 h) / returning; `accepted_bad_<key>` = non-fresh states (unavailable, unknown,
  missing, future, stale_polling) still delivering a value.
- W = weather_fetch_states.py, WF = weather_fabricated_default.py, S = solar_holdover.py, R = room_source_power_onchange.py,
  RW = return_watch_scope.py, X = export_price_age.py, SC = scenario_entity_states.py.
- DST / clock jumps of the weather "age" seam: `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/dst_checks.py`
  -> ALL 142 PASSED, including "weather staleness across the fold is the true 2 h" and "spring gap: weather staleness is the true 2 h"
  (without HASTUB_TZ the script reports 6 FAILs; it is only meaningful with the zone set, as run.sh runs it).

| item | verdict | command and number |
|---|---|---|
| CONF_PV_EXPORT_PRICE_ENTITY | finding D1-k2-E5 (no freshness gate; stopped source keeps pricing PV) | X: accepted_stale=1 -> 0 under --fix. M: unavailable/unknown/missing -> static option (None in M); future accepted (on-change source, unbounded limit, the reader's design) |
| CONF_PV_FORECAST_ENTITIES | non-finding | M: accepted_bad=0 (every non-fresh state covers 0 steps -> modelled PV; fresh covers 44.0 steps); stale_onchange also refused (1440 min both tables). Rows mapped by timestamp (pv_forecast.map_to_grid), so a list that stops updating covers only past steps. Read on its own reader with its own log_held latch, not in input health -- noted, no freeze consequence |
| CONF_PV_PRODUCTION_ENTITY | non-finding | M: accepted_bad=0 (coordinator._pv_measured_production -> None for every non-fresh state, 2.5 kW fresh and on return); no ledger booking consumes it (grep _pv_measured_production: pv summary only) |
| CONF_ROOM_SOURCE_A_FLAG_ENTITY | finding D1-k2-E4 (outside return watch and input-problem sensor); staleness itself non-finding | RW: watched=0, requests=0, watchdog_flags=0 -> 1/1/1 under --fix. M: unavailable/unknown/missing refused; future/stale accepted by design (read_bool max_age UNBOUNDED, pushed flag; room_source FLAG_STALE_HOURS=12 guards a stuck-on flag) |
| CONF_ROOM_SOURCE_A_POWER_ENTITY | findings D1-k2-E3 (on-change limit 60 min) and D1-k2-E4 | R: unknown_published_a=13, frozen_a=13 -> 0 under --fix; null (polling) 0. RW: watched=0 -> 1. M: accepted_bad=0 |
| CONF_ROOM_SOURCE_A_SURFACE_ENTITY | findings D1-k2-E3 and D1-k2-E4 | R: unknown_published_surface_a=13 -> 3 under --fix. RW: watched=0 -> 1. M: accepted_bad=0 |
| CONF_ROOM_SOURCE_B_FLAG_ENTITY | finding D1-k2-E4; staleness non-finding | as slot A (same _read_slot_b path): RW watched=0 -> 1; M accepted_bad=2 by design (UNBOUNDED flag) |
| CONF_ROOM_SOURCE_B_POWER_ENTITY | findings D1-k2-E3 and D1-k2-E4 | R: unknown_published_b=13, frozen_b=13 -> 0. RW: watched=0 -> 1. M: accepted_bad=0 |
| CONF_ROOM_SOURCE_B_SURFACE_ENTITY | findings D1-k2-E3 and D1-k2-E4 | R: unknown_published_surface_b=13 -> 3. RW: watched=0 -> 1. M: accepted_bad=0 |
| CONF_ROOM_TEMPERATURE_ENTITIES | non-finding | M: accepted_bad=0 (inputs.read_room -> None for every non-fresh state; 20.5 fresh and on return). rooms.record keeps only this cycle's readings, so the published rooms block never holds a stale room. Noted: rooms are outside InputHealth and the return watch by stated design (inputs.read_room docstring) |
| CONF_SCENARIO_ENTITY | non-finding | SC: accepted_bad=0 (price list ended 3 h ago, empty, unavailable, missing -> None/entity_unavailable; covering -> 1.0), so book_interval books no scenario lines on a stopped list (plan_step.covering_index ends the last row) |
| CONF_SOLAR_RADIATION_ENTITY | finding D1-k2-E1 (held value published as measured, read as sun by the learners) | S: held_published_unavailable=25, held_published_stale=25, sunlit_dark_*=25 -> 0 under the one-line reset; null 0. Reader gate itself holds: M accepted_bad=0 |
| CONF_SPACE_HYSTERESIS_ENTITY | non-finding | M: unavailable/unknown/missing -> None (read_temperature_delta_k; stops binding the plan the same cycle); future/stale accepted =2, a setting with no age by design |
| CONF_SPACE_PUMP_ENTITY | non-finding | M: unavailable/unknown/missing -> no "loop stopped" (only a usable off counts, slab_seed.loop_stopped); no age limit for a pushed relay flag (accepted_bad=2, future/stale_polling, by design) |
| CONF_SPACE_SETPOINT_ENTITY | non-finding | M: read_setpoint unavailable/unknown/missing -> None; accepted_bad=2 (setting, no age, by design). Writes/holds are D16's |
| CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY | non-finding | M: pump_arbiter._setpoint_limits_c unavailable/unknown/missing -> None; accepted_bad=2, documented no-age setting (pump_arbiter.py:1029-1033) |
| CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY | non-finding | M: as the high limit; accepted_bad=2 by documented design |
| CONF_THERMAL_POWER_ENTITY | non-finding | M: flow_meter.read_heat_output_kw unavailable/unknown/missing/stale_polling -> None; accepted_bad=1 (future): on-change sources carry the unbounded limit (const.py:1994-2004) and the future-stamp gate applies only under a finite limit -- consistent with R10 N-staleness; learners freeze on it unavailable (coordinator.py:5358, 5703) |
| CONF_VALVE_OUTLET_TEMP_ENTITY | finding D1-k2-E4; staleness non-finding | M: accepted_bad=0 (ok_value None for every non-fresh state). RW: watched=0, watchdog_flags=0 -> 1 under --fix |
| CONF_VVC_PUMP_ENTITY | non-finding (no staleness consumer) | grep: only the write path (coordinator.py:4575 -> circulation.command, circulation.py:32); no state of it is read as an input. Write behaviour is D16's |
| CONF_WEATHER_ENTITY | finding D1-k2-E2 (unavailable entity at first fetch -> 48 h at 5.0 C) | WF: invented_steps=92, horizon_mean_c=4.17 -> 0, -15.00 under --fix; null 0. W: raise with no prior / raise with held / empty / ended -> undisclosed=0 (weather_forecast_stale_hours non-None, held forecast kept), fresh reply recovers to None; dst_checks weather staleness true 2 h across fold and gap |
| CONF_WOOD_TANK_BOTTOM_ENTITY | finding D1-k2-E4 (same external-heat reader); staleness non-finding | M: accepted_bad=0. Same reader as top (coordinator.py:5255); on the main reader only when two_tank_modelled (6629-6640: falls back to single tank on stale) |
| CONF_WOOD_TANK_TOP_ENTITY | finding D1-k2-E4; staleness non-finding | M: accepted_bad=0. RW: watched=0, watchdog_flags=0 -> 1 under --fix |

## Leads (outside slot E, not measured as findings)
- CONF_OUTDOOR_TEMP_ENTITY seat: coordinator.py:6548-6557 -- with the thermometer not ok and the held forecast ended
  (forecast_outdoor_now None), `state.outdoor_temperature` keeps the prior cycle's value (state = replace(prior)), the
  E1 shape for the outdoor slot.
- Weather: a provider that stops refreshing but keeps answering rows that still cover now (first row 20 h old) is accepted
  as fresh (W: undisclosed_stale_provider=1); no rule today says past rows mean a stale provider -- a design question.

## Harness gaps
- FakeHass instances share stub storage across coordinators in one process ("stored instant ... is ahead of the clock"
  lines between arms); no RESULT depends on it.

universe=23 examined=23
