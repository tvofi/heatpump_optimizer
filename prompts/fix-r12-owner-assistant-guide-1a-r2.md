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
HPO_SEAT_KEY: role=fixer group=r12-owner-assistant-guide-1a-r2 model=pro
- Role/Topic: `fixer` / `r12-owner-assistant-guide-1a-r2`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-assistant-guide-1a-r2`, `refs/heads/handoff-body/r12-owner-assistant-guide-1a-r2`

---

# Fixer Task: R12-OWNER-ASSISTANT-GUIDE 1a (r2 — fix flow_meter None==None bug + clean rebase on origin/main)

Base: `origin/main` (`5058e9d1086f`).
Prior head: `refs/heads/handoff/r12-owner-assistant-guide-1a` (`534d26267a`, which accidentally sat on unmerged `d802c2075e` stack).
NOTE: `p0` (`c8553d64`) is SUPERSEDED by owner ruling 2026-12-26 and `design-verdict/r12-owner-assistant-guide` (`5b9be885` note 6) — do NOT include `p0`.

Independent review passed all 4 test suites (222 setup_check, 376 features_inputs, 217 assistant, 1339 config_flow_steps) and found 4 concrete blockers to fix:
1. **Bug in `custom_components/heatpump_optimizer/flow_meter.py:264` (`house_meter_page`)**:
   - `saved.get(p) == saved.get(k)` warns on `None == None` when `house_flow_meter_entity` is set, `apart.supply` is True (e.g. `mixing_valve_mode="manual"`), and both supply probes are absent — producing a spurious warning. It also misses cross-slot detection (`heat_pump_return` in `house_supply`).
   - Fix: require non-empty entity IDs before comparing and check cross-slot pairs too; add failing-first regression tests + null control!
2. **Clean rebase onto `origin/main` (`5058e9d1086f`)**:
   - Cherry-pick/replay ONLY the `1a` commits (`d802c2075e..534d26267a`, ~56 files) onto `origin/main`, dropping the unmerged `d802c2075e` ancestor stack and the 7 dead mutation ledger pins inherited from `8bc3ccc0dd`.
   - Resolve `docs/architecture.md`, `tests/closures_recorded/tests/typing_ruler.py.json`, and `tests/structure_budgets.json` (zero budget raises!).
3. **Fix `archscore/gate.py` `computed_attr_access 26->27`**:
   - Eliminate the +1 `computed_attr_access` (keep `<= 26`) so `tools/audit/archscore/gate.py` exits 0 with zero regressions!
4. **Also address review notes**:
   - `setup_history.py:263` (`async_report`): offload `review()` via `async_add_executor_job` matching `async_repairs`/`setup_page`.
   - `setup_history.py:201`: distinguish unseen mapped heater (zero recorded states) from always-off if simple and clean.

Run `tests/setup_check.py`, `tests/features_inputs.py`, `tests/assistant.py`, `tests/config_flow_steps.py`, `tests/structure.py`, `tools/audit/archscore/gate.py`, `tests/mutation_table.py --scope changed` (pin/kill new sites or document for autofix), and `ref_privacy.py --check`.
Push to `refs/heads/handoff/r12-owner-assistant-guide-1a-r2` + body to `refs/heads/handoff-body/r12-owner-assistant-guide-1a-r2`.
