Fix review: request-changes 1fdd7cf40fcd2c33dc327f713441eddccde91fc1

# Second Independent Adversarial Review: R13-SAFE-STOP

Reviewed head: `1fdd7cf40fcd2c33dc327f713441eddccde91fc1`
Branch own base (`origin/handoff-wip/r13-hold-ledger-d`): `9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb`
Current `origin/main`: `5d4513b465e22e06619aaa85cc5be2b5debe917a`
Design note read: `f3cdc32374f99de5e9fc6bd52cca5776fa173add` (second design review approve: `7b1db95113d11365bf5f163d63f8ae37b5af2dee`)
Seat: second independent adversarial reviewer (no seat id in this environment; no builder conversation or first review read).

VERSION, manifest version, and `RELEASE_NOTES.md`: untouched vs `9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb` (`logs/06-git-checks.log`).
Worked example `#4243`: not present in `docs/`, `README.md`, `.github/`, or `custom_components/heatpump_optimizer/strings.json` (only existing unrelated `#4243` code comments in `duty_ledger.py`, `heat_energy.py`, `inputs.py`, `pump_signals.py`).
Translations: all 6 languages (`da`, `de`, `en`, `fi`, `nb`, `sv`) match `strings.json` keys and placeholders (`{sensors}`, `{value}`) (`logs/05-targeted-cf-sc.log`).
No local edits left in either detached worktree.

## Blocking Findings

Every blocking finding below is reproduced by `repro_safe_stop.py` at head (`logs/03-repro-head.log`) vs base (`logs/02-repro-base.log`), where `power_switch`, `CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES`, `home_assistant_stops`, `_still_off`, `TIMED`, and `Hold.last_off` do not exist.

1. **Optimizer's own `switch_supply(True)` triggers `came_on()` via `hold.last_off` (corrupts proof and raises false repairs)** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 logic: came_on-on-own-turn-on`)
   - Where: `custom_components/heatpump_optimizer/power_switch.py:208-219, 351-355` and `custom_components/heatpump_optimizer/off_restore.py:822`.
   - Mechanism: Integration service calls carry `user_id=None`, so `write_record.by_person(new)` is `False`. During `switch_supply(..., on=True)`, `key` is in `held.writing`, not `held.busy`, so `_watch_hold` invokes `came_on()` whenever the entity flips `off -> on` before `_note_landed()` clears `hold.last_off` (including synchronously during `blocking=True` `async_call`, or after a raised/late `turn_on`). `_note_sending(st, True)` clears `st.sent_off`, `st.repeats`, and `st.pause_start` and sets `st.returned = False`, so `_last_off(entry)` falls back to persisted `hold.last_off`, and `came_on()` does not check `_last_on(entry)`.
   - Impact (reproduced in `logs/03-repro-head.log`):
     - `[F1a]` Own `turn_on` at 120 min on a relay with no timer records `came=True came_min=120 came_back=True`.
     - `[F1b]` Two normal 40 min pauses ended by own `turn_on` record `other_min=40 other_twice=True` (raises repair `setup_check_home_assistant_stops`).
     - `[F1c]` On a proven working relay with repeats at 30/60/90 min, two normal 120 min pauses ended by own `turn_on` see wiped `st.repeats=0` and `hold.last_off` from minute 90, recording `other_min=30 other_twice=True` (false repair).
     - `[F1d]` Raised `turn_on` at 120 min followed by `state -> on` records `came=True came_min=120`.
   - Fix direction: return early in `came_on()` when `_last_on(entry)` is `True` (and consider guarding `key not in held.writing` only if careful not to mask a genuine relay return during an unrelated off write; better to gate specifically on `_last_on(entry)` and clear/ignore until our `on` settles). Add tests covering synchronous and raised/late `switch_supply(True)` at `N`, at `40 min` twice, and after repeats.

