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
HPO_SEAT_KEY: role=fixer group=r12-pins-i2-r9-56f2e5b9 model=flash
- Role/Topic: `fixer` / `r12-pins-i2-r9-56f2e5b9`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `56f2e5b9016ae4805f326dd07f6c5076ff4f71ff`
- Expected return ref(s): `refs/heads/handoff/r12-pins-i2-r9-56f2e5b9`, `refs/heads/handoff-body/r12-pins-i2-r9-56f2e5b9`

---

CLOUD MUTATION PINNING (Plan v22 — Batch I-2 r9 delta sites).
Target: origin/handoff/r12-batch-i2-r9-over-qag6 @ 56f2e5b9016ae4805f326dd07f6c5076ff4f71ff
Parent ratchet base: 2179f8a75488506e58825178808dd85c8ed31da2 (origin/handoff/r12-batch-q-ag-r6-over-p5)
Return ref: refs/heads/handoff/r12-batch-i2-r9-pins-56f2e5b9

1. Fetch origin/handoff/r12-batch-i2-r9-over-qag6 and 2179f8a75488506e58825178808dd85c8ed31da2; create detached worktree at 56f2e5b9016ae4805f326dd07f6c5076ff4f71ff.
2. Run ONLY pure ledger pinning (modify ZERO production or test code, ONLY tests/mutation_ledger/killed_by/*):
   `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base 2179f8a75488506e58825178808dd85c8ed31da2 --pin-killed --jobs 4 --timeout 240 --scripts tests/guard_pins.py,tests/features_model.py,tests/features_plan.py,tests/features_surface.py`
3. Verify `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base 2179f8a75488506e58825178808dd85c8ed31da2 --max 0`.
4. Stage ONLY tests/mutation_ledger/killed_by, commit as tvofi <70032254+tvofi@users.noreply.github.com>, push HEAD to refs/heads/handoff/r12-batch-i2-r9-pins-56f2e5b9.
