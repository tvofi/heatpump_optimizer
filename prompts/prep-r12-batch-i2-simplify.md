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
HPO_SEAT_KEY: role=fixer group=r12-batch-i2-simplify model=pro
- Role/Topic: `fixer` / `r12-batch-i2-simplify`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-batch-i2-simplify`, `refs/heads/handoff-body/r12-batch-i2-simplify`

---

Pre-stage **Batch I-2** (`R12-SIMPLIFY-P10`, `P11`, `P12`, `P14`) cleanly stacked on top of `refs/heads/handoff/r12-batch-i1a-solver` (`84939239831e79fce90343e76f9066c53cfc41d6`).
Tasks:
1. Inspect `git ls-remote origin 'refs/heads/handoff/r12-simplify-p1*'` and any review probe refs for `P10`, `P11`, `P12`, `P14`.
2. Merge all clean, reviewed `P10`/`P11`/`P12`/`P14` handoffs onto `84939239831e` (skip any that have unresolved review blockers and document why; keep total new unpinned mutation sites <= 60 over `84939239831e` — split into `i2a` and `i2b` if > 60!).
3. Verify `python3 -m py_compile` on all changed files, `python3 tests/structure.py`, `python3 tools/audit/archscore/gate.py --base 84939239831e`, `python3 tests/mutation_table.py --scope changed --base 84939239831e`, `python3 dev/audit/harnesses/features_freeze.py --check`, `python3 tools/audit/seat/ref_privacy.py --check`, and targeted unit tests.
4. Push `refs/heads/handoff/r12-batch-i2-simplify` + `refs/heads/handoff-body/r12-batch-i2-simplify`. Do NOT open a PR.
