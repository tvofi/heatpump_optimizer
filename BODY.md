Answers the HACS default-catalog review (hacs/default PR 14201, changes requested 2026-11-26): the integration's state-changing actions are registered through Home Assistant's `async_register_admin_service` (`homeassistant.helpers.service`), and the card hides the controls that call them from a non-admin user (`hass.user.is_admin`). Per the owner's ruling of 2026-12-02 (route A), the minimum Home Assistant rises to **2025.6.0**: at 2025.2.0 the helper takes no `supports_response` and discards the handler's return value, so seven of the eight actions would lose their response; at 2025.6.0 it forwards `supports_response` and returns `await task` (read once from the 2025.6.0 wheel's `helpers/service.py`, wheel sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9, `_async_admin_handler` and `async_register_admin_service`). Earlier releases 2025.3.0 to 2025.5.x were not bisected, by the ruling.

Size: L (16 production registrations, the card, the stub, the floor raise across hacs.json, README, docs, the nightly floor image and the floor-names snapshot).

## Classification of every registered action

Rule: every `hass.services.async_register` / `async_register_admin_service` call in `services.async_register_services` (16, enumerated by `tests/features_surface.py`'s registry census, "every other registered action is plain (registered: sixteen)"), classified by what its handler writes.

| action | writes | class | supports_response |
|---|---|---|---|
| `set_thermal_parameters` | entry options (the thermal model) | admin | none |
| `apply_schedule` | entry options (the schedule), reload | admin | optional |
| `apply_topology` | entry options (layout, positions, tanks), reload | admin | optional |
| `assign_entity` | entry options (entity assignment), reload | admin | optional |
| `factory_reset` | options, learned state, stores (after an undo snapshot) | admin | optional |
| `debug_collect` | `start` writes the debug option (reload); `stop` finalizes the bundle; `status` reads | admin, whole action | optional |
| `reset_heat_loss_learners` | learned state | admin | optional |
| `restore_learned_snapshot` | learned state | admin | optional |
| `run_optimization` | nothing persistent: a re-solve | plain | none |
| `set_mode` | operating mode, the select entity's own state | plain (operational control, as the entity) | none |
| `set_away` | away override in the coordinator store, the away entities' state | plain (operational control, as the entity) | none |
| `set_boost` | boost window, the boost switches' state | plain (operational control, as the entity) | none |
| `apply_manual_plan` | a manual override of the plan | plain (operational control) | optional |
| `clear_manual_plan` | removes that override | plain (operational control) | optional |
| `simulate_plan` | nothing (a priced what-if) | plain, read-only | only |
| `diagnose_interval` | nothing (a residual attribution) | plain, read-only | optional |

`debug_collect` is gated whole rather than split: its `start` writes an entry option and `stop` finalizes a bundle of entity states and configuration, and the only reader of `status` is the card's debug row, which a non-admin no longer draws. A split would add a seventeenth action name for a read nobody else makes, and break automations calling `debug_collect` with `status`. The eight gated are exactly the reviewer's eight (`reset_heat_loss` is registered as `reset_heat_loss_learners`). The operational controls stay plain: each mirrors an entity any user may already operate.

Registration is one code path: each admin action is `async_register_admin_service(hass, DOMAIN, SERVICE_..., partial(handler, hass), schema=..., supports_response=...)` with its previous `supports_response`.

## Card

`isAdmin(hass)` (only an explicit `hass.user.is_admin === false` hides; the backend refuses either way) gates: the inbox buttons whose actions end in an admin action (`ADMIN_ACTS`: assign, apply_dhw, apply_valve, adopt_refit, restore_snapshot, debug_start; the row's advice still renders), the what-if Save, the setup tank bar and sensor picker, the layout editor's toggle, and the health page's debug row, which no longer calls `debug_collect` at all for a non-admin. The sensor picker (`assign_entity`) is refused at its one opener, `SetupPage.openPicker`, so every route into it is closed for a non-admin: the diagram's own click, the inbox's Assign, the Health checklist's Assign and the advisor ranking row (the #4043 review's block). `openSetupSlot` changes page only when the picker opened; the advisor ranking draws its rows as text without the act hint, and the Health checklist's Assign follows the inbox's `ADMIN_ACTS` rule. Every other part renders unchanged. Alternative not taken: disabling instead of hiding leaves controls that only fail.

## Head

bf9ef1845fb3c10f4ca1f7e1128a10c01d0f8f7c (handoff/r11-owner-hacs-admin-services), two commits over the PR head e7fcca41a1fa6fafb836345678f5bcec3400e208: 75b22f3e answers the review's block (the picker gate moves into `SetupPage.openPicker`); bf9ef184 repairs two reds CI read at e7fcca41 (`tests / closures`, and five of `nightly-ha (stable)`'s seven contract failures), both test-side. Merge base with origin/main 1951a954a9f008194ce10c6b527b8447c436ec71; the delta measured 2026-12-03 UTC. The figures below the delta's own lines were measured at bd6e548b on 7c9ffb60 and the delta does not reach them (card only).

## Mutation proof

- Production: `custom_components/heatpump_optimizer/services.py` replaced by main's (every `async_register_admin_service` line back to `hass.services.async_register`), in a `git archive HEAD` copy, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `195 of 579 FEATURE CHECKS (surface) FAILED`, every failure in the admin span: for each of the eight actions, x12 (six install shapes, with and without the optional sensors), "`<action>`: a non-admin is refused with Unauthorized, nothing written" and "`<action>`: an unknown user is refused with UnknownUser"; plus "the admin gate wraps exactly the eight actions that write configuration or learned state", "every other registered action is plain (registered: sixteen)" and "each admin action keeps its response mode through the helper". Restored: the run was in the copy.
- Card: `isAdmin` changed to `return true;` in a `git archive HEAD` copy (after `tests/plan_view.py`), `node tests/card.mjs`: `6 CARD CHECK(S) FAILED`, exactly the six non-admin checks: "admin gate: non-admin what-if panel omits Save but keeps Apply", "admin gate: non-admin double press never calls apply_schedule", "admin gate: non-admin inbox keeps its rows and try_degree but no admin action buttons", "admin gate: non-admin setup page still draws the diagram but no tank bar or layout toggle", "admin gate: non-admin click on a sensor slot opens no picker", "admin gate: non-admin health page never calls debug_collect and draws no debug row". The worktree's card was never edited.
- Card, the review delta (at 75b22f3e, each in a `git archive HEAD` copy, after `tests/plan_view.py`, `node tests/card.mjs`): (A) the line `if (!isAdmin(this.host.hass)) return false;` deleted from `SetupPage.openPicker`: `3 CARD CHECK(S) FAILED` -- "admin gate: non-admin advisor ranking row opens no picker and stays on the page", "admin gate: SetupPage.openPicker itself refuses a non-admin", "admin gate: non-admin click on a sensor slot opens no picker" (the diagram's closure no longer carries its own copy of the gate). (B) the Health checklist predicate `(admin || !ADMIN_ACTS.has(act))` removed: `1 CARD CHECK(S) FAILED` -- "admin gate: non-admin health checklist keeps the power step but no Assign". Failing first: the four new checks failed at e7fcca41's card (`4 CARD CHECK(S) FAILED`, exactly those four) and pass at 75b22f3e.

## Null control

- The read-only actions (`simulate_plan`, `diagnose_interval`) run for the non-admin and the admin on every shape (`[<shape>] <action> (read-only) runs for user-id|admin-id`), at the head and in the mutated copy alike.
- A call with no user (an automation) reaches `debug_collect` and answers on every shape; an administrator reaches every admin handler, and `reset_heat_loss_learners` returns its `{"reset": [...]}` response through the helper.
- The 384 non-admin-span checks of `tests/features_surface.py` pass with main's services.py and with the fix.
- Card: an admin user, and a hass with no `user`, keep every control (the file's existing checks run without a `user`).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: ALL 579 FEATURE CHECKS (surface) PASSED at the head; 387 of them in the admin span (`grep -c "^  ok.*\] "`).
- Install shapes driven, each with and without the optional sensors (`heat_pump_power_entity`, `buffer_tank_temp_entity`): space heating only, space and hot water, combi tank, two zones, hybrid (backup heater), outside source (wood furnace with flue detection). Hot water only: residue, the config flow has no key that turns space heating off (`config_flow.py`, `const.py`), so no such install can be built.
- `node tests/card.mjs`: ALL CARD CHECKS PASSED, 16 `admin gate:` checks (`grep -c "ok    admin gate:"`), at 75b22f3e.
- Class enumeration (the review's block): rule `grep -n "\.openPicker(\|openSetupSlot(\|[^.]openPicker(" heatpump-optimizer-card.js` less the definitions, plus every `callService(` (12) read for its service name. Picker routes, each now through the gate in `openPicker`: the setup diagram's click and keyboard (`SetupPage.attach`, two listeners on one closure), `openSetupSlot` from the advisor ranking row (`attachAdvisorPage`) and from the inbox/Health `assign` act (`attachAdvisorInbox`, which `attachAdvisorPage` binds on every page, so the Health checklist's Assign takes it too -- a route the review did not list). Admin `callService` sites (8 of 12): `debug_collect` (health debug row, gated), `apply_schedule` x2 (inbox `apply_dhw`, `ADMIN_ACTS`; what-if Save, gated), `assign_entity` x2 (inbox `apply_valve`, `ADMIN_ACTS`; picker Save, behind `openPicker`), `restore_learned_snapshot` (inbox `adopt_refit`/`restore_snapshot`, `ADMIN_ACTS`), `apply_topology` x2 (tank bar, gated; layout editor save, gated by its bar). The other 4 (`set_boost`, `apply_manual_plan`, `clear_manual_plan`, `simulate_plan`) are not admin actions. `callApi` (2) are history GETs. Null control: with the `openPicker` gate deleted the enumeration's routes reopen (mutant A above).
- `node tests/card.mjs` needs `NODE_OPTIONS=--max-old-space-size=8192` on this seat's node 26.13.1; it runs out of heap at the default, at e7fcca41 and at the fix alike.
- `tests/ha_contract.py --contracts-only` under real Home Assistant 2026.12.0 (`pip install homeassistant==2026.12.0` into a scratch venv, `homeassistant.const.__version__` 2026.12.0): `7 of 70 contracts FAILED` at 75b22f3e's `tests/ha_contract.py` (CI's figure, reproduced: the five `_admin_gate` contracts raise `TypeError: ... unexpected keyword argument 'description_placeholders'`, plus the two `helpers.typing` ones); `2 of 70 contracts FAILED` at bf9ef184, the two `helpers.typing` ones. Stub provider at bf9ef184: `PYTHONPATH=tests/hastub python3 tests/ha_contract.py` rc 0, 118 ok lines.
- `tests/closures.json` at bf9ef184: `git diff 75b22f3e bf9ef184 -- tests/closures.json` adds exactly 10 lines, each `tests/hastub/homeassistant/helpers/service.py`, one per script CI named UNDER-SCOPED (`grep UNDER-SCOPED:` over job 143966159692's log, 10 lines).
- Scoped gate for the delta: `GATE_SCOPE=auto GATE_SCOPE_BASE=e7fcca41 GOLDEN_MODE=drift GOLDEN_REF=1951a954 ./tests/run.sh`: `MODE: SCOPED -- 9 script(s) run, 29 scoped out`; all green but `tests/entities.py` (`1 of 2850 ENTITY CHECKS FAILED`, twice: "a measured script's late-writing descendant is waited for, not recorded as nodata". Its instrument, `tools/coverage/coverage_tree.sh` `wait_descendants`, reads `/proc` and returns at once off Linux (its line 170, stated in its comment), so the check cannot pass on this macOS seat; the delta touches neither file. Linux CI is the authority). Then for bf9ef184: `GATE_SCOPE=auto GATE_SCOPE_BASE=75b22f3e ...`: `MODE: SCOPED -- 10 script(s) run, 28 scoped out`; env_drift (`--all`), features, boost_duration, doc_claims, config_flow_steps, ha_contract, manual_plan, layout and harness_headers ok, entities the same single macOS-only check. Against the merge base the scope reads `MODE: FULL` (the PR touches `.github/`), left to CI. `python3 tests/structure.py`: STRUCTURE RATCHET PASSED at 75b22f3e.
- `PYTHONPATH=tests/hastub python3 tests/ha_contract.py`: stub provider passes, 118 ok lines (new: 5 `async_register_admin_service` contracts, `Unauthorized`, `UnknownUser`, inventory for `Context`). The same file with `--contracts-only` under real Home Assistant 2025.6.0 (`homeassistant.const.__version__` 2025.6.0, installed from PyPI into a scratch venv): ALL 70 contracts PASSED, the seven new ones and the existing floor-drift ones included.
- `python3 tests/ha_floor.py record --tag 2025.6.0`, sources from the 2025.6.0 wheel: `RECORDED tag=2025.6.0 answers=212 true=189 false=23 undecidable=0`; diff against the 2025.2.0 record is the tag and two added true answers (`module:homeassistant.helpers.service`, `name:homeassistant.helpers.service:async_register_admin_service`); `python3 tests/ha_floor.py check`: `RESULT checked=151 missing=0`.
- `tools/audit/archscore/score.py --diff 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c`: Architecture score: dS +0.0142 IMPROVES (card_clone_copies 101 -> 100).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: C43, C44 and C45 (the floor in hacs.json, the README badge and the requirement line) read `documented='2025.6.0' measured='2025.6.0'`, true; its C43 expectation literal moved from 2025.2.0 to 2025.6.0, without which C43 read false; no other row moved.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: ALL 2851 ENTITY CHECKS PASSED (the hacs.json floor check now at 2025.6.0; the features.py freeze at its 106609 recorded lines).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: ALL 449 checks PASSED (the README floor pins at 2025.6.0; the comment ratchet).
- `PYTHONPATH=tests/hastub python3 tests/arch_score.py`: ALL 280 ARCHITECTURE SCORE CHECKS PASSED; `tests/arch_score_head.py`: ALL 18 PASSED.
- `tests/closures.json`: `tests/features_surface.py` re-recorded by `derive_closures.sh --single` (153 files, now with `tests/hastub/homeassistant/helpers/service.py`); its recorded seconds 6.0 -> 36.2, the twelve shape set-ups.
- Scope: `tests/closure.py select` reads `MODE: FULL` (the diff touches `.github/`), so CI runs every script.

## Architecture score

dS +0.0142, no row worse. A standalone `tests/admin_services.py` was written first and dropped: it adds one script to the every-script-once count, a `tests/ci_budgets.json` raise; the span went to the surface seam script, whose closure already held `services.py` (`features_freeze.py` maps `services` to `surface`).

## Release notes (for the stamper)

First item, under Action needed: **Home Assistant 2025.6.0 or newer is now required** (was 2025.2.0). Update Home Assistant before this release: HACS offers it only to 2025.6.0 and newer. Then: eight actions (`set_thermal_parameters`, `apply_schedule`, `apply_topology`, `assign_entity`, `factory_reset`, `debug_collect`, `reset_heat_loss_learners`, `restore_learned_snapshot`) need an administrator; a non-admin user's call is refused with Unauthorized, and the card hides those controls for them. Automations and scripts are unaffected.

## Red checks

Read at e7fcca41 (CI run 47019142792); this head has not run yet.

- `tests / closures`: UNDER-SCOPED, ten scripts (boost_duration, config_flow_steps, doc_claims, entities, env_drift, features, golden, ha_contract, harness_headers, manual_plan) read `tests/hastub/homeassistant/helpers/service.py`, a file this PR adds, that their closures did not list. Repaired in bf9ef184 by adding it to exactly those ten lists. Cheaper detector: `prepr.sh` step 6b's closure recording, which the scoped-prepr ruling (tvofi, 2026-11-15: `PREPR_SKIP_CLOSURES=1`) leaves to CI and its autofix. The cost was accepted there, so no new detector.
- `tests / closures-autofix`: `skip-failed-recording`, because `tests/features.py` and `tests/stress.py` exited 1 while being recorded under the tracer, so the bot made no repair. The repair above is the one it would have made. The two exits happen only under recording (`tests / fast` and `tests / mutation` are green for both at e7fcca41), and CI re-records on the next push.
- `tests / nightly-ha (stable)`: 7 of 70 contracts failed on Home Assistant 2026.12.0. Five were this PR's `_admin_gate` contracts, whose fake registry refused the `description_placeholders=` keyword that 2026.12.0's `async_register_admin_service` forwards. Repaired in bf9ef184; under real 2026.12.0 the count goes 7 -> 2. The remaining two (`helpers.typing.UndefinedType`, `helpers.typing.UNDEFINED`) are upstream's 2026.12 change, not this diff: `fix/r11-outside-duty-ledger-kept`, which shares none of this PR's files, fails the same two (2 of 64, run 47033827653). Cheaper detector: none exists before an upstream release; this lane is it.
- `tests / nightly-status`: the main nightly's own `nightly-ha (stable)` and `slow`, not this branch's code.
- `pr-contract`: this section did not name `tests / closures`; it now does.
- `gate`: the aggregate of the above.
- Local only, this seat: `tests/entities.py` "a measured script's late-writing descendant is waited for, not recorded as nodata" fails on macOS. `tools/coverage/coverage_tree.sh` `wait_descendants` reads `/proc` and returns at once off Linux (its line 170), so the check cannot pass here. No file in this diff touches it; Linux CI decides.

## Forward-carry

none

## Friction

none
