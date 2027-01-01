# D9-s1, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Step D9.M1 on sse_per_gradient, solves_per_cycle, gil_hold and loop_thread_work.

## Method

Seven files here; each header gives its metric, command, perturbation and expected value. Solves run on the golden, stress and rare-path houses; cycles run the real coordinator through `tests/replay.py:run_fixture`, on the synthetic and the recorded install; event-loop holds are taken on a real asyncio loop with real executor threads and the real worker process. Pi figures are host CPU x F = 5, an assumption of `D9-criteria.md`. Every CPU and wall number is provisional.

## Findings

### D9-s1-01 (low): The setup wizard's pre-fill offer scans every device on the event loop, 1.6 Pi s at 2000 entities

With the pre-fill offer on, submitting the entity page holds the event loop for about 1650 Pi ms on an install of 2000 entities (348 at 500, 4604 at 5000), failing B2's 100 ms. F = 5 is D9-criteria.md's assumption (host 2.3 GHz Xeon core to Pi 4 core), not a measurement.

async_step_user_sensors calls prefill_offer.offered over the whole entity registry without a suspension. For each device name_match._candidates scores every filtered record against every phrase of every role with difflib, and re-tokenises the same names each time: 3360 score_name and 7710 tokens calls at 500 entities. The caller uses only whether any device qualifies.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/prefill_flow.py`
- Value: 1650 Pi ms (F=5) of one loop callback, n2000_t10, ±45 % (330, 356 and 208 ms host in three runs); calls exact, load1 2.64, thread_factor 1.0
- Perturbation: switch the offer off (null_offer_off_500), or put no entity in a device: 0.7 Pi ms; score_name calls 0
- Null control: 0.7 Pi ms, 0 score_name calls (offer off, 500 entities; 0.8 Pi ms with 500 entities in no device; 67 Pi ms with no temperature sensor among them)
- Property: No config-flow or options-flow step runs name matching over registry records on the event loop for longer than B2 allows, whatever the registry's size.
- Seams: `grep -nE 'prefill_offer\.offered\(|_device_source\(' custom_components/heatpump_optimizer/config_flow.py`
- Fix scope: Run the scan off the loop, or stop at the first qualifying device and tokenise each name and phrase once; the single-device page (_device_source, 278 Pi ms at 160 entities in one device) takes the same matcher.

### D9-s1-02 (medium): A solve of a small tank behind a mixing valve costs up to 198 Pi s: the gradient walks each sub-step

One full solve of the golden valve house costs 198 Pi s with its 35 l tank, 115 at 60 l and 61 at 100 l, over B1's 60, against 14 at 750 l for a like number of gradients. F = 5 is D9-criteria.md's assumption (host 2.3 GHz Xeon core to Pi 4 core), not a measurement.

nzone_substeps cuts a 15 min step into 9 sub-steps at 35 l (1 at 500 l). _run_span walks every sub-step of every step in the interpreter through _valved_flows, for each of ~900 gradients. The cost per gradient follows: 42.7 ms at 9 sub-steps, 24.7 at 6, 5.2 at 1; a house without a valve pays about 2. Rows per gradient stay 97, so B7's count and Work.ran's units (evaluations x variables) do not see it.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/solve_cpu.py --group tank --jobs 1`
- Value: 197.7 Pi s (F=5) per solve, tank.l35, ±25 %; n_sub=9 and grads=925 exact, load1 2.73, thread_factor 1.0
- Perturbation: buffer_tank_volume 35 -> 750 l: 14.1 Pi s, n_sub 1, 540 gradients
- Null control: 28 Pi s per cycle at 500 l against 146 at 60 l (whole coordinator cycles, the same two-zone house in both arms)
- Property: One full solve stays inside B1 whatever the plumbing: the cost of a gradient does not multiply with the valve's sub-steps.
- Seams: `grep -nE 'n_sub\b|_valved_flows\(' custom_components/heatpump_optimizer/zone_physics.py`
- Fix scope: The valved span's sub-step walk (_run_span, _valved_flows): fewer interpreter operations per sub-step, or an exact step that needs no subdivision.

### D9-s1-03 (medium): On a wood coil a start price and learned duty-switch stops take a solve from 26 to 152 Pi s

The golden wood_coil house solves in 26 Pi s with 530 gradients in 18 descents; with a start price of 0.5 and a stop learned in both directions it takes 152 Pi s, 3045 gradients in 91 descents, over B1's 60. F = 5 is D9-criteria.md's assumption (host 2.3 GHz Xeon core to Pi 4 core), not a measurement.

