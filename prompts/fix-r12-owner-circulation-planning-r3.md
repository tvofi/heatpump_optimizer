## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host home directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-owner-circulation-planning model=pro
- Role/Topic: `fixer` / `r12-owner-circulation-planning`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `2ccf35ebc562910986729c342359667401ae7b94`
- Expected return ref(s): `refs/heads/handoff/r12-owner-circulation-planning`, `refs/heads/handoff-body/r12-owner-circulation-planning`

---

# Fixer (Round 3): `R12-OWNER-CIRCULATION-PLANNING` (`shutdown-ordering` block)

Role: `fixer` (`dev/governance/roles/fixer.md`).
Base / head to build on: `refs/heads/handoff/r12-owner-circulation-planning` at `2ccf35ebc562910986729c342359667401ae7b94` (already cleanly merged with `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0`, `merge-tree` clean `9d0e870505165305ae74f7c95cfa2dd3e3e8d131`).
Blocking verdict: `refs/heads/probe/pre-owner-circulation-planning-2ccf35eb-local` (`49367be0c2a6af5d3235771196ba9e6cc1c98b04`).
Return refs:
- Push updated code to `refs/heads/handoff/r12-owner-circulation-planning`
- Push updated `BODY.md` via `tools/audit/seat/body_push.sh` to `refs/heads/handoff-body/r12-owner-circulation-planning` (not only `handoff-wip/...-body`).

## Blocking finding to fix (`shutdown-ordering`)

`custom_components/heatpump_optimizer/off_restore.py:754-758` (`async_let_go`) awaits `_BEFORE_STOP` callbacks before setting `held.closing = True` and outside `STOP_WAIT_S = 10.0`, and `custom_components/heatpump_optimizer/circulation.py:227-232` (`async_stop`) awaits `off_restore.async_landed(hass, entry, SPACE)` before checking `_standing(entry).alone`. On Home Assistant stop:
- A hung `circulation_space` write or hanging `switch.circ` `turn_on` starves `pump_arbiter_supply` restore indefinitely (`TIMED_OUT hp=off closing=False armed=['pump_arbiter_supply']`).
- Cancellation/retry calls `_BEFORE_STOP` a second time because `held.closing` remained `False`.
- A concurrent `command(SPACE, False)` `turn_off` entering after `async_landed` returns passes `async_arm` and can execute `turn_off` after `turn_on` and after `closing=True`.

Required fix:
1. In `off_restore.async_let_go`: initialize `held.let_go_by` and set `held.closing = True` (using an explicit stop-time exemption for `SPACE`'s single `turn_on`, or a stop-only flag separate from arming) **before** awaiting `_BEFORE_STOP`.
2. Run `_BEFORE_STOP` inside a bounded `try ... except TimeoutError` / `finally` sharing `STOP_WAIT_S` (or reserving time for `_STOP_RESTORES`) so `pump_arbiter_supply` is always restored even if circulation hangs or raises, and `_BEFORE_STOP` never executes twice on retry.
3. In `circulation.async_stop`: check `_standing(entry).alone` **before** `off_restore.async_landed(hass, entry, SPACE)` so a non-stopped pump's hung write cannot stall shutdown.
4. Add failing-first tests in `tests/features_actuation.py` covering:
   - (a) a hung `circulation_space` write / `turn_on` with an armed `pump_arbiter_supply` (proving `pump_arbiter_supply` still restores within `STOP_WAIT_S` and `closing=True`),
   - (b) cancellation/retry does not double-run `_BEFORE_STOP`,
   - (c) a concurrent `turn_off` after `async_landed` returns cannot leave `switch.circ` off after shutdown.
5. Run mutation proof (`mutant_run.py` or manual mutant) on the new `async_let_go` / `async_stop` lines.
6. Run and report:
   - `python3 tests/structure.py` (no budget raises vs `origin/main`)
   - `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`
   - `PYTHONPATH=tests/hastub python3 tests/features_model.py`
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`
   - `python3 -I tools/audit/seat/ref_privacy.py`

## Non-blocking reviewer notes to clean up in the same pass
- Update `BODY.md` counts to match actual measured output (`tests/features_actuation.py` count, accurate `away.py` 9-line incoming `origin/main` merge note).
- In `tests/features_model.py`, move the `R12-OWNER-CIRCULATION-PLANNING` section header below the four `D3-s1-01` checks if trivial.
- Publish `BODY.md` to `refs/heads/handoff-body/r12-owner-circulation-planning` via `tools/audit/seat/body_push.sh`.

Privacy: never emit any absolute home directory path or local username in commits, logs, or `BODY.md`. Always fetch with `--no-tags`.
