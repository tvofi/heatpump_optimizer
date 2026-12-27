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
HPO_SEAT_KEY: role=fixer group=r12-owner-circulation-planning-p1-r4 model=pro
- Role/Topic: `fixer` / `r12-owner-circulation-planning-p1-r4`
- Repository: `tvofi/heatpump_optimizer`
- Expected return ref(s): `refs/heads/handoff/r12-owner-circulation-planning-p1-r4`, `refs/heads/handoff-body/r12-owner-circulation-planning-p1-r4`

---

Cleanly rebuild PR `#4953` (`R12-OWNER-CIRCULATION-PLANNING` P1) directly on `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`) WITHOUT pulling in PR `#4952` (`D2`), and push `refs/heads/handoff/r12-owner-circulation-planning-p1-r4` + `refs/heads/handoff-body/r12-owner-circulation-planning-p1-r4`.

Why r3 (`8c3a0b826899`) was rejected in review:
- r3 accidentally carried PR `#4952` (`D2`) ancestry (314 files, 432 unpinned sites, `zone_solver.py:340 in_function_copies`, `features_surface.py:13282`, `tests/features_model.py` conflict with `#4945`).
- `R12-OWNER-CIRCULATION-PLANNING` itself is a clean, small, independent feature (`circulation.py`, `pump_schedule.py`, `features_actuation.py`, `features_model.py` circulation learning freeze).

Tasks:
1. Inspect `git log --oneline 5058e9d1086f..8c3a0b826899` (and `refs/heads/handoff/r12-owner-circulation-planning-p1-r2` `ab85cdd4a864`) to isolate ONLY the `R12-OWNER-CIRCULATION-PLANNING` commits (plus its typing/arch-score fixes from r3).
2. Apply them cleanly onto `origin/main` (`5058e9d1086f`), keeping `tests/features_model.py` clean of the look-back span already moved to `tests/features_actuation.py` on `origin/main`.
3. Verify:
   - `git diff --stat origin/main...HEAD` (small, clean circulation-only diff; zero `D2` files!)
   - `python3 tests/structure.py` (PASS, 0 budget raises)
   - `python3 tools/audit/archscore/gate.py --base origin/main` (PASS, no gate metric rises)
   - `python3 tests/mutation_table.py --scope changed --base origin/main` (<= 60 unpinned sites!)
   - `python3 tests/doc_claims.py` (487/487 PASS)
   - `python3 tests/features_actuation.py` (or circulation slice) + circulation tests in `tests/features_model.py` (PASS)
   - `python3 tools/audit/seat/ref_privacy.py --check` (0 refused)
4. Push `refs/heads/handoff/r12-owner-circulation-planning-p1-r4` and `refs/heads/handoff-body/r12-owner-circulation-planning-p1-r4` via `body_push.sh`. Do NOT open a PR.
