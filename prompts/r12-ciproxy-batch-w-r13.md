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
HPO_SEAT_KEY: role=fixer group=r12-ciproxy-batch-w-r13 model=flash
- Role/Topic: `fixer` / `r12-ciproxy-batch-w-r13`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `8a6a433bf4375964f5f38bf8ab73caf4f73a1b6b`
- Expected return ref(s): `refs/heads/handoff/r12-ciproxy-batch-w-r13`, `refs/heads/handoff-body/r12-ciproxy-batch-w-r13`

---

FULL VERIFICATION OF BATCH W + R13 READINESS (refs/heads/handoff/r12-batch-w-r13-prep @ 8a6a433bf4375964f5f38bf8ab73caf4f73a1b6b):
1. Merge origin/main (b9ff3afe386d) cleanly; verify ONLY dev/ files changed vs origin/main.
2. Run and verify ALL gates (timeout 2400):
   - python3 -I tools/audit/check_scopes.py --repo . (confirm D0/D4/D5/D6 all under max_units=4500)
   - python3 -I tools/audit/seat/loop_ledger.py --require-recorded --round 12
   - node tools/policy/policy_lint.mjs && node tools/policy/brief_lint.mjs
   - python3 tests/closure.py selftest && python3 tests/structure.py && python3 tests/entities.py
3. Fix any dev/ lint/scope/ledger refusal cleanly, commit as tvofi <70032254+tvofi@users.noreply.github.com>, push to refs/heads/handoff/r12-batch-w-r13-verified, and report exact PASS/FAIL results.
