STATUS: FINAL
# D17 slice 3 (seat s3 of scopes.json D17: service, entity, blueprint) at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Slice rule: scopes.json D17 `seats` = [s1, s2, s3]; index 2 % 3 == k-1 = 2 -> s3 (axis service, entity, blueprint).
Enumerators (run from the baseline root):
- `python3 tools/audit/enumerate.py d17-features --kind service` -> 18 lines
- `python3 tools/audit/enumerate.py d17-features --kind entity` -> 18 lines
- `python3 tools/audit/enumerate.py d17-features --kind blueprint` -> 5 lines
universe=41

Findings: 11 (findings.jsonl). Harnesses: harnesses/ (run from the baseline root with PYTHONPATH=tests/hastub; harness paths are relative to this ref's root, copy into the tree or pass the path).
Per-item notes (documented effect, oracle, verdict, non-findings with command and number, leads): notes/<part>.md; parts with notes so far: svcA, svcB, entA, entB, bp.
Parts: svcA = services apply_manual_plan..factory_reset (9); svcB = reset_heat_loss_learners..suggest_settings (9); entA = buttons + climate + datetime (9); entB = switches (9); bp = blueprints (5).

## Coverage
universe=41 examined=41 not_reached=0 (items). Per enumerator: service 18/18, entity 18/18, blueprint 5/5.

## Findings (11), each harness re-run by the seat lead at the baseline, both readings quoted in findings.jsonl
| id | item | severity | one line |
|---|---|---|---|
| D17-k3-1 | service apply_manual_plan | medium | pins have no effect in comfort/boost mode while sensors report the override active (comfort=1 boost=1 auto=0; perturb 0/0/0) |
| D17-k3-2 | service apply_topology | medium | layout validated against stored config before the same call's dhw/wood toggles; wood off/on round trip leaves two_tank_4way on single_tank_valve (mismatches 3 -> 0) |
| D17-k3-3 | service set_mode (economy) | low | 15 C economy clamp applied before the 0.5 K night offset: allowed floor 14.5 C on 36/96 steps per cell, 144 total over 5 cells, 108 without worst (perturb 0) |
| D17-k3-4 | service run_optimization | low | "fewer than four price steps" refusal unreachable: horizon count includes learned prior (rows1 raised False -> True) |
| D17-k3-5 | service set_thermal_parameters | low | tankless entry: dhw keys refuse the whole call instead of "validated but not stored" (mass 10.0 -> 12.5) |
| D17-k3-6 | button run_system_identification / measure_power_response | medium | armed experiment and 30-day fit gap lost on restart (armed_after_restart 0 -> 1) |
| D17-k3-7 | climate.heat_pump_optimizer | high | thermostat override never reaches the comfort learner: options write reloads the entry before record_setpoint_override (overrides_counted 0 -> 8) |
| D17-k3-8 | switch.block_space (and block_dhw path) | high | under duty control the block zeroes published power but the pump stays in Heating with supply on (space_gate_open_under_block 1 -> 0) |
| D17-k3-9 | blueprint notify_on_manual_plan | medium | a notification per solve while slots are released (8 over 8 solves -> 1) |
| D17-k3-10 | blueprint notifications (monthly receipt) | low | wood-without-price "not counted" sentence never rendered (0 -> 1) |
| D17-k3-11 | blueprint notifications (input stale) | low | age_minutes null for a future timestamp makes round() raise; nothing sent (0 -> 1) |

(Numbering follows findings.jsonl; `source_id` keeps the sub-seat id.)

## Owed cell (D17.md): away step's weekend and holiday comfort fields
Held: with away on, 0/96 steps above the away temperature on a weekday, a weekend (23/22 pair), a holiday-calendar day (24/23 pair) and a weekend after restart; perturbation (setback leaves weekend/holiday fields) -> 96. Harness in harnesses/svcB_*.py, details notes/svcB.md.

## Non-findings
Every other item, with command and number, in notes/<part>.md (svcA 7, svcB 6 items whole plus the held halves of 3, entA 6, entB 8, bp 2 whole plus the reference sweep: 37 references, unresolved=0, perturb 1).

## Coverage gaps (within examined items)
- simulate_plan: "no plan yet" refusal and the rate-limit repeat answer (setup solves once in this wiring).
- restore_learned_snapshot: heat-loss refit accepted while the drift alarm is raised.
- suggest_settings: ai_task_entity path. set_boost: no entry_id with two entries. set_away: holiday hot-water windows minimum.
- export_tuning_brief: refusal with several entries loaded.
- measure_power_response / run_system_identification: the sweep and step test themselves (need a simulated mild night with a meter).
- block_dhw on a DHW-only current step not driven separately (folded into D17-k3-8).

## Harness notes
`tests/harness.py:FakeHass.async_create_task` closes spawned coroutines and `FakeConfigEntries` reload/unload/setup only record: a restart rig on them reports stored state lost. The harnesses here subclass to run tasks and route unload/setup to the real ones. bp_* harnesses pip-install jinja2 into a temp dir (network).

## Exposure
README.md, docs/ (configuration.md, how-it-works.md, automations.md), strings.json, services.yaml read as the oracle. DX0 count: 0.
