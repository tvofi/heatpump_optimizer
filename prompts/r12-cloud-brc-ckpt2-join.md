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
HPO_SEAT_KEY: role=fixer group=r12-cloud-brc-ckpt2-join model=inherit
- Role/Topic: `fixer` / `r12-cloud-brc-ckpt2-join`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `f24cf262ab6f829b5e3bc269699020f3df1e315d`
- Expected return ref(s): `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-join`

---

Assemble **Big Batch Checkpoint 2** cleanly on top of **`f24cf262ab6f829b5e3bc269699020f3df1e315d`** (`origin/handoff-wip/r12-brc-ckpt2`, strictly FF over Checkpoint 1 `22fe976d3a` — NEVER rewrite `..f24cf262ab`!) on free `cloud-3`!

**SPEED RULE**: Do NOT run a multi-hour `mutation_table --pin-killed` loop over 145 sites! Focus strictly on joining the 4 landed BRC branches + fixing Finding 2's exact known failures + clearing `structure.py` (`rc=0`) + running the 5 fast/medium verification scripts so Checkpoint 2 freezes cleanly in ~20–25 min!

## Exact Steps
1. Fetch `--no-tags` all 5 refs:
   - Base: `origin/handoff-wip/r12-brc-ckpt2` (`f24cf262ab6f829b5e3bc269699020f3df1e315d`)
   - `origin/handoff-wip/r12-cloud-brc-f3456` (`f24cf262ab..d49e6ad3a5`: Findings 3, 4, 5, 6 + 6 mutation pins)
   - `origin/handoff-wip/r12-cloud-brc-l1-tankmem` (`f24cf262ab..42fc1106bf`: Lost-Work L1 `tank_memory` + `duty_switch.note_charge`)
   - `origin/handoff-wip/r12-cloud-brc-speed-c` (`f24cf262ab..ba0c4087f6`: `-35%` general per-eval speedup)
   - `origin/handoff-wip/r12-cloud-brc-small-rad` (`f24cf262ab..2508095016`: restored small-radiator check)
   - Check if `origin/handoff-wip/r12-cloud-brc-hotwater-f1` exists when you reach step 3; if it exists, cherry-pick it LAST!
2. Checkout `f24cf262ab6f829b5e3bc269699020f3df1e315d` and cherry-pick all 4 landed BRC branches (`f3456`, `l1-tankmem`, `speed-c`, `small-rad`) cleanly on top.
3. **Fix Finding 2's exact remaining failures (NO `getattr(..., default)` in production!)**:
   - `tests/features_surface.py:3692`: give `_fh_pass()` stand-in real `ThermalParameters` (not `SimpleNamespace` lacking `combi_heat_stop_c`).
   - `tests/guard_pins.py`: fix call sites `:14580` (`a[9][0]` -> read by keyword), `:14691`, `:14713`, `:16182` and stale expectations `:9059`, `:9022`.
   - `tests/features_model.py`: fix the 2/1186 fails (`active combi migrates to unasked planned as layered (share 0)` and `comfort_band.py:combi_store_needs:163` reading `dhw_setpoint` through its named reader).
   - `tests/config_flow_steps.py`: fix the 2/1445 `building` untouched-page reload fails.
4. **Clear `tests/structure.py` (`rc=0`, ZERO budget raises!)**:
   - Trim `module_excess_loc` cleanly in `zone_physics.py`/`valve_store.py`/`thermal_model.py` until `python3 tests/structure.py` exits `rc=0` and `tools/policy/budget_raise_gate.py --base a5b4956115 --head HEAD --pr 0` exits `rc=0`.
   - Touch **ZERO rows** in `tests/stress_budgets.json` (up or down!).
5. **Verify at committed HEAD (exact unpiped `rc` + verbatim last line + NOT RUN list)**:
   - `python3 tests/guard_pins.py`
   - `python3 tests/features_surface.py`
   - `python3 tests/features_model.py`
   - `python3 tests/features_dhw.py`
   - `python3 tests/config_flow_steps.py`
   - `python3 tests/physics_metamorphic.py` (explicitly noting `2z_no_valve` energy-balance check!)
   - `python3 tests/structure.py`
   - `python3 tests/comment_ratchet.py`, `python3 tests/closure.py canonical`, `python3 tests/closure.py no-copies`
6. Author & Committer: `tvofi <70032254+tvofi@users.noreply.github.com>`. Push ONLY to `refs/heads/handoff-wip/r12-cloud-brc-ckpt2-join` and stop cleanly.
