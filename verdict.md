Fix review: blocked bc888b2a3e65d4aa75610d114d4d296cabcc09f8 harness: restart arm models a Home Assistant stop as an unload, which upstream never performs

bus-nonce: 9ba46fbccd3af050d6bdd31476d0ea54

Round: first.

## Block

The PR claims a Home Assistant restart is fixed, but the checks that prove it run against a restart Home Assistant never produces.

- **What upstream does.** In venv-ha's `homeassistant/config_entries.py` (2026.12.0), `ConfigEntries._async_shutdown` (lines 2458-2462, listening on `EVENT_HOMEASSISTANT_STOP`) only calls `entry.async_shutdown()`. That method (line 1098) only runs `async_cancel_retry_setup()`. A stop does not call `async_unload_entry`. Evidence: `ev/upstream_stop_does_not_unload.txt`.
- **What the tests do.** `tests/features_actuation.py` `_rb_scn` defines its `restart` arm as "unload, then a new process". Every restart check depends on that injected unload: "ruling B: across a Home Assistant restart the persisted deferral keeps the plan's mode", the 8 `D12 cell ... & restart=restart` cells, the night-register restart check and the restart-remove check. At the base they fail only because of the injected unload.
- **The real path, measured.** `ev/probe_true_restart.py` is my copy of `_rb_scn` plus one arm, `truerestart`: no unload, then a new hass, a new entry and a setup over the same store. It writes no row at the base production (`ec99a2d6cf`) and none at the head, for both ssss and dddd (`ev/probe_true_restart.out`). Measured that way, the PR's restart checks show nothing about a real restart, at either end.
- **What follows.** The body's cause ("After a restart the select read Heating + DHW because of the unload's own hand-back") cannot explain a Heating + DHW reading after a real Home Assistant restart. Two readings are possible:
  - The contributor's CSV restarts were Home Assistant restarts. Then the restart half of the defect has a cause this PR has not measured, and the title's "A restart ... no longer hands the pump select back" is unproven.
  - They were integration reloads. Then the restart arm, the docs and the docstring are wrong.

  The finder's harness (the CSV replay) has not landed (body `## Friction`), so the head does not settle which.
- **Owed.** Two things:
  - A restart arm that drives the upstream stop (no unload), with the base reading that shows whether the CSV's restart symptom reproduces. Where it does, the cause and a check that fails at the base. Where it does not, the restart claims are dropped from the title, `docs/configuration.md` ("or at the next start after Home Assistant stops"), and `off_restore.py`'s new "Unload grace" sentence ("A Home Assistant stop defers too: its timer dies with the process, and the next start's setup decides").
  - The persisted deferral still has a real use: an unload whose 300 s timer is still pending when Home Assistant stops. A check or the body should name that case as the scope of the restart rule.

## Findings

- The "a Home Assistant stop included" premise appears on main before this PR, in `__init__.py`'s unload comment, `room_record.py:92` and `docs/heat-curve.md:217,290`, and upstream does not support it. Carry: dismissed: pre-existing on main and outside this diff; the re-cut owed above decides the one sentence this PR adds, and a seat with a live group on the unload seam takes the rest

## Evidence

- Head measured: `bc888b2a3e65d4aa75610d114d4d296cabcc09f8`, the PR's live head (REST `pulls/4265`). Merge base: `ec99a2d6cf`. `git merge-tree --write-tree origin/main <head>` exits 0: no conflict.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the head prints `ALL 171 FEATURE CHECKS (ACTUATION SEAM) PASSED`. At the authored code head `f38caa0ba9` it prints `ALL 165 ...`, which is the body's figure; main's merge adds the other 6. Log: `ev/features_actuation_head.log`.
- Base null: the head's tests run with production restored to `ec99a2d6cf` print `FAIL #3529 (ssss)`, then `FAIL #3529 (dddd)`, then `AttributeError: ... 'UNLOAD_GRACE_S'`, as the body says (`ev/features_actuation_baseprod.log`).
- Mutation (step 1): `register_release(ROW, _release_row)` without `keeps=` turns 14 checks red, including both #3529 rows (`ev/mutant_row_without_keeps.log`). The reload fix is not vacuous.
- `vacuous_probe.py --head HEAD --base ec99a2d6cf --body <PR body>` prints `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0`.
- Step 5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched in the three-dot diff.
- Reload path: judged sound. Removal runs `async_expire` before `async_forget`. Disable is final through `disabled_by`, which upstream sets before the reload (`async_set_disabled_by`). The double unload pass arms one timer. A setup that fails before `runtime_data` is set leaves the timer to hand back through `LetGo`.
- CI: `merge_train.py classify <head> --pr 4265` printed `WAIT ... pending: gate red: none` on every poll, 23:21 to 23:24 UTC (`ev/classify.log`). The packet's earlier `gate` failure reads as superseded. CI did not settle my verdict, which is a block.
- Comms: `seat_comms.sh` init, heartbeat and ckpt ran, and no command arrived.
