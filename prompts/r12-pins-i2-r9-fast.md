## HPO Cloud Seat Dispatch: FIXER
You are an autonomous seat on tvofi/heatpump_optimizer. Follow the repository policy corpus and your role contract strictly.
- Always fetch with `--no-tags`; use `git show` / REST over deep `git log`.
- Never emit local host workstation directory paths or user-scoped tool config paths in commits, PR bodies, or verdicts.
- Always run heavy checks like `prepr.sh` scoped (`GATE_SCOPE=auto`), never unscoped full suites (`tests/run.sh`, full `tests/replay.py`, `tests/stress.py`).
- Load your byte-exact policy pack first via `python3 -I tools/policy/role_pack.py render <role> --out <scratch>/role-pack.md` (when applicable to your role) before editing or judging.
- Push ONLY your assigned return ref(s) and stop cleanly so the local orchestrator relays your work.
- Contract: `dev/governance/roles/fixer.md` (failing test first, mutation proof via `mutant_run.py`, null control, `archscore` non-degradation, `ref_privacy.py`).
- Publish code to your assigned `refs/heads/handoff/<topic>` and PR body to `refs/heads/handoff-body/<topic>` (`tools/audit/seat/body_push.sh`); delete any temp `handoff-wip/<topic>` ref once `body_push.sh` succeeds.

--- SEAT ---
HPO_SEAT_KEY: role=fixer group=r12-pins-i2-r9-fast model=flash
- Role/Topic: `fixer` / `r12-pins-i2-r9-fast`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `56f2e5b9016ae4805f326dd07f6c5076ff4f71ff`
- Expected return ref(s): `refs/heads/handoff/r12-pins-i2-r9-fast`, `refs/heads/handoff-body/r12-pins-i2-r9-fast`

---

FAST PURE-LEDGER MUTATION PIN SWEEP for Batch I-2 r9 (refs/heads/handoff/r12-batch-i2-r9-over-qag6 @ 56f2e5b9016ae4805f326dd07f6c5076ff4f71ff).
1. Inspect git log --oneline -n 8 to identify the exact base commit of Batch I-2 r9 (origin/handoff/r12-batch-q-ag-r6-over-p5).
2. Run ONLY fast scripts (NO features_plan.py!):
   python3 tests/mutation_table.py --scope changed --base <base> --pin-killed --jobs 4 --timeout 240 --scripts tests/guard_pins.py,tests/features_surface.py,tests/config_flow_steps.py
3. Commit ONLY tests/mutation_ledger/killed_by/* changes as tvofi <70032254+tvofi@users.noreply.github.com>.
4. Run python3 tests/mutation_table.py --scope changed --base <base> --max 0 and report exact pinned + remaining count.
5. Push to refs/heads/handoff/r12-pins-i2-r9-fast.