With a priced stop _first_solve_branches runs both descents of _relaxed_plans and two more arms through every stage call, and on a coil _self_priced_descent adds up to six re-pricing rounds, twice (kept and candidate), each a fresh multi-start. Each gradient costs about 10 ms here because the house has two tanks behind a valve.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/solve_cpu.py --group coil --jobs 1`
- Value: 152.4 Pi s (F=5) per solve, coil.wood_coil_start_stop, ±25 %; grads=3045 and runs=91 exact, load1 2.72, thread_factor 1.0
- Perturbation: take the start price and the learned stop away (priced_none): 26.1 Pi s, 530 gradients, 18 descents; 61.1 with the start price alone
- Null control: 26.1 Pi s (the same house unpriced; without a coil the same prices cost 24.6 Pi s (two-zone) and 5 (one-zone), under B1)
- Property: Pricing starts and stops does not multiply a solve's descents past B1 on any house.
- Seams: `grep -nE '_self_priced_rounds\(|_lowest_arm\(|_relaxed_plans\(' custom_components/heatpump_optimizer/optimizer.py`
- Fix scope: How many arms and self-pricing rounds each start a full multi-start on a coil; warm-start the later rounds from the previous round's end.

### D9-s1-04 (medium): On the recorded real install a price tile's solve takes the cycle to 177 Pi s of solver CPU

Replaying tests/replay/install-away.json with the install's own options, 12 of 17 cycles spend over B1's 60 Pi s of solver CPU, at most 177; without the tiles at most 106. F = 5 is D9-criteria.md's assumption (host 2.3 GHz Xeon core to Pi 4 core), not a measurement.

After the main solve solve_gate.admit_background lets one what-if run in the same cycle, and the only cost it weighs is wall time: it paces when three main solves would fill the interval (300 s each at 15 min). A 60 Pi s main solve is far below that, so a tile adds a second full solve and the fuse advisor three. This house's main solve alone reaches 106 Pi s at about 10 ms a gradient (two tanks behind a valve, the cost D9-s1-02 describes), so the tile lands on a cycle with no room.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1/cycle_cost.py --fixture owner --cycles 16`
- Value: 177.2 Pi s (F=5), the dearest cycle, ±20 %; optimize_per_cycle_max=2 exact, load1 1.56, thread_factor 1.0
- Perturbation: --set price_tiles_enabled=false: 105.8 Pi s; optimize_per_cycle_max 1; 10 of 17 cycles still over B1
- Null control: 105.8 Pi s at most, 10 of 17 cycles over (the synthetic heated house with tiles on stays at 21.9 Pi s)
- Property: The solves of one cycle, background what-ifs included, stay inside B1 together.
- Seams: `grep -nE 'admit_background\(|TURN_SOLVES' -r custom_components/heatpump_optimizer --include=*.py`
- Fix scope: The background admission's rule: weigh the main solve's measured CPU against the cycle's budget, and split or defer a what-if that does not fit.

Beside D9-s1-02: whole coordinator cycles at 60 l took 103, 112 and 146 Pi s against 25 to 28 at 500 l. The known open findings reuse the ids D9-s1-01 and -02 for other defects; these four are new.

## Non-findings

