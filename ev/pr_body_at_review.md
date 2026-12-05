R11-D12-tank-ambient (D12 survey gap G2, dev/audit/rounds/round11/D12-survey/SURVEY.md on survey/r11-d12-generalization at 645103d828). Owner product decision 2026-12-05 (in chat): the option goes ahead this round, size M, no design note (decision 0014).

Every tank's standing loss was taken against a fixed 20 °C room: `TANK_ROOM_AMBIENT_TEMP` in thermal_model.py, and a second name for the same value, `BUFFER_AMBIENT_TEMP` in fabric_learning.py, which `git grep -n TANK_ROOM_AMBIENT_TEMP` does not return. A tank in an unheated cellar, garage or outbuilding was planned and learned against the wrong room: a 55 °C tank in a 10 °C room loses across 45 K, not the 35 K assumed. One option, `tank_room_temperature` (°C, -10..35, default 20.0, the cooling-rate reference room), on the options flow's heat-storage page in a collapsed "Room the tanks stand in" section. `ThermalParameters.tank_room_temp` carries it, and `DhwStore.ambient_c` carries it to every hot-water recursion, separate tank and combi store alike.

Decisions the brief left to the design, each with the alternative that lost:

- One value for every tank, not one per tank. Every tank-loss site reads one parameter; per-tank values would put three options on a page for a split that the survey does not report (tanks on one plant share a room). A per-tank split later is a field on the same `ThermalParameters`, with no reader changed.
- A number, not an entity with a fallback. An entity makes the ambient time-varying, and the DHW planner's LP is affine in a constant room (`_tank_decay`'s gain `UA·T_room·dt/C`); a per-step room is a change to that LP's shape, not to its inputs, and is the outdoor-placement row below (`## Forward-carry`).
- Learned cooling rates are neither re-anchored nor migrated. Both learners store a rate at the reference *difference* (25 K, `DHW_COOLING_REFERENCE_DELTA`), a conductance, not a room; the room enters only the fit's deltas. A rate learned against the wrong room was biased by the tank temperatures its samples were taken at, which are not stored, so no conversion exists; the lower-envelope learners refit it from new intervals. With the option unset, nothing reads differently and the stored state stays byte-identical.
- The store carries its own room. `simulate_dhw_step` and `ThermalModel.dhw_coast_hours` drop their `ambient_temp` parameter (no production caller passed one at the merge base); `store_step` is called with `store.ambient_c`. A caller can no longer omit or contradict the room, the kwarg seam dev/audit/rounds/round9/rca/1747/kwarg_seams_pkg_64a54195.txt records for this exact parameter. Rejected: keeping the parameter defaulted to the store's room (two sources for one value, and four more lines on a module and a class past their limits).

The readers, enumerated by AST at this head (`_tr_readers` in tests/features_model.py: every production function loading `.tank_room_temp` or `.ambient_c`), each driven by the census: thermal_model `dhw_store_of`, `combi_space_net_kw`, `_single_valve_rates`, `valve_charge_demand`, `_valve_two_zone_delivery`, `ThermalModel.dhw_coast_hours`, `.simulate_dhw_step`, `._simulate_step_two_zone`, `.simulate_trajectory_batch`; optimizer `_thermostat_demand`, `HeatPumpOptimizer._buffer_charge_ceiling` (`net`), and the terminal credit's discount (listed below); dhw_planner `_tank_decay`, `DhwPlanner._baseline_dhw_economics`, `._dhw_window_floors`, `._clamp_dhw_to_capacity`; dhw_learning `DhwProfileLearner._standby_rate`, `.async_learn_cooling`; sysid `_held_state`; coordinator `_dhw_setpoint_sweep`, `_async_learn_buffer_cooling` (which hands the room to fabric_learning's `fold_buffer_cooling`). The census's precondition refuses a reader it does not drive, and a second rule refuses any upper-case `*AMBIENT*` name in production code beyond the default's definitions (`_tr_fixed_ambients`), so `BUFFER_AMBIENT_TEMP`'s kind of second name cannot return unnoticed.

