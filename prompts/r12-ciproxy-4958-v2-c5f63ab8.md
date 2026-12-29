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
HPO_SEAT_KEY: role=fixer group=r12-ciproxy-4958-v2 model=flash
- Role/Topic: `fixer` / `r12-ciproxy-4958-v2`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d`
- Expected return ref(s): `refs/heads/handoff/r12-ciproxy-4958-v2`, `refs/heads/handoff-body/r12-ciproxy-4958-v2`

---

Run a COMPLETE Xeon AVX-512 ciproxy certification (NO 600s timeouts — allow up to 2400s per step!) for PR #4958 r5 (refs/heads/handoff/r12-pr4958-r5-over-r9g @ c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d) after merging origin/main (2bed3f05c3189969a5dc44d1cb7c34f218f600a3, which includes #5009 bundles.json INERT_EXCEPT fix) in a temporary worktree.
1. Merge origin/main (2bed3f05c3189969a5dc44d1cb7c34f218f600a3) cleanly into c5f63ab8f2a117d5f5009edd2bd9e9111ffb4a0d (keep #5009 INERT_EXCEPT fix if closure.py/closures.json conflicts).
2. Run with timeout 2400 (do NOT abort at 600s!):
   - python3 tests/structure.py
   - python3 tests/closure.py selftest
   - python3 tests/entities.py
   - GATE_SCOPE=auto BASE_REF=origin/handoff/r12-pr4952-r9g-ready-v2 bash tests/run.sh
   - python3 tests/mutation_table.py --scope changed --base origin/handoff/r12-pr4952-r9g-ready-v2 --max 0
3. Push a receipt branch refs/heads/probe/ci-4958-v2-c5f63ab8 and report PASS/FAIL with exact script timings and any failures in the status note.
