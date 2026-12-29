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
HPO_SEAT_KEY: role=fixer group=r12-pins-batche-c487dd0e model=flash
- Role/Topic: `fixer` / `r12-pins-batche-c487dd0e`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `c487dd0e98505e88eef54a8cd1319c60051a386d`
- Expected return ref(s): `refs/heads/handoff/r12-pins-batche-c487dd0e`, `refs/heads/handoff-body/r12-pins-batche-c487dd0e`

---

CLOUD MUTATION PINNING (Plan v22 — Batch E r6 remaining 36 own sites!).
Target: origin/handoff/r12-batch-e-r6-over-r9g @ c487dd0e98505e88eef54a8cd1319c60051a386d
Parent ratchet base: b1df7c66a22824815f745e90a590281507df4f18 (origin/fix/r12-d2-combi-v1133-pr)
Return ref: refs/heads/handoff/r12-batch-e-pins-c487dd0e

1. Fetch origin/handoff/r12-batch-e-r6-over-r9g and b1df7c66a22824815f745e90a590281507df4f18; create detached worktree at c487dd0e98505e88eef54a8cd1319c60051a386d.
2. Run ONLY pure ledger pinning (modify ZERO production or test code, ONLY tests/mutation_ledger/killed_by/*):
   `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base b1df7c66a22824815f745e90a590281507df4f18 --pin-killed --jobs 4 --timeout 240 --scripts tests/guard_pins.py,tests/block_duty.py,tests/features_cycle.py,tests/features_model.py`
3. Verify `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base b1df7c66a22824815f745e90a590281507df4f18 --max 0`.
4. Stage ONLY tests/mutation_ledger/killed_by, commit as tvofi <70032254+tvofi@users.noreply.github.com>, push HEAD to refs/heads/handoff/r12-batch-e-pins-c487dd0e.
