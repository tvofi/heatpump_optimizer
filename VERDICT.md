Fix review: request-changes 04b1515cfc1898970e51d47c228030ee41f2e3e3

Second independent adversarial review of **G53 Row 2e (`R13-MESSAGE-PATH`)** from a detached worktree at `04b1515cfc1898970e51d47c228030ee41f2e3e3` against merge-base `4a56951fdb79024aee6ab0f2222a0be2eccc716f` (`origin/design/r13-message-path` `da1a06c1d6`, `origin/design-verdict/r13-message-path` `df4e4cd432`). No prior code-review verdict was read.

All tests were run locally on Mac with minimal focused reproducers (`repro_mp.py`, `logs/repro_head.log`, `logs/repro_base.log`); `hpo-burst` was not used.

Docs: 19 services (11 admin including `get_messages`, 8 open), `heatpump_optimizer_message` event, `cold_watch` alarm, `Outbox`/`messages_held`, `price_token_refused`, `notifications.yaml` blueprint | `seven`, `eight`, `18`, `19`, `get_messages`, `price_token_refused`, `lower_floor_modelled`, `solve_shortened`, `solve_worker_fallback`, `that switch` | `README.md:804`

## Blocking findings (all reproduced at head vs base)

1. **`cold_watch.py:59` — `STALLED` (36 h) resets on every >= 0.5 K floor change (day/night setback or mold-guard step)**
   - Code: `gained = was.gained if was.floors and was.floors[-1][1] == floor_c else None`. Any normal 1 K night offset (or 0.5 K mold-guard rounding step) changes `floor_c` every 8–16 h, resetting `gained` before `STALLED = 36 h` elapses and silencing a dead pump sitting above `away_floor - 2 K` for the full 5-day `FLOOR_MEMORY` ceiling (`120 h + 4 h HOLD`) — reducing `STALLED` back to the `--old` null control.
   - Base (`4a56951fdb`, `logs/repro_base.log`): `cold_watch` absent.
   - Head (`04b1515cfc`, `logs/repro_head.log`): `constant_20C_fires_at_h=41`, `day20_night19_fires_at_h=125`, `day20_night19p5_fires_at_h=125`.

2. **`notifier.py:546-556` — `Outbox.held_back` uses fixed `86400.0` s elapsed time instead of local wall-clock days (DST fall-back resend + spring-forward drop)**
   - Code: `missed = max(0, math.ceil((since - at) / timedelta(days=1)))` and `waited = utc_elapsed_seconds(until, at) > missed * 86400.0`.
   - On a DST fall-back morning (25 h day, `Europe/Stockholm` `2026-10-24 -> 2026-10-25`), a daytime non-urgent message delivered live at `07:30 CEST` (after `answered=07:00 CEST`, outside quiet hours `22:00..07:00`) has `missed=1` and `elapsed=24.5 h > 86400 s`, so it is **falsely re-sent** at `07:00 CET`.
   - On a DST spring-forward morning (23 h day, `2026-03-28 -> 2026-03-29`), a missed quiet-hours message from `2026-03-28 06:30 CET` (`answered=2026-03-27 07:00 CET`) has `missed=1` and `elapsed=23.5 h < 86400 s`, so it is **silently dropped**.
   - Base (`4a56951fdb`, `logs/repro_base.log`): `Outbox` absent.
   - Head (`04b1515cfc`, `logs/repro_head.log`): `normal_day_0730_resent= []`, `dst_fallback_0730_resent= ['plan_stale']`, `dst_springforward_missed_0630_returned= []`.

3. **`notifier.py:668-680` — `Notifier.messages_held` advances `self._read[reader] = until` across unrequested groups (and `groups=[]`)**
   - Code: sets `self._read[reader] = until` unconditionally whenever `reader` is truthy, even when `groups` filtered out other standing messages (or when `groups=[]`, e.g. all notification switches turned off in the blueprint). A subsequent call for another group (or after enabling a switch) silently loses those held-back messages.
   - Base (`4a56951fdb`, `logs/repro_base.log`): `messages_held` absent.
   - Head (`04b1515cfc`, `logs/repro_head.log`): `first_house= ['plan_below_comfort_floor'] second_settings= []`; `empty_first= [] after_empty= []`.

4. **`notifier.py:173` — `_held_floor` reads `floors_at(...)[0]` even when zone 0 is unheated (`emitter_share == 0.0`)**
   - Code: `held = min(floor, floors_at(dt_util.as_local(when))[0])`, unlike `pump_schedule.measured_beside_floor` (`pump_schedule.py:131`), which skips zone groups with `emitter_share <= 0.0` to pick the first heated zone's floor. When zone 0 is unheated (e.g. `15.0 °C`) and zone 1 is heated (`20.0 °C`), `_comfort` suppresses a 3 K shortfall (`room=17.0 °C`) as `kept=True`.
   - Base (`4a56951fdb`, `logs/repro_base.log`): `_held_floor` absent (`_comfort` used payload `floor_c=20.0`).
   - Head (`04b1515cfc`, `logs/repro_head.log`): `zone0_unheated_15_zone1_heated_20_room_17: kept= True slight= True floor='15.0'`; control `(20.0, 15.0)`: `kept= False slight= False floor='20.0'`.

