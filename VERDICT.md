Fix review: merge 4182ad2b7326188a61e6a66a1c6e22331ba454b9

bus-nonce: b24ee72d8808afad093d7427523d91cb

Round 2 (delta over the reviewed head aa3031365479b80b01ef54a388d5c770492f6bfb, the packet's `## Review scope: delta`).

## Previous findings

- Round 1 block `functionality-lost` (a mixed tank/tank-less install could not set `dhw_windows` or `dhw_tank_volume` on its tank entry): resolved by option (a). `SERVICE_SCHEMA_SET_THERMAL_PARAMS` gains `vol.Optional("entry_id"): cv.string`, and `handle_set_thermal_params` resolves `targets = _loaded_coordinators(hass, params.pop("entry_id", None))` (services.py:902). The matrix row for a mixed install with `entry_id e0` now asserts that each key is stored on e0 only. At this head it passes, and it fails when the routing is mutated (Mx1 below).
- Round 1 Findings item (apply_schedule drops the keys, set_thermal_parameters refuses them): the body's Friction answers it with its own Carry. With `entry_id` on both services, they now differ only in refusing versus dropping, not in whether the tank entry can be reached. I raise no new finding.

## Widened scope (step 12)

- Path: `custom_components/heatpump_optimizer/services.py` `handle_set_thermal_params`, lines 899-990. Risk: the handler resolves `targets` from `entry_id`, so any per-entry check that still read `_loaded_coordinators(hass)` would judge entries the call never writes. I read the whole handler at the head. The windows parse, `_refuse_presence_without_tank`, the quiet-window refusal, the deadband check, both zone refusals and the write loop all iterate `targets`. None of them reads the loaded set again. `params.pop` runs before any check or write, so `entry_id` never reaches `async_update_thermal_params`. An unknown or unloaded `entry_id` is refused by `_loaded_entries` (services.py:629-641), the same resolver that `set_boost` and `apply_schedule` use. Without `entry_id`, `targets` is every loaded entry, exactly as before.

## Findings

none

## Evidence

- Head reviewed: 4182ad2b7326188a61e6a66a1c6e22331ba454b9 (ev/HEAD.txt). Live head read through REST: the same (ev/live_head.txt). Role contract diff since the merge base: empty.
- CI: `merge_train.py classify 4182ad2b7326188a61e6a66a1c6e22331ba454b9 --pr 4194` printed `GREEN 4182ad2b7326188a61e6a66a1c6e22331ba454b9 pending: none red: none` (rc 0, ev/classify.txt). `tests / nightly-status` is red in the packet digest. It is outside the owed set (`tests / mutation`, `tests / typing`, `validate / validate-hacs`; ev/owed_reds.txt), so it is owed no answer. The body's `## Red checks` answers the two earlier `tests / fast` reds (state b, with no countermeasure) and the `tests / mutation` prediction.
- Merge with origin/main: `git merge-tree --write-tree origin/main 4182ad2b...` returned rc 0 with no conflict (ev/merge_tree.txt).
- Mutation proof, hand mutants run at the head in a detached worktree. The kill command was `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, and the tree was restored clean after each mutant (ev/mutants.txt):
  - M0, the head with no mutant: `ALL 600 FEATURE CHECKS (surface) PASSED`.
  - Mx1, `entry_id` ignored (popped, then targets set to every loaded entry): 6 of 600 failed.
  - Mx2, `_refuse_house_fields_on_two_zones` given every loaded entry: 1 of 600 failed.
  - Mx3, `_refuse_zone_fields_on_one_zone` given every loaded entry: 1 of 600 failed.
  - Mx4, `params.pop` changed to `params.get`, which leaves `entry_id` in the written params: 8 of 600 failed.
  - Mx5, `_refuse_presence_without_tank` given every loaded entry: 2 of 600 failed.
  Each mutant is killed for the reason the fix states: routing to the named entry, or keeping `entry_id` out of the stored options. My Mx2 and Mx3 reproduce the body's own hand-mutant figures (1 of 600 each).
- `vacuous_probe.py --head 4182ad2b... --base <merge-base> --body <PR body>`: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt). This matches the body's Figures line.
- D12 matrix (owner order): the reached axes are DHW (tank, tank-less, mixed), control-surface routing (`entry_id` none, or each entry) and zones (one-zone beside two-zone). Each row of the body's two tables is an `R.check` in `tests/features_surface.py`. The rows without `entry_id` are the null control. The body's base-production run gave 10 of 600 failed, all of them `entry_id` store rows. I did not re-run that and cite it from the body. My Mx1 is the same check from the production side.
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py`, `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, each kernel `ALL 600 FEATURE CHECKS (surface) PASSED` (ev/kernels.txt). My first invocation passed the command as one quoted string, and every kernel exited 127 without starting the test. I re-ran it with `env` as shown.
- The diff does not touch VERSION, the manifest version, RELEASE_NOTES.md or tests/golden/.
- Figures I did not re-derive are cited from the body, and CI's green gate covers them: features.py 6462, entities 2926, claims_true=123, harness_headers 112, and the structure ratchet. The finder's harness is none, as the packet states.
