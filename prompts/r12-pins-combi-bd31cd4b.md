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
HPO_SEAT_KEY: role=fixer group=r12-pins-combi-bd31cd4b model=flash
- Role/Topic: `fixer` / `r12-pins-combi-bd31cd4b`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182`
- Expected return ref(s): `refs/heads/handoff/r12-pins-combi-bd31cd4b`, `refs/heads/handoff-body/r12-pins-combi-bd31cd4b`

---

CLOUD MUTATION PINNING (Plan v22 — 105 own sites on Combined Batch R + R12-OWNER-COMBI-LAYERED).
Target: origin/handoff/r12-batch-r-plus-combi-layered @ bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182
Parent ratchet base: d0c21d0327ed460805fced878aa555c2fac2186d (origin/handoff/r12-batch-r-r5-over-r9g)
Return ref: refs/heads/handoff/r12-batch-r-combi-pins-bd31cd4b

1. Fetch origin/handoff/r12-batch-r-plus-combi-layered and d0c21d0327ed460805fced878aa555c2fac2186d; create detached worktree at bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182.
2. Run ONLY pure ledger pinning (modify ZERO production or test code, ONLY tests/mutation_ledger/killed_by/*):
   `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base d0c21d0327ed460805fced878aa555c2fac2186d --pin-killed --jobs 4 --timeout 240 --scripts tests/guard_pins.py,tests/block_duty.py,tests/features_dhw.py,tests/features_surface.py`
3. Verify `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base d0c21d0327ed460805fced878aa555c2fac2186d --max 0`.
4. Stage ONLY tests/mutation_ledger/killed_by, commit as tvofi <70032254+tvofi@users.noreply.github.com>, push HEAD to refs/heads/handoff/r12-batch-r-combi-pins-bd31cd4b.