The terminal credit's discount reader is `HeatPumpOptimizer._buffer_survival` (optimizer.py).

## Setup matrix

The D12 axes this change reaches, each row a check in tests/features_model.py's section "every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)", at the option unset, 20 °C and 8 °C:

| row | behaviour | check |
|---|---|---|
| one zone, no valve (buffer not modelled as a store) | buffer trajectory unchanged by the room | "a colder room ends every modelled buffer colder; the unmodelled one-zone tank is untouched" |
| one zone, throttling valve | buffer colder in a colder room; `_single_valve_rates` | same check; census driver |
| two zones, no valve | buffer colder; reference thermostat buys the loss (`_thermostat_demand`) | same check; census drivers |
| two zones, throttling valve | buffer colder; batch twin bitwise equal to the scalar walk; charge demand, charge ceiling, terminal survival move the physical way | "in an 8 °C room the batch twin still equals the scalar walk's buffer and wood tank, bit for bit"; census drivers |
| wood tank (two-tank, wood probe present) | wood tank colder, scalar and batch bitwise equal | "a colder room ends the wood tank colder"; the parity check |
| combi store (hot water from the buffer) | the shared store colder; `combi_space_net_kw` books the larger loss; combi flag unmoved | "a colder room ends every hot-water store colder, combi's shared one included"; "the room rides the store without moving its combi flag" |
| separate DHW tank present | store colder; planner decay, ready floors, ceiling clamp (exact ratio (60-8)/(60-20)), baseline standby; setpoint sweep | "on its ceiling the clamp buys the standing loss ..."; census drivers |
| no DHW tank | no sweep in any room; no hot-water reader reached | "no hot-water tank: no sweep in any room; ..." |
| DHW tank sensor present (DHW cooling learner) | fit against the configured room; half a kelvin above it the standby rate is rate x 0.5/25 in either room | "half a kelvin above its room ..."; census drivers |
| buffer tank sensor present (buffer cooling learner) | fold against the configured room | census driver `_async_learn_buffer_cooling` |
| either tank sensor absent | learner not run; nothing reads the room | not reached |
| learned rate already stored | seeded and kept unconverted in every room | "no hot-water tank: ... the buffer and hot-water rates seed the same in every room" |
| system identification behind a throttling valve | the room enters the held tank row only, fixing the hold power `_held_state` discards: inert (equal to rtol 1e-12) | census driver, `inert` |
| invalid stored value | repairs to its number, or to 20.0 | "a stored non-number repairs to its number, or to the reference room when it is none" |
| option unset | every trajectory bitwise equal to an explicit 20 °C | "null control: ..." |
| secondary heat, emitters, zones beyond two, cooling, control surface | not reached: no reader above is on those paths (the AST enumeration is the rule) | "the census drives exactly the readers the AST enumerates" |

## Head

