Fix review: blocked aa3031365479b80b01ef54a388d5c770492f6bfb functionality-lost: on an install with one tank entry and one tank-less entry, set_thermal_parameters can no longer set dhw_windows or dhw_tank_volume on the tank entry, and the service has no entry_id to route around the refusal

bus-nonce: 98b959662718a7e45e58e9591689099f

Round 1 (first review of #4194; full scope).

## Block

- `handle_set_thermal_params` targets every loaded entry (`targets = _loaded_coordinators(hass)`, services.py:896). Neither `services.yaml` nor `SERVICE_SCHEMA_SET_THERMAL_PARAMS` has an `entry_id` field. `set_boost` and `apply_schedule` do have one (services.py:799, :1178). At the merge base, a call with `dhw_windows` or `dhw_tank_volume` on a two-entry install with mixed hot water stored the keys on the tank entry and dropped them on the tank-less one. At this head the whole call is refused, and nothing is written to either entry, including the tank entry's valid keys and `house_thermal_mass`. The PR's own row records this. Run against base production code, that row prints: `stored {'dhw_windows': '05:00-06:00', 'dhw_tank_volume': 150.0, 'house_thermal_mass': 12.0} / {'house_thermal_mass': 12.0}, refused None` (ev/mixed_install_base.txt). At the head the same row expects `refused ... nothing stored on either`, and it passes.
- So a mixed install loses this service's only path for setting hot-water windows or tank volume on the entry that has a tank. An automation that worked at the base now fails, and the options flow becomes the only route. `set_boost` refuses the same way, but its caller can pass `entry_id` to target the tank entry. `set_thermal_parameters` gives its caller no such route. The body's premise for the ruling was refusing "the way apply_schedule already refuses it", and apply_schedule is per-entry targetable. The body's Alternatives do not weigh the mixed install. Under the D12 owner order (every feature generalised for all setups), this row regresses a working feature.
- Ways to close it, for the fixer and the orchestrator to choose between: (a) give set_thermal_parameters an optional `entry_id`, honoured by `_loaded_coordinators(hass, call.data.get("entry_id"))`, so a mixed install can target its tank entry and the refusal stays whole-call; (b) refuse only when the call reaches no entry with hot water, and keep the per-entry drop for mixed targets; (c) the owner accepts the regression on the PR. Whichever is chosen, the matrix row for the mixed install must assert the chosen behaviour.

## Findings

- The two hot-water services differ on tank-less entries: `apply_schedule` still drops the keys through `_hot_water_kept`, while set_thermal_parameters now refuses. The body's Friction raises this with the orchestrator. It is unresolved at this head, and the block above changes how it should be answered (with an `entry_id`, a refusal in both services becomes consistent). Carry: dismissed: already put to the orchestrator in the PR body's Friction, and returned with this block for the same ruling

## Evidence

- Head reviewed: aa3031365479b80b01ef54a388d5c770492f6bfb (ev/HEAD.txt). Live head read through REST at review time: the same.
- CI: `merge_train.py classify aa3031365479b80b01ef54a388d5c770492f6bfb --pr 4194` printed `GREEN aa3031365479b80b01ef54a388d5c770492f6bfb pending: none red: none` (rc 0, ev/classify.txt). `tests / nightly-status` is red in the packet digest, outside the owed set (ev/owed_reds.txt), so it needs no answer.
- Merge with origin/main: `git merge-tree --write-tree origin/main aa3031365479b80b01ef54a388d5c770492f6bfb` gave rc 0, no conflict (ev/merge_tree.txt).
- Mutation proof, re-run by hand at the head (ev/mutants.txt). Each mutant was killed:
  - M1 `if not tankless:` changed to `if True:`: 9 of 576 surface checks failed, 2 of 72 boost checks failed.
  - M2 `if presence:` changed to `if False:`: 9 of 576 failed.
  - M3 `_refuse_presence_without_tank(params, targets)` changed to `pass` (the fix reverted): 9 of 576 failed.
  - M4 presence `is not None` changed to `is None`: 12 of 576 failed.
  - M5 boost guard changed to `if False:`: 2 of 72 failed.
  - M6 boost `and` changed to `or`: 2 of 52 failed.
  - M7 `not has_hot_water` changed to `has_hot_water`: 13 of 576 and 4 of 69 failed.
  The tree was restored clean after each mutant.
- Null control: with base production code, the PR's `tests/features_surface.py` prints `9 of 576 FEATURE CHECKS (surface) FAILED`, which matches the body's figure. At the head: `ALL 576 ... PASSED` and `ALL 72 BOOST DURATION CHECKS PASSED`.
- Kernels: `cloud-setup.sh --kernels` ran features_surface plus boost_duration under SkylakeX, Haswell, Sandybridge and Nehalem, with `red on none` (ev/kernels.txt).
- `vacuous_probe.py`: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- The diff does not touch VERSION, the manifest version, RELEASE_NOTES.md or tests/golden/.
- Figures not re-derived by this seat: the entities sample count (2926), features.py (6462), the structure ratchet, and archscore dS +0.0000. All are cited from the body, and CI's green gate covers them. The finder's harness is none, as the packet says, so this is a carry built from the group's surface checks.