2. **`bare_retry` landing while `switch_reads` is `False` passes `repeat=True` on the initial off** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 logic: bare-retry-counts-as-repeat`)
   - Where: `custom_components/heatpump_optimizer/power_switch.py:323, 370-371`.
   - Mechanism: When an initial `switch_supply(False)` fails/raises (`st.bare_retry = True`) but the relay actually flipped off late, the retry enters line 313 (`switch_reads is False and not _last_on`), `off_again` returns `True` (`sent is None`), line 321 is skipped (`bare_retry` is `True`), and line 323 calls `_order(..., repeat=True, bare_retry=True)`. `_note_landed()` sets `st.repeats = 1` on the first off ever sent.
   - Impact (reproduced in `logs/03-repro-head.log`):
     - `[F2a]` Proven-never relay returning at `N` (120 min) takes `if repeats >= 1:` and records `repeat_failed=True came=None` (false repair).
     - `[F2b]` No-timer relay staying off past `N+5` (126 min) takes the `else:` branch of `_mark_elapsed` and records `held_past=True not_back=None` (false proof).
   - Fix direction: pass `repeat=not st.bare_retry` (and `repeat=False` when `_last_off(entry) is None`).

3. **Unproven no-timer relay receives `held_past=True` at `N + 7` after the post-window repeat** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 logic: held-past-without-return`)
   - Where: `custom_components/heatpump_optimizer/power_switch.py:240, 250-262, 370-371`.
   - Mechanism: On an unproven switch with no timer (`N=120`), at `t=126` `_mark_elapsed` sets `not_back=True`, then `off_again()` returns `True` (126 > 125) and sends a repeat off (`st.repeats=1`, `st.pause_start` stays `t=0`). At `t=127`, `_mark_elapsed` enters the `repeats >= 1` branch with `pause_s = 127 > 125` and sets `held_past=True, held_at=127` even though the relay never came back on.
   - Impact (reproduced in `logs/03-repro-head.log`):
     - `[F3]` `not_back=True held_past=True` recorded on a relay with no timer.
   - Fix direction: only record `held_past` when `came_back(entry, config, now) is True` (or only allow repeat-proof once a return has been seen; note also whether a non-returning unproven relay should emit repeats at all or leave `S3` repeat behavior separate from `held_past`).

4. **60-day expiry deadlocks `_mark_elapsed` forever; `other_min` never expires** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 logic: proof-expiry-deadlock`)
   - Where: `custom_components/heatpump_optimizer/power_switch.py:202-205, 254-255, 261-262`.
   - Mechanism: `_mark_elapsed` checks `if not row.get("not_back"):` and `if not row.get("held_past"):` on the raw boolean flags instead of checking freshness (`_fresh(row, "fail_at", now)` / `_fresh(row, "held_at", now)`). Once either flag is set once, after `PROOF_FOR` (60 days) expires, `proof_status` returns `False`, and `_mark_elapsed` never refreshes `fail_at` or `held_at` again. Meanwhile `_record_return` compares `row.get("other_min")` with no timestamp expiry.
   - Impact (reproduced in `logs/03-repro-head.log`):
     - `[F4a]` Day 61: `held_past` is `False` before and still `False` after a full repeated pause past `N+5` (`stored_held_at` stuck at Day 0) — permanently stuck at `stop_not_seen_yet`.
     - `[F4b]` Day 61: `not_back` is `False` before and still `False` after `N+6` (`stored_fail_at` stuck at Day 0) — permanently stops raising the repair.
     - `[F4c]` Two button pushes at 40 min 300 days apart set `other_twice=True other_min=40`.
   - Fix direction: check freshness of `fail_at` / `held_at` in `_mark_elapsed` (and store/check freshness timestamp for `other_min`).

5. **User text and config flow contradict `power_switch.limit()` for `input_boolean.*` and `climate.*`** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 contract: docs-false`)
   - Where: `custom_components/heatpump_optimizer/config_flow.py:1646`, `custom_components/heatpump_optimizer/strings.json:949` (and `translations/{da,de,en,fi,nb,sv}.json`), `README.md:1162-1164`, `docs/setup.md:361,371-375,386`.
   - Mechanism: `config_flow._OPTION_FIELDS` gates `heat_pump_switch_return_minutes` on `_power_switch` (true for `switch.*`, `input_boolean.*`, and `climate.*`), while `power_switch.limit()` returns `None` for any entity not starting with `switch.`. `docs/configuration.md:760` accurately says "When set for a `switch.*`", whereas:
     - `strings.json:949` (and all 6 translations): *"While set, the optimizer repeats its off order every quarter of that time once verified, and lends mode and set-points back before each off and at a normal stop."*
     - `README.md:1163-1164`: *"...and if you entered **Switch auto-on timer**, it also returns the heat pump's mode and set-points."*
     - `docs/setup.md:361`: *"If you have entered **Switch auto-on timer (minutes)** (`heat_pump_switch_return_minutes`), a normal stop also lends the heat pump's mode and set-points back..."* (and line 386 mentions only `input_boolean`, not `climate.*`).
   - Reproduced in `logs/03-repro-head.log` (`[F6]`, `[F10c]`, `[F10d]`): `input_boolean.hp` and `climate.hp` both show the field (`cf_shown=True`), yet `limit=None`, `setup_check` emits `stop_no_timer`, and `STOP` issues `calls=[]`.
   - Fix direction: either restrict `when=` to `switch.*` (matching `limit()`) or update `strings.json` + all 6 translations + `README.md` + `docs/setup.md` to specify `switch.*` only (and clarify `climate.*` alongside `input_boolean.*`).

