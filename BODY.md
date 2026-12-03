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

`isAdmin(hass)` (only an explicit `hass.user.is_admin === false` hides; the backend refuses either way) gates: the inbox buttons whose actions end in an admin action (`ADMIN_ACTS`: assign, apply_dhw, apply_valve, adopt_refit, restore_snapshot, debug_start; the row's advice still renders), the what-if Save, the setup tank bar and sensor picker, the layout editor's toggle, and the health page's debug row, which no longer calls `debug_collect` at all for a non-admin. Every other part renders unchanged. Alternative not taken: disabling instead of hiding leaves controls that only fail.

## Head

bd6e548b3f96a70708560c07f54f82d525f81fb4, on origin/main 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c (the merge base; measured 2026-12-02 to 2026-12-03 UTC).

## Mutation proof

- Production: `custom_components/heatpump_optimizer/services.py` replaced by main's (every `async_register_admin_service` line back to `hass.services.async_register`), in a `git archive HEAD` copy, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: `195 of 579 FEATURE CHECKS (surface) FAILED`, every failure in the admin span: for each of the eight actions, x12 (six install shapes, with and without the optional sensors), "`<action>`: a non-admin is refused with Unauthorized, nothing written" and "`<action>`: an unknown user is refused with UnknownUser"; plus "the admin gate wraps exactly the eight actions that write configuration or learned state", "every other registered action is plain (registered: sixteen)" and "each admin action keeps its response mode through the helper". Restored: the run was in the copy.
- Card: `isAdmin` changed to `return true;` in a `git archive HEAD` copy (after `tests/plan_view.py`), `node tests/card.mjs`: `6 CARD CHECK(S) FAILED`, exactly the six non-admin checks: "admin gate: non-admin what-if panel omits Save but keeps Apply", "admin gate: non-admin double press never calls apply_schedule", "admin gate: non-admin inbox keeps its rows and try_degree but no admin action buttons", "admin gate: non-admin setup page still draws the diagram but no tank bar or layout toggle", "admin gate: non-admin click on a sensor slot opens no picker", "admin gate: non-admin health page never calls debug_collect and draws no debug row". The worktree's card was never edited.

## Null control

- The read-only actions (`simulate_plan`, `diagnose_interval`) run for the non-admin and the admin on every shape (`[<shape>] <action> (read-only) runs for user-id|admin-id`), at the head and in the mutated copy alike.
- A call with no user (an automation) reaches `debug_collect` and answers on every shape; an administrator reaches every admin handler, and `reset_heat_loss_learners` returns its `{"reset": [...]}` response through the helper.
- The 384 non-admin-span checks of `tests/features_surface.py` pass with main's services.py and with the fix.
- Card: an admin user, and a hass with no `user`, keep every control (the file's existing checks run without a `user`).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: ALL 579 FEATURE CHECKS (surface) PASSED at the head; 387 of them in the admin span (`grep -c "^  ok.*\] "`).
- Install shapes driven, each with and without the optional sensors (`heat_pump_power_entity`, `buffer_tank_temp_entity`): space heating only, space and hot water, combi tank, two zones, hybrid (backup heater), outside source (wood furnace with flue detection). Hot water only: residue, the config flow has no key that turns space heating off (`config_flow.py`, `const.py`), so no such install can be built.
- `node tests/card.mjs`: ALL CARD CHECKS PASSED, 12 `admin gate:` checks.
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

none

## Forward-carry

none

## Friction

none
