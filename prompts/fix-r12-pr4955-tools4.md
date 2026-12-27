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
HPO_SEAT_KEY: role=fixer group=r12-batch-tools-4-r2 model=pro
- Role/Topic: `fixer` / `r12-batch-tools-4-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4955`
- Target base/head SHA: `1e82db41f3890c74b3da463d870fb13e95ae399d`
- Expected return ref(s): `refs/heads/handoff/r12-batch-tools-4-r2`, `refs/heads/handoff-body/r12-batch-tools-4-r2`

---

Role: Fixer for PR #4955 (Tools Batch 4: round-playbook + stateless-docs + class-close-gov-p1).
Base branch/head: `origin/fix/r12-batch-tools-4` at `1e82db41f3890c74b3da463d870fb13e95ae399d`.
Known CI failures on `1e82db41f389`:
1. `governance / wave-script` (job failed at self-test `FAIL (probe, expected) threw: deliberate` / check `node tools/policy/audit-wave.js --self-test` or whichever wave script failed).
2. `tests / fast (3.14, 1/4)` (check `tests/entities.py` or `tests/layout.py` or `tests/class_ratchet.py`).
Tasks:
- Fetch `origin/fix/r12-batch-tools-4` (`1e82db41f3890c74b3da463d870fb13e95ae399d`) and checkout a working branch.
- Reproduce and fix BOTH `governance / wave-script` and `tests / fast (3.14, 1/4)` cleanly without touching `custom_components/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json`.
- Verify `policy_lint.mjs`, `brief_lint.mjs`, `tests/structure.py`, `tests/entities.py`, and the wave-script self-test all pass with exit 0.
- Push repaired commit to `refs/heads/handoff/r12-batch-tools-4-r2` (do NOT push directly to `fix/r12-batch-tools-4` or open a PR).