6. **Tip commit `1fdd7cf40fcd` (`off_restore._still_off`) has no test distinguishing the domain guard** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 mutation-vacuous: off_restore._still_off-domain-guard`)
   - Where: `custom_components/heatpump_optimizer/off_restore.py:937-938, 947`; `tests/features_actuation.py` `setup_warning_relay_on`.
   - Mechanism: `1fdd7cf40fcd` changed only `off_restore.py` and added no test. `setup_warning_relay_on` tests only `switch.hp` reading `"on"`.
   - Reproduced in `logs/04-mutation-still-off.log`: dropping `entity_id.startswith((*_ON_OFF, "climate."))` gives `warned=False` for `switch.hp='on'` (indistinguishable from head), whereas `number.x='5'` distinguishes head (`warned=True`) from the mutant (`warned=False`).
   - Fix direction: add assertions in `setup_warning_relay_on` (or sibling check) for a non-on/off entity reading `"5"` (must warn), `switch.hp` reading `"off"` / `"unavailable"` (must warn), and `climate.hp` reading `"heat"` (suppressed) / `"off"` (warn).

7. **In-memory `_SwitchState` drops `repeats`, `pause_start`, and `needs_lend` across restart** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 logic: restart-loses-pause-state`)
   - Where: `custom_components/heatpump_optimizer/power_switch.py:51-60`.
   - Reproduced in `logs/03-repro-head.log`:
     - `[F5]` Proven switch (`N=60`), repeats at 15/30/45 min, restart at 50 min, relay ignores repeats and returns at 60 min -> `repeat_failed=None other_min=15` (misses failed repeat and starts polluting `other_min`).
     - `[F5b]` Refused off then bare off lands (`needs_lend=True, lend={}`), restart before renewal -> renewal at 36 min skips lending (`renewal lent mode after restart=False`).
   - Fix direction: persist `pause_start`, `repeats`, and `needs_lend` alongside `last_off` (or inside `consumer_state(entry, SUPPLY)` cleared on disarm/on).

8. **Clean merge conflict introduced on `docs/configuration.md`** (`blocked 1fdd7cf40fcd2c33dc327f713441eddccde91fc1 conflict: merge-tree`)
   - `git merge-tree --write-tree origin/main HEAD` exits non-zero with 10 conflicting files (`logs/06-git-checks.log`). Nine (`README.md`, `off_restore.py`, `dev/audit/rounds/round4/D6/claims.{json,md}`, `docs/architecture.md`, `tests/closures.json`, `tests/features_actuation.py`, `tests/structure_budgets.json`, `tools/audit/product_reads.py`) are inherited from base `9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb`; `docs/configuration.md` is added by this branch.

## Notes (non-blocking or secondary defects to address with the blocking fixes)

- `Note: logic: setup_check verdict.key hashes the whole e.stop_devices tuple` (`setup_check.py:397`, reproduced `[F8]`): changing `lend_ok` on `pump_arbiter_space` changes `verdict.key` for `pump_arbiter_supply` (`ab1a4ede` -> `3aef3fea`), clearing an ignored repair and popping it up again. Hash only the verdict's own `StopDevice` (and `circ_controlled` for switch). Carry: R13-SAFE-STOP
- `Note: logic: repeat_failed=True leaves came_back() returning True` (`power_switch.py:132-135`, reproduced `[F9a]`): while `came_at` is fresh, the optimizer keeps repeating offs on a switch that already came on despite repeats. Decide explicitly whether `repeat_failed` should pause repeats until re-verified. Carry: R13-SAFE-STOP
- `Note: logic: async_restore(..., TIMED) drains held.left unconditionally` (`off_restore.py:738-739`, reproduced `[F9b]`): running `TIMED` (before a timed off or via `_lend_at_stop` at shutdown) restores unrelated `left` entries such as `heat_curve`, consuming shutdown budget and changing devices outside `TIMED`. Carry: R13-SAFE-STOP
- `Note: logic: switch_supply(on=True) returning Sent.OWED when unavailable leaves st.bare_retry=True` (`power_switch.py:308-310`, reproduced `[F9c]`): next pause skips lending before off (`lent on next pause=False`). Carry: R13-SAFE-STOP
- `Note: logic: _lend_then_order saves lend=True before _order fails/refuses off` (`power_switch.py:295`, reproduced `[F10a]`): after a rejected off, `consumer_state["lend"]` records `True` for all three timed keys until a bare retry lands. Carry: R13-SAFE-STOP
- `Note: logic: circulation_space masks switch QUESTION repair` (`setup_check.py:348`, reproduced `[F9d]`): `not_back=True` reports `unchecked: stop_circulation_blocks` instead of raising a repair when a circulation pump is controlled. Confirm whether masking failure repairs (not just `FITS`) is intended. Carry: R13-SAFE-STOP
- `Note: logic: async_setup keeps pump_arbiter_supply armed when relay already returned on during downtime` (`off_restore.py:947`, reproduced `[F10b]`): warning is suppressed, `pump_arbiter_supply` stays armed with stale `hold.last_off`, and a later non-person off triggers `not_back=True`. Carry: R13-SAFE-STOP
- `Note: docs-dev: pump_arbiter.py:53 docstring still names pump_arbiter.switch_supply as the writer` (moved to `power_switch.py`). Carry: R13-SAFE-STOP
- `Note: l10n: proof_status formats came_date using strftime('%B')` (`power_switch.py:149`), emitting English month names in non-English locales; `stop_not_covered_dhw` is reused for `pump_arbiter_space` lend failure. Carry: R13-SAFE-STOP
- `Note: env: tools/audit/seat/loop_ledger.py --propose-cause refused on shallow clone` (`logs/07-loop-ledger.log`). Carry: dismissed: environment clone is shallow; re-run in unshallowed CI/review environment if needed

