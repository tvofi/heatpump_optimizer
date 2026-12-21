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
HPO_SEAT_KEY: role=fixer group=r12-seam-money-tariff-r3 model=pro
- Role/Topic: `fixer` / `r12-seam-money-tariff-r3`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4809`
- Target base/head SHA: `5d68aa9b0770e0ed887327bdf2021ae85d2b1768`
- Expected return ref(s): `refs/heads/handoff/r12-seam-money-tariff-r3`, `refs/heads/handoff-body/r12-seam-money-tariff-r3`

---

Round-3 fixer for PR #4809 (`fix/r12-seam-money-tariff`, `R12-SEAM-money-tariff`).
Resume directly from R2 head `5d68aa9b0770e0ed887327bdf2021ae85d2b1768` (approved by `rev-4809-5d68aa9b` for code logic, so keep the diff surgical!).

## CI Failures to Fix
1. **`tests / fast (3.14, 2/4)` (`tests/guard_pins.py`)**:
   - `FAIL R11-MUTPIN-coordinator ff55e496 the power fold's spacing bounds` (`1 of 606 GUARD PIN CHECKS FAILED`).
   - Run `python3 tests/guard_pins.py` on `5d68aa9b0770e0ed887327bdf2021ae85d2b1768` to see the exact line/anchor moved by R2 (probably inside `coordinator.py` or `tariff.py`). Repair the guard pin or code minimally so `tests/guard_pins.py` exits 0 (`606/606`).
2. **`tests / mutation`**:
   - Reports 76 added unpinned sites in `tariff.py` (`:780`, `:791`, `:792`, `:921-931`, `:1027-1060`, etc.). Run `python3 tests/mutation_table.py --pin-killed --base origin/main` and pin killed sites (leave survivors for triage).

## Rules
- Keep every R2 fix intact (`#4663`, `#4665`, `#4502`, `#4692`).
- Run `python3 tests/guard_pins.py`, `python3 tests/structure.py`, `python3 tests/closure.py no-copies`.
- Do not touch `VERSION`, `manifest.json` version, or `RELEASE_NOTES.md`; no absolute host home paths.
- Push code to `refs/heads/handoff/r12-seam-money-tariff-r3` and updated PR body to `refs/heads/handoff-body/r12-seam-money-tariff-r3`. Push no PR.