- B7: every descent of every solve pays one simulated row per free variable plus one: 65707 gradients in 127 cases (golden scenarios, stress sweep, 24 shapes for rare paths): at most 97 rows at 96 steps, 0 over the floor, 0 descents off the batch; 25 at 6 h, 193 at 48 h (`sse_per_gradient.py --jobs 3`)
- known open D9-s1-01 no longer reproduces: the two-zone continuation is on the fused batch: max 97 rows per gradient in both, not 288; two-zone and zone-group continuations included (`sse_per_gradient.py --only winter_two_zone_no_dhw,winter_two_zone_dhw`)
- known open D9-s1-02 still reproduces: the in-process fallback starves the loop: thread route longest hold 136 ms and starvation share 0.75 on wood_coil (load1 1.3) (`loop_hold.py --solves`)
- B2 holds on the shipped solve route, a worker process: longest gap 2.3 ms over 7 houses, starvation share 0, idle null 1.3 ms, load1 1.3 (the quiet re-take) (`loop_hold.py --solves`)
- B2 holds in a whole cycle: longest loop callback 15.7 ms host, 78 Pi ms; synthetic house 49 Pi ms median (`loop_hold.py --cycle --fixture owner --features --cycles 3`)
- harness gap: a 67-73 ms heartbeat gap in the owner replay is the interpreter's full garbage collection over the rig's own heap: gc generation 2 on the main thread, 70.0 ms, no callback and 1 ms of job CPU beside it (`loop_hold.py --cycle --fixture owner --features --cycles 3`)
- B3 holds: loop-thread work per cycle, entity reads included: at most 0.12 Pi s (24 ms host); 0.17 with every feature on; 120 of 160 modules run on the loop in a featured cycle (`cycle_cost.py --fixture owner --cycles 16`)
- Full solves per cycle: one main, one more with a tile, three more in the fuse advisor's cycle, three in a user what-if, none in a diagnosis: optimize_per_cycle_max=4; --asks: whatif_user 3, diagnose 0 (`cycle_cost.py --fixture synthetic --heat --features --fuse 20 --cycles 3`)
- A user's steady what-if on the recorded install runs three solves outside the cycle: up to 62 s host CPU, 309 Pi s, rate limited and asked for; 4.4 ms on the loop (`cycle_cost.py --fixture owner --cycles 3 --asks`)
- The DHW planning loops do no gradient work; their tank walk is a bounded share of a solve: at most 42399 tank steps per solve (stops_coil); planner CPU share median 0.10, at most 0.56, that on a one-zone solve of 0.2 s (`sse_per_gradient.py --jobs 3`)
- whatif.reference_cost prices its reference without a descent: 0 gradients, 96 step-equivalents (`sse_per_gradient.py --only reference_cost`)
- power_guard: one meter event is arithmetic: 0.25 to 0.45 Pi ms, at most one per 10 s; 0.01 without a tariff or fuse (`loop_extras.py`)
- open_meteo: the overlay multiplies _forecast_arrays 17-fold but stays inside B2 and B3: 25 to 48 Pi ms per call against 1.4 to 2.7 without a client, 1.7 calls per cycle; refresh 7 to 14 Pi ms (`loop_extras.py`)
- notifier, pump_schedule, quick_setup and repairs cost nothing measurable on the loop: 0.02, 0.17, 0.08 and 0.03 Pi ms per call (`loop_extras.py`)

## Coverage

Every printed site executed, by sys.monitoring LINE hits: 33 in sse_per_gradient.py (127 cases; the abandoned-pins site optimizer.py:4615 with a forced breach, coordinator.py:1665 with the worker taken away), coordinator.py:8080 in cycle_cost.py --features --fuse 20. All four axes measured. Loop-thread work of all package files: 120 of 160 ran in a profiled featured cycle, the flow and repair modules in loop_extras.py and prefill_flow.py; the others did no loop work in a cycle. C10, C15, C18 and the retained and payload halves of C16 are on retained_bytes / payload_bytes, D9-s2's cells, so not_reached here; the owner fixture was measured on this seat's axes. C11's contyield arm was not re-run: the quiet re-take of both routes answers the question. C19: that report is not in reach, so the whole universe was measured again. Known open D9-s1-01 met at optimizer.py:5357-5361 (no longer reproduces), D9-s1-02 at coordinator.py:1665 (still does).

Redispatched: C1 examined, C2 examined, C3 examined, C4 examined, C5 examined, C6 examined, C7 examined, C8 examined, C9 examined, C10 not_reached, C11 examined, C12 examined, C13 examined, C14 examined, C15 not_reached, C16 not_reached, C17 examined, C18 not_reached, C19 examined.

## Harnesses

- `dev/audit/rounds/round13/D9/s1/_rig.py`
- `dev/audit/rounds/round13/D9/s1/sse_per_gradient.py`
- `dev/audit/rounds/round13/D9/s1/cycle_cost.py`
- `dev/audit/rounds/round13/D9/s1/solve_cpu.py`
- `dev/audit/rounds/round13/D9/s1/loop_hold.py`
- `dev/audit/rounds/round13/D9/s1/loop_extras.py`
- `dev/audit/rounds/round13/D9/s1/prefill_flow.py`

The `thread_factor` line of sse_per_gradient.py and solve_cpu.py is the parent's, which only starts children; solve_cpu.py prints the solves' own as `solve_thread_factor_max` (1.0 tank, 1.07 coil). loop_hold.py --solves runs solves on a second thread by design, so its factor (11.9) says nothing about BLAS.

## Leads

- D9-s2: C10 and C15, handed to this seat: ru_maxrss in a subprocess and a run of over 672 cycles to see the _accuracy plateau; not measured here.
- D9-s2: C16: retained and payload runs on the owner fixture. A cycle costs 7 to 35 s of solver CPU, so 1100 cycles need several hours or a stubbed solve.
- D9-s2: C18: the dynamic retained-bytes check of device_prefill, name_match, prefill_offer, quick_setup and repairs; not measured here.

## Unfinished

Nothing in this seat's cells.

## Exposure

None beyond the known-open list in the task.
