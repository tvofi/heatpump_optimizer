Fix review: blocked e7fcca41a1fa6fafb836345678f5bcec3400e208 class-open: card advisor ranking row opens the assign_entity picker for a non-admin (attachAdvisorPage -> openSetupSlot -> SetupPage.openPicker, ungated)

bus-nonce: f574e48ca346ea547ebdf79331b646fb

Round 1 (first review; full scope).

## Block

The body claims the card hides every control that calls an admin action from a non-admin. It lists the gated surfaces: the inbox `ADMIN_ACTS`, the what-if Save, the tank bar, the sensor picker, the layout toggle and the debug row. One route to the picker is not gated. A ranking row on the advisor page (`attachAdvisorPage`, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:11541-11550`) calls `openSetupSlot` (`:11561`), which calls `host.setup.openPicker` directly (`:14315`). The diff gates only the setup page's own click closure in `SetupPage.attach` (`:14514`), not the method. `SetupPage.pickerHtml` (`:14143`) draws the picker, with its `.sp-save`, for any user. That Save calls `assign_entity` (`:14720`), one of the eight admin actions. The backend still refuses the call with Unauthorized, so this is the "controls that only fail" outcome the body rejects as the alternative not taken.

Demonstrated: `ev/probe_advisor_nonadmin.patch` sets `user: { is_admin: false }` on the advisor-page card of `tests/card.mjs`'s existing #1269 scenario, before its own row click, in a `git archive` copy of the head. It prints `PROBE: non-admin advisor row click -> page=setup pickerKey=buffer_tank_temp_entity sp-save drawn=true` (`ev/card_probe_advisor_nonadmin.txt`). No `admin gate:` check fails, because none drives this route.

Enumeration used: the callers of `openPicker`/`openSetupSlot` in the card. There are three: the setup page's closure (gated), the inbox `assign` act (gated by `ADMIN_ACTS`) and the advisor ranking row (ungated). It is the only open seam. Every `callService` of the eight admin actions in the card was read; the others are all behind a gate.

Remedy, at the owner seam: gate `SetupPage.openPicker` itself, or `openSetupSlot`, rather than each caller. Add an `admin gate:` check that clicks a non-admin advisor row and asserts that no picker opens.

## Findings

## Evidence

- RESULT head: e7fcca41a1fa6fafb836345678f5bcec3400e208, `ev/HEAD.txt`. It matches the body's head and the PR's live head (`git ls-remote`). Roles diff `merge-base...origin/main -- dev/governance/roles/`: empty, so the contract read is current.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 with no conflict (`ev/merge_tree.txt`).
- RESULT mutation (backend): services.py replaced by the merge base's, in a `git archive` copy, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py` -> `195 of 579 FEATURE CHECKS (surface) FAILED`, rc=1 (`ev/surface_mutA_main_services.txt`). At the head: `ALL 579 FEATURE CHECKS (surface) PASSED` (`ev/surface_head.txt`). The body's 195/579 is reproduced.
- RESULT mutation (card): `isAdmin` -> `return true;` in a copy, after `tests/plan_view.py` -> `6 CARD CHECK(S) FAILED`, exactly the six non-admin `admin gate:` checks the body names (`ev/card_mutB_isAdmin_true.txt`). At the head: `ALL CARD CHECKS PASSED` (`ev/card_head.txt`). Reproduced.
- RESULT upstream: the 2025.6.0 wheel, downloaded from PyPI, has sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9, matching the body. `_async_admin_handler` refuses with UnknownUser/Unauthorized when a user id is present, then `return await task`. `async_register_admin_service` forwards `schema, supports_response` positionally (`ev/upstream_admin_helper_2025.6.0.txt`). The stub `tests/hastub/homeassistant/helpers/service.py` matches in order of effects; the only difference is HassJob versus a direct call, which the stub's docstring states.
- RESULT class (backend): `git grep` over `custom_components` finds 16 registrations, all in `services.async_register_services`, and no `async_register_entity_service`. Eight go through `async_register_admin_service` and they are exactly the body's eight. The backend class is closed.
- RESULT floor: `python3 tests/ha_floor.py check` -> `RESULT checked=151 missing=0 unrecorded=0 undecidable=0`.
- RESULT claims: `python3 tests/env_drift.py --all` -> `NO UNCLAIMED DRIFT: 56 scenario(s)`, `NO STALE FIXTURE: 56` (`ev/env_drift_all.txt`). The diff touches no golden or claim file.
- RESULT release fields: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (three-dot diff empty).
- CI: `merge_train.py classify ... --pr 4043` last printed `WAIT e7fcca41a1fa6fafb836345678f5bcec3400e208 pending: gate red: none`, rc=3 (`ev/classify_last.txt`). This verdict is a block on code, so it did not wait for green. No red is owed an answer at this head.
- Not re-derived: the body's figures for archscore dS +0.0142, ha_contract under real HA 2025.6.0 (70 contracts), entities 2851 and doc_claims 449. These are CI's heavy runs or need a venv this seat did not build. Re-derived: 579/195 and the six card failures (above), and the 16/8 census.
