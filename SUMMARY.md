STATUS: FINAL

# R12 pre-intake, D8 verifier, lens 1 of 3 (V1 reproduce), baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Input: r12pre/find/D8-k1 (4), D8-k2 (2), D8-k3 (3) = 9 findings, all examined. For each one: harness re-run at the clean baseline in a detached worktree, stated perturbation applied and re-run, null control read, and method attacked under lens V1 (verifier.md steps 1 and 3 plus the perturbation). Every metric is a deterministic count; load1 ranged from 0.47 to 2.3 and thread_factor was 1.00 where printed. Security or privacy findings dropped: 0.

## Verdicts: confirm 8, refute 1, void 0
| id | verdict | baseline -> perturbed |
|---|---|---|
| D8-k1-1 | confirm | state_raises 2 -> 0, attrs_raise 2 -> 0 |
| D8-k1-2 | confirm | schedule_step_power_missing_dhw 24 -> 0 |
| D8-k1-3 | confirm | breeze_flat_preheat 172 -> 0 (null calm 0/0) |
| D8-k1-4 | confirm | state_reserved_word 27 -> 0 |
| D8-k2-1 | confirm | dup_name_global_en 1 -> 0 (sv stays 1) |
| D8-k2-2 | confirm | friendly_name_collisions 84 -> 0; same-title null 84 |
| D8-k3-1 | **refute** | harness 2+2 -> 0+0, but a first-registration probe reads 0 -> 0 |
| D8-k3-2 | confirm | option_gated_enabled_dead 1 -> 0 |
| D8-k3-3 | confirm | matrix_false_enabled 3 -> 0 |

## Points for the judge
- D8-k3-1 refute: the harness registers each entity with the feature already in the entry, a state no real setup path produces. CONF_POWER_ENTITY and the peak tariff are set only in options steps; modbus_prefill, device_prefill and the setup assistant's SETUP_KEYS do not carry them. HA reads entity_registry_enabled_default only at first registration, so the claimed fix moves the reachable count 0 -> 0. Only the fix's re-enable-on-option-change half would touch the remaining behaviour.
- D8-k1-1 consequence correction: in homeassistant 2025.2.0 (the manifest floor), update_coordinator.py:175-178 async_update_listeners has no try/except, so the claimed 'Unexpected error updating listener' log line does not happen. The exception leaves the refresh, and later listeners in that loop may miss the cycle. The reading stands; the severity may differ.
- Null-control parts not reproduced: D8-k1-2's 'feat_dhw reads 12' arm is not among opstate.py's cells; D8-k1-1's cycle-by-cycle stop was not re-run.
- D8-k3-3 overstates 'no violation class gated': tests/entities.py:13985-14014 gates two classes on the ordinary install.
- D8-k2-1: the harness reads strings.json; translations/en.json is byte-identical at baseline, so a fix must edit both.