`be0a6a61371b87997c46b95c868e9625c1d25f21` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`be0a6a61371b87997c46b95c868e9625c1d25f21` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`29b91f724ce5e6e33f0a73256c9833426ed8d4fe` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`df624d4bc13c09e68d70b220fe9b51f18a864ca6`, merge base a181b4980afbc8872e431c4f27b75932fdfd3599 (origin/main, Merge #4014), gate and prepr measured 2026-12-05T14:15Z to 15:30Z. origin/main has since moved to 96ddd13eff (the v10.2.1 stamp among it); `git merge-tree --write-tree origin/main HEAD` with this clone's merge drivers reports no conflict (claimnotes resolves tests/golden/claimed_drift.txt, the D6 ledger driver claims.md and claims.json), so no merge is made here (fixer.md step 6).

## Mutation proof

Drawn LINE_REVERTs (the fix's own revert to the fixed 20 °C name, which thermal_model.py still defines), each probed with `python3 tools/audit/seat/mutant_run.py --probe --diff a181b4980a...HEAD --mutant 'custom_components/heatpump_optimizer/thermal_model.py:<line> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` (at c53a94bd22; thermal_model.py has not changed since):

- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2267 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit` (combi_space_net_kw)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2359 LINE_REVERT: ...` (_single_valve_rates), the same text
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2506 LINE_REVERT: ...` (valve_charge_demand)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:2604 LINE_REVERT: ...` (_valve_two_zone_delivery, wood)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:3996 LINE_REVERT: ...` (_simulate_step_two_zone)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:4650 LINE_REVERT: ...` (simulate_trajectory_batch, buffer)
- `PROOF custom_components/heatpump_optimizer/thermal_model.py:4678 LINE_REVERT: ...` (simulate_trajectory_batch, wood)

The drawn LINE_REVERTs in the other modules name a constant those modules no longer import, so they would die of `NameError`, not of the fix's reason. Each reader there was mutated by hand instead, its room read replaced by the literal `20.0`, in a `git archive HEAD` copy (`mutant_run.py --spec <24 mutants> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, `SURVIVED NULL` first), and the failing checks of each recorded by re-running the script on the mutated copy. All 24 KILLED; the value check that goes red (beside the census's own row when the read disappears):

- coordinator `_dhw_setpoint_sweep`, `_async_learn_buffer_cooling`; optimizer `_thermostat_demand`, the terminal credit's discount, `_buffer_charge_ceiling`; dhw_planner `_tank_decay`, `_baseline_dhw_economics`, `_dhw_window_floors`; dhw_learning `async_learn_cooling`; thermal_model `combi_space_net_kw`, `valve_charge_demand`; fabric_learning `fold_buffer_cooling`: "every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)"
- optimizer: the terminal credit's discount (`HeatPumpOptimizer._buffer_survival`), the same check
- dhw_learning `_standby_rate`: also "half a kelvin above its room, a tank's standby rate is the rate x 0.5 / 25 in a 20 and an 8 °C room"
- dhw_planner `_clamp_dhw_to_capacity`: "on its ceiling the clamp buys the standing loss: 8 °C room / 20 °C room = (60 - 8) / (60 - 20)" (a direction check alone let it survive: the clamp's replay reads the room too)
- thermal_model `dhw_coast_hours` (`hot` line): "a tank's coast between two temperatures depends only on their height above its room" (it survived the direction check, the coast reading 0 h; the translation identity was added for it)
- thermal_model `dhw_store_of` (separate tank): "the option reads into the parameters and the hot-water store ..." and "a colder room ends every hot-water store colder ..."; (combi): the census row
- thermal_model `simulate_dhw_step`, `_simulate_step_two_zone`, `_single_valve_rates`: the buffer or hot-water "colder" checks
- thermal_model batch buffer and batch wood: "in an 8 °C room the batch twin still equals the scalar walk's buffer and wood tank, bit for bit" (batch wood survived until the wood column joined the parity check)
- thermal_model `_valve_two_zone_delivery` (scalar wood): "a colder room ends the wood tank colder" and the parity check
- sysid `_held_state`: only "the census drives exactly the readers the AST enumerates", by design: the row is inert (`## Setup matrix`), so no value check can see it; the enumeration holds it as a reader.

The touched lines' own predicates, mutated by hand the same way (16 mutants, all KILLED, each by the check named):

- coordinator sweep `0.5 *` to `1.0 *`: "the setpoint sweep's standby depends on the band's mean height above the room alone"
- dhw_planner `_dhw_window_floors` `0.5 *` to `1.0 *`: "the ready floor's standby depends on the band's mean height above the room alone"
- dhw_planner `_baseline_dhw_economics` `max(..., 0.0)` to `1.0`, and the `max` dropped: "the always-hot baseline's standby stops at the room: a setpoint at or below it loses nothing"
- optimizer `_buffer_charge_ceiling.net` `max(0.0, ...)` to `1.0`: "in a 35 °C room the charge ceiling closes where the heat meets the loss, 35.5 °C, not at the floor"; its `return` deleted: `TypeError` in the census drivers
- optimizer `_thermostat_demand` `max(0.0, ...)` to `1.0`: "the reference thermostat buys a buffer's loss above its room only: half a kelvin up costs 0.5 UA, below it nothing"
- dhw_planner `_tank_decay` `np.clip(1.0 - ...)` to `2.0`: "the planner's decay keeps less than all of a lossy store's heat per step"; its room read to `20.0`: "the legionella run-up must start hotter in a colder room, ..." and "the planners' shared context decays its store toward the store's own room"
- dhw_planner `_DhwPlanContext.tank_decay`'s `return` deleted: "the planners' shared context decays ..."; it and the run-up's call reverted to the three-float call: `TypeError` in the same two checks
- dhw_learning `_standby_rate`'s `max` dropped: "a tank below its room is modelled with no standby cooling, never a negative one"

With the fix reverted (base production, head tests/features_model.py, a `git archive a181b4980a` copy) the script stops at its first room read: `AttributeError: module 'heatpump_optimizer.const' has no attribute 'CONF_TANK_ROOM_TEMP'`.

## Unpinned sites

`tools/pr/ci_predict.py` (prepr's `ci predict` step): 8 sites the diff adds with no ledger pin, predicted ADDED UNPINNED on `mutation`. Each replaces a line whose `killed_by` pin named the old text (the base's `TANK_ROOM_AMBIENT_TEMP` or the old `_tank_decay` signature); those pins, read STALE PIN by the same predictor, are deleted in 48aa2646a7, since mutation-autofix never drops one. Each is killed by a check this diff adds (`## Mutation proof`) or by the check that killed it at the base:

- custom_components/heatpump_optimizer/coordinator.py:4427 CLAMP_DROP: pinned by mutation-autofix (old pin 76290152, killed by tests/features.py)
- custom_components/heatpump_optimizer/dhw_learning.py:486 CLAMP_DROP: pinned by mutation-autofix (old pin 145fdc23); killed here by "a tank below its room is modelled with no standby cooling, never a negative one"
- custom_components/heatpump_optimizer/dhw_planner.py:129 CLAMP_DROP: pinned by mutation-autofix (old pin 15da5df3, killed by tests/features.py's EG-A2 leaky-tank check, ported here to the store-taking call)
- custom_components/heatpump_optimizer/dhw_planner.py:129 RETURN_DEL: pinned by mutation-autofix (old pin 15da5df3); killed here by the census drivers
- custom_components/heatpump_optimizer/dhw_planner.py:307 RETURN_DEL: pinned by mutation-autofix (old pin 22d7e1e8); killed here by "the planners' shared context decays its store toward the store's own room"
- custom_components/heatpump_optimizer/dhw_planner.py:439 CLAMP_DROP: pinned by mutation-autofix (no old pin: the expression spanned three lines at the base); killed here by "the always-hot baseline's standby stops at the room ..."
- custom_components/heatpump_optimizer/dhw_planner.py:941 CLAMP_DROP: pinned by mutation-autofix (old pin 84bf5434, killed by tests/features.py)
- custom_components/heatpump_optimizer/optimizer.py:6209 RETURN_DEL: pinned by mutation-autofix (old pin 0531d42a); killed here by the census drivers

The ninth old pin, the charge ceiling's `optimizer.py:6209 CLAMP_DROP` survivor_triage record (0531d42a, `equivalent`), argued from the fixed 20 °C room; it is re-anchored on the new line (c52b53d0), the equivalence argued from the option's 35 °C maximum and the fixed 35 °C `cop_flow_reference_temp` that bounds the bisection from below.

The diff arm, `python3 tools/audit/seat/mutant_run.py --diff a181b4980a...HEAD --path custom_components --report-only --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` over every drawn mutant at c53a94bd22: 8 SURVIVED, six of them since killed by the checks above (dhw_planner 307 LINE_REVERT and RETURN_DEL, 676 LINE_REVERT and STMT_DEL, 941 CONST_SWAP; optimizer 1359 CONST_SWAP). The two left:

- custom_components/heatpump_optimizer/thermal_model.py:3724 LINE_REVERT (`self.params.dhw_store if store is None else store,`): equivalent, the line above resolves `store` the same way; not a site the CI lane draws (ci_predict lists none at it), so no triage record is owed.
- custom_components/heatpump_optimizer/sysid.py:251 CONST_SWAP (the slab row's right-hand side `0.0` to `1.0`): a constant that predates this diff, on a line it changed only in the tank row's room term; not a site the CI lane draws (ci_predict lists none at it). Carry: dismissed: pre-existing constant the room does not reach, no CI-lane site

## Null control

- Option unset against an explicit 20 °C: every trajectory of six plants bitwise equal ("null control: every plant's trajectories at an explicit 20 °C room equal the option unset, bit for bit"); every census reader equal at unset and 20 °C.
- Goldens: `PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/env_drift.py --all a181b4980afbc8872e431c4f27b75932fdfd3599` reads `NO UNCLAIMED DRIFT: 56 scenario(s) checked` and `NO STALE FIXTURE: 56 committed fixture(s)`: every solve fixture byte-identical to the merge base. The one fixture that moves is `config_flow` (float-free): the new section, every leaf "present on one side only", claimed in tests/golden/claimed_drift.txt and re-recorded with `golden.py --record --only config_flow`; the claim list is replaced by this one line (main's five `coord_*` lines were #4014's diff).
- Stored learner state: neither learner's store payload gains or loses a key, and no loader reads the room; seeded rates equal in every room (`## Setup matrix`).

## Figures

At `df624d4bc13c09e68d70b220fe9b51f18a864ca6`, PYTHONPATH=tests/hastub, this host (x86_64, OPENBLAS_CORETYPE Haswell):

- tests/features_model.py: ALL 66 FEATURE CHECKS (MODEL SEAM) PASSED, 25 of them this diff's (41 at the merge base): `PYTHONPATH=tests/hastub python3 tests/features_model.py`
- the same under every kernel CI draws: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`
- readers driven: 21, the AST enumeration's output, compared as a set to the census's drivers (`_tr_readers` against `_TR_DRIVERS`); null control: a mutant removing a read (`sysid_held`) turns that check red
- fixed ambient names in production code: `const.DHW_COOLING_REFERENCE_AMBIENT_TEMP` 3, `thermal_model.TANK_ROOM_AMBIENT_TEMP` 3 (`_tr_fixed_ambients`), against 27 lines naming `TANK_ROOM_AMBIENT_TEMP` (imports and its definition included) and 3 naming `BUFFER_AMBIENT_TEMP` at the merge base: `git grep -c TANK_ROOM_AMBIENT_TEMP a181b4980a -- custom_components` and `git grep -c BUFFER_AMBIENT_TEMP a181b4980a -- custom_components`, summed
- a 200 L tank's coast from 55 to 20 °C: 168 h (the cap; 20 °C is the room) in a 20 °C room, 113.8 h in an 8 °C room: `ThermalModel(ThermalParameters(tank_room_temp=r, dhw_enabled=True)).dhw_coast_hours(55.0, 20.0)`
- structure: STRUCTURE RATCHET PASSED, every row at or under its cap: `python3 tests/structure.py`. First draft read class_excess_loc +13, max_class_loc +2, module_excess_loc +22; paid in code, not raised: the dropped `ambient_temp` parameters, `TANK_ROOM_AMBIENT_TEMP`'s and the new constants' comments compressed (the learned-rate statement moved to `async_learn_cooling`'s docstring, a module under its limit), and the coordinator's sweep reading `params.dhw_store` in place of a new local.
- Architecture score: `python3 tools/audit/archscore/score.py --diff a181b4980afbc8872e431c4f27b75932fdfd3599` reads `Architecture score: dS +0.0000 NULL`
- scope: `python3 tests/closure.py select --diff a181b4980afbc8872e431c4f27b75932fdfd3599` reads `MODE: SCOPED -- 37 script(s) run, 3 scoped out`; run at this head as `GATE_SCOPE=auto GATE_SCOPE_BASE=a181b4980afbc8872e431c4f27b75932fdfd3599 GOLDEN_MODE=drift GOLDEN_REF=a181b4980afbc8872e431c4f27b75932fdfd3599 bash tests/run.sh`: `39 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN`, exit 0 (tests/features.py ALL 6461 FEATURE CHECKS PASSED and tests/entities.py ALL 2896 ENTITY CHECKS PASSED among them)
- `python3 dev/audit/harnesses/features_freeze.py --check`: FEATURES FREEZE: HOLDS (0 refusal(s)); the new section homes to `model` (`--seam tests/features_model.py`)
- `python3 tests/env_drift.py --claims-only a181b4980afbc8872e431c4f27b75932fdfd3599`: claims hygiene ok

## Red checks

- `tests / mutation` at `be0a6a613715` (job 145806575577; the same refusal at `29b91f724ce5`, job 145785694348): `MUTATION TABLE REFUSED -- 997 unpinned site(s) against 989 at the ratchet base 004f30d3f57a, 8 of them added by this diff`. Predicted by `tools/pr/ci_predict.py` before the pull request opened: the eight ADDED UNPINNED sites under `## Unpinned sites`. The cheaper detector exists and ran: `tools/pr/ci_predict.py` inside `prepr.sh`, 8 s here, which is how they are named above. The local `mutant_run.py --pin-killed` run (the prepr step) did not run on this head, so the pin is `unmeasured`; mutation-autofix (`mutation-pins`, pending at this head) commits it (`ci-autofix.md`), and the reviewer re-checks this line after that commit.
- `tests / closures` at `29b91f724ce5` (job 145785973198): `UNDER-SCOPED: tests/features_model.py really reads 15 file(s) the committed closure does not list`, one stale closure, caused by this diff's new reads. `closures-autofix` re-derived it on Linux and committed `tests/closures.json` as `be0a6a613715` (`ci: re-record closures`), the head this body is for. No cheaper detector exists for a seat on this host: the closure derivation is Linux-only (`gate-scoping.md` bars a full `derive_closures.sh` off Linux), so the CI job is the detector and the autofix the standing repair, at no seat cost.

## Forward-carry

- Outdoor placement: a buffer standing outdoors needs a room that follows the outdoor sensor per step. The number option takes a yearly mean; a per-step room changes the DHW planner LP's constant gain `UA·T_room·dt/C` into a per-step series and the buffer loss into a per-step input, an owner product question (a second option or an entity) the 2026-12-05 decision did not cover. Carry: R11-D12-tank-ambient (roster Carry 0, folded on handoff/audit-r11-roster at 349b688c7d; pending an owner product ruling, not built here)
- The hot-water idle floor's default (`DEFAULT_DHW_IDLE_MIN_TEMP`, 20 °C) is documented in `DhwPlanner._build_dhw_requirements`'s docstring as "the tank's ambient temperature, i.e. no requirement at all"; in a colder room it is a real floor. Measured: a 200 L tank reaches 20 °C after 113.8 h in an 8 °C room (`## Figures`), past any planning horizon, so the floor binds only on a tank left idle for days. Carry: dismissed: binds past 113.8 h only, measured above
- dev/audit/rounds/round10/D2/s1/m1_thermal.py perturbs `tm.TANK_ROOM_AMBIENT_TEMP`, which no longer reaches any loss, and dev/audit/rounds/round9/D3/s2/witness.py passes `ambient_temp=15.0` to `simulate_dhw_step`, which no longer takes it. Both are earlier rounds' evidence; the live harness of the same identities, dev/audit/rounds/round11/D2/s1/golden_identities.py, is ported here to `p.tank_room_temp` and the store's room. Carry: dismissed: earlier rounds' evidence records stay as written

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