5. **contract: docs-false — `README.md:804`**
   - States `"The other seven — running the optimizer, mode, away, boost, the manual plan, the simulation and the interval diagnosis — are open to every user"`, omitting `clear_manual_plan`. `docs/configuration.md:1992` correctly says `"The other eight"`.
   - Base (`4a56951fdb`, `logs/repro_base.log`): `services: admin=10 open=8 total=18` (`README` had `"eight"`).
   - Head (`04b1515cfc`, `logs/repro_head.log`): `services: admin=11 open=8 total=19`, `README:804: 'which run with no user, can call them. The other seven — running the'`.

## What was run

| Command | SHA | RC | Result | Log |
|---|---|---:|---|---|
| `PYTHONPATH=tests/hastub:tests:custom_components python3 repro_mp.py` | `04b1515cfc` | 0 | All 5 blocking bugs + 2 non-blocking code notes reproduced; `store_schema.admitted` returned `True`; `services: admin=11 open=8 total=19` | `logs/repro_head.log` |
| `PYTHONPATH=tests/hastub:tests:custom_components python3 repro_mp_base.py` | `4a56951fdb` | 0 | Confirmed `cold_watch`, `Outbox`, `messages_held`, `messages`, `up_now`, `withdraw` absent at base; `_comfort` used `floor_c=20.0`; `services: admin=10 open=8 total=18` | `logs/repro_base.log` |
| Translation parity & placeholder check (`strings.json` vs `en`/`sv`/`de`/`fi`/`nb`/`da`) | `04b1515cfc` | 0 | `strings.json == en.json`; all 6 languages `miss=0 extra=0 ph_bad=0` | inline in review |
| `git diff 4a56951fdb...04b1515cfc -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md` | `04b1515cfc` | 0 | Empty diff (untouched) | inline in review |

## What was not run

- Full test suite (`entities.py`, `features*.py`, `guard_pins.py`, `ha_contract.py`, `structure.py`, `mutation_table.py`, `env_drift.py`) and live Home Assistant harnesses (`r13_cold_alarm.py`, `r13_message_start.py`) — scoped local Mac review only per assignment; `hpo-burst` was not used.
- `blueprints/automation/notifications.yaml` inside a live Home Assistant Jinja engine (template branches traced manually).

## Notes

- Note: mixed-button-url: `notifier.py:689` (`_message`) picks `ids[0]`'s `button`/`url` when `messages.due` bundles an `event` and a `notice` of the same group (`due_bundle=[['plan_stale', 'solve_failures']]`, `ev_first_url=/config/integrations/integration/heatpump_optimizer`, `nt_first_url=/config/repairs`, `logs/repro_head.log`). `blueprints/automation/notifications.yaml:196-203` similarly uses `mine[0]`'s `tag`/`url`/`button` when merging morning messages per `entry_id`. Carry: `R13-MESSAGE-PATH`
- Note: substring-id-collision: `issues.py:322` (`up_now`) checks `entry_id in issue_id` for `store_version_` (`up_now_for_heat_sees_heat_2=True`), and `issues.py:381` (`withdraw`) checks `f"_{entry_id}_" in f"{issue_id}_"` (`after_withdraw_a_entry_a_b_still_exists=False`, `logs/repro_head.log`). Low risk on 26-char ULIDs, real bug on prefix-overlapping IDs. Carry: `R13-MESSAGE-PATH`
- Note: docs-order: `docs/automations.md:191` places `"The action needs an administrator when a person calls it; an automation runs it."` before introducing `heatpump_optimizer.get_messages`. Carry: `R13-MESSAGE-PATH`
- Note: merge-conflicts: `git merge-tree --write-tree origin/main 04b1515cfc` reports content conflicts across `README.md`, `__init__.py`, `const.py`, `icons.json`, `services.py`, `services.yaml`, `strings.json`, all 6 translations, `docs/architecture.md`, `docs/configuration.md`, `dev/audit/rounds/round4/D6/claims.*`, `tests/closures*`, `tests/entities.py`, `tests/features*.py`, `tests/golden/*`, and `tests/structure_budgets.json` (main advanced past `4a56951fdb`). Carry: PR integration
- Note: store-schema: `store_schema.admitted("notifier", ...)` returned `True` with `sent`, `told` (including `at=None`), `read`, and `cold` (`logs/repro_head.log`). dismissed: verified compatible
- Note: translation-parity: `strings.json == translations/en.json` and all 6 translations match keys and placeholders (`miss=0 extra=0 ph_bad=0`). dismissed: verified clean
- Note: price-token-refused: `coordinator.py:3850` raises `ConfigEntryAuthFailed` after `rooms.was_read`, halting HA coordinator refreshes, so `price_token_refused` accurately states `"you get no message if the house gets cold"` in all 6 languages. dismissed: verified accurate