Docs: heat_pump_switch_return_minutes (30-240 min, switch.* only, repeats every N/4 after proof, lends mode/set-points before off and at normal stop, 60-day proof window, setup_check rule home_assistant_stops + repair setup_check_home_assistant_stops) | heat_pump_switch_return_minutes, auto-on, normal stop, when Home Assistant stops, turns back on, pump_arbiter.switch_supply, 4243 | strings.json:949 (+ translations/{da,de,en,fi,nb,sv}.json), README.md:1163-1164, docs/setup.md:361,371-375,386 omit switch.* restriction (docs/setup.md:386 also omits climate.*); dev doc pump_arbiter.py:53 names moved switch_supply

## What was run

- `repro_safe_stop.py base` at `9e4fa3f13fad23d14dd8c097cd3dd1652a8795bb` -> exit 0 (`logs/02-repro-base.log`): confirms none of `power_switch`, `CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES`, `home_assistant_stops`, `_still_off`, `TIMED`, `Hold.last_off` exist at base.
- `repro_safe_stop.py head` at `1fdd7cf40fcd2c33dc327f713441eddccde91fc1` -> exit 0 (`logs/03-repro-head.log`): reproduces F1a, F1b, F1c, F1d, F2a, F2b, F3, F4a, F4b, F4c, F5, F5b, F6, F7, F8, F9a, F9b, F9c, F9d, F10a, F10b, F10c, F10d.
- Targeted inline mutation check on `off_restore._still_off` at `1fdd7cf40fcd2c33dc327f713441eddccde91fc1` -> exit 0 (`logs/04-mutation-still-off.log`): `MUT_DROP_DOMAIN` matches `HEAD` on `switch.hp='on'` (`warned=False`) and diverges only on `number.x='5'` (`HEAD`: `True`, `MUT_DROP_DOMAIN`: `False`).
- Standalone `_ss_cf_pins` + 6-language translation parity/placeholder check + `home_assistant_stops` rule check (8/8 checks) at `1fdd7cf40fcd2c33dc327f713441eddccde91fc1` -> exit 0 (`logs/05-targeted-cf-sc.log`).
- `git diff` on `VERSION`/`manifest.json`/`RELEASE_NOTES.md` and `git merge-tree --write-tree origin/main` at head and base -> exit 0 (`logs/06-git-checks.log`).
- `python3 tools/audit/seat/loop_ledger.py --propose-cause` -> exit 2, refused because clone is shallow (`logs/07-loop-ledger.log`).

## What was not run

- Full `tests/features_actuation.py` (including full `_ss_checks()` integration wrapper, since importing `tests/features_actuation.py` executes the entire suite; noted >20 min runtime on Mac).
- Full `tests/setup_check.py` (cancelled after >2 min with no output to stay within focused local checks on Mac; the new `home_assistant_stops` cases were executed standalone in `logs/05-targeted-cf-sc.log`).
- Full `tests/config_flow_steps.py`, `tests/entities.py`, scoped gate, mutation driver, `env_drift.py`, `carry_audit.py`, and CI checks (not loaded on `hpo-burst`).
- Live relay / pump hardware testing (not available in review environment).
- `loop_ledger.py --propose-cause` (refused: shallow clone).
