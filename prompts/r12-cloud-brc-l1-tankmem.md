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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-l1-tankmem model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-l1-tankmem`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-l1-tankmem`

---

Implement Lost-Work Item **L1** (`origin/probe/pre-t-audit-lost-work @ 6c1a43fc8a`) cleanly as ONE atomic commit on top of `refs/heads/handoff-wip/r12-brc-ckpt2` (`f24cf262ab6f829b5e3bc269699020f3df1e315d`) on clean Linux cloud hardware!

## Exact Problem & Required Fix
With `combi_read_lower_probe=False` (mixed store or tank-in-tank combi), `tank_levels` honours it, but TWO places still leak the lower probe:
1. **`custom_components/heatpump_optimizer/tank_memory.py`** (3 edits from `origin/probe/pre-t-audit-lost-work:RESULT.md`):
   - `TankMemory.stand_in`: `if params.one_store:` -> `if params.one_store and params.combi_read_lower_probe:`
   - `TankMemory.stand_in` (buffer fallback branch): right after `room = assumed = params.buffer_room_temp`, add:
     ```python
     if params.one_store and not params.combi_read_lower_probe:
         return assumed, "assumed"
     ```
   - `TankMemory.async_fallback`:
     ```python
     buf_id = None if (params.one_store and not params.combi_read_lower_probe) else config.buffer_tank_temp_entity
     await self.async_note(now, ((dhw, config.dhw_temp_entity), (buffer, buf_id)))
     ```
2. **`custom_components/heatpump_optimizer/pump_arbiter.py`**:
   - Where `duty_switch.note_charge` is called, pass `one_store and combi_read_lower_probe` (NOT `one_store` alone!) so a lost top probe never falls back to the lower probe there either.
3. **TDD Tests (MUST run RED before edits -> GREEN after edits!)**:
   - Port `_r12_no_lower_leak` from `origin/handoff/r12-batch-t-r5-pinned:tests/features_dhw.py` into `tests/features_dhw.py` (checking BOTH `combi_read_lower_probe=False` -> top probe lost gives `45 C assumed` / buffer `20 C assumed`, AND null control `combi_read_lower_probe=True` -> still agrees / falls back cleanly!).
   - Add a focused test pinning the `pump_arbiter.py` `duty_switch.note_charge` call (`combi_read_lower_probe=False` passes `False` / does not fall back to lower probe, AND null control `combi_read_lower_probe=True` passes `True`!).
   - **Record exact TDD RED output BEFORE applying the production edits, and GREEN output AFTER!**
4. **Mutation Pins**:
   - Run `python3 tests/mutation_table.py --scope changed --base f24cf262ab6f829b5e3bc269699020f3df1e315d --pin-killed` (pinning every new mutant in `tank_memory.py` and `pump_arbiter.py`!), and confirm `python3 tests/mutation_table.py --scope changed --base f24cf262ab6f829b5e3bc269699020f3df1e315d --max 0` exits `rc=0`!

## Hard Constraints
- **Base**: `f24cf262ab6f829b5e3bc269699020f3df1e315d` (`origin/handoff-wip/r12-brc-ckpt2`). NEVER rewrite `..f24cf262ab`!
- **Author & Committer**: `tvofi <70032254+tvofi@users.noreply.github.com>`.
- **NO `getattr(..., default)` in production**; **NO budget raises**; do NOT touch `tests/structure_budgets.json`.
- **Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-l1-tankmem`** (do NOT push `handoff-body/*`, `handoff/*`, `probe/*`, `review/*`).

## Verification at Committed HEAD (exact unpiped `rc` + verbatim last line, plus list what was NOT run)
- `python3 tests/features_dhw.py`
- `python3 tests/features_actuation.py`
- `python3 tests/mutation_table.py --scope changed --base f24cf262ab6f829b5e3bc269699020f3df1e315d --max 0`
- `python3 tests/comment_ratchet.py`
- `python3 tests/closure.py canonical` and `python3 tests/closure.py no-copies`
Include the TDD RED -> GREEN proof AND all exact `rc` + last lines + NOT RUN list in the commit message body and queue status note, push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-l1-tankmem`, and stop cleanly.
