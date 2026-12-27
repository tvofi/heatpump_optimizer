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
HPO_SEAT_KEY: role=fixer group=r12-owner-disinfection-cycle-clean model=pro
- Role/Topic: `fixer` / `r12-owner-disinfection-cycle-clean`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `d95d8286f6de10c7050606381564dd3a0d345ea0`
- Expected return ref(s): `refs/heads/handoff/r12-owner-disinfection-cycle-clean`, `refs/heads/handoff-body/r12-owner-disinfection-cycle-clean`

---

Cleanly isolate `R12-OWNER-DISINFECTION-CYCLE` directly onto `origin/main` (`5058e9d1086`):

Both `origin/handoff/r12-owner-disinfection-cycle` (`12d00c5a9769`, conflicted in `store.py`) and `origin/handoff/r12-owner-disinfection-cycle-ready` (`d95d8286f6de`, 550 files / +12941/-4024 carrying unrelated unmerged D2 / batch B / C / D / NZONE / #4871 stacks) cannot merge cleanly.
1. Extract ONLY the `R12-OWNER-DISINFECTION-CYCLE` changes onto a clean branch starting directly from `origin/main` (zero unrelated groups, zero `claimed_drift.txt` entries from other groups, adapting `store.py` DOMAINS to `store_schema.py` per #4945).
2. While isolating, also verify and fix two review findings in `custom_components/heatpump_optimizer/legionella.py`:
   - Line ~579: `self.cycle.note_peak(tank_c, now, self.sensor_step.coarsest_c)` vs `headroom_c` using `self.sensor_step.step_c` — confirm/fix so <3 readings or an integer reading after restart does not spuriously double allowed stall time to 120 min / 2.0 K unless intended, and pin with a test.
   - Line ~502: clearing `self.cycle` when `legionella_cycle_active` turns `False` calls `_drive_switch(False)`, which only saves if `(switch.dump(), switch_latched)` changed, leaving `cycle_started` in the store so it can resurrect if re-enabled within 12 h across a restart. Persist the cleared `cycle_started` when disabling and pin with a test.
3. Run `tests/structure.py`, `tests/translation_parity.py`, `tests/entities.py`, `tests/guard_pins.py`, `tests/config_flow_steps.py`, and `tests/features_dhw.py`.
4. Verify `git diff --stat $(git merge-base origin/main HEAD)...HEAD` contains ONLY disinfection-cycle files and `git merge-tree --write-tree origin/main HEAD` is clean. Push to `origin/handoff/r12-owner-disinfection-cycle-clean`.
