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
HPO_SEAT_KEY: role=fixer group=review-text-comments-tooling-tools-fe39ece6 model=flash
- Role/Topic: `fixer` / `review-text-comments-tooling-tools-fe39ece6`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `fe39ece68414a81d92d21b2bced6230bc0b520a2`
- Expected return ref(s): `refs/heads/handoff/review-text-comments-tooling-tools-fe39ece6`, `refs/heads/handoff-body/review-text-comments-tooling-tools-fe39ece6`

---

# Review: `R12-TEXT-comments-tooling-tools` (`fe39ece68414a81d92d21b2bced6230bc0b520a2`)

Target ref: `refs/heads/handoff/r12-text-comments-tooling-tools`
Head SHA: `fe39ece68414a81d92d21b2bced6230bc0b520a2`
Base: `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`)
Verdict ref: `refs/heads/probe/pre-text-comments-tooling-tools-fe39ece6-local`

In a detached full checkout at `fe39ece68414a81d92d21b2bced6230bc0b520a2` (never shallow):
1. Confirm `git merge-tree --write-tree origin/main fe39ece68414a81d92d21b2bced6230bc0b520a2` exits `0`.
2. Review the diff against `origin/main` for comment accuracy, no unintended behaviour change, and clean policy compliance (`node tools/policy/policy_lint.mjs`, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`).
3. Confirm `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and claim files are unchanged vs `origin/main`.
4. Scan pushed files for any absolute home directory path or local username (0 hits).
5. Push verdict to `refs/heads/probe/pre-text-comments-tooling-tools-fe39ece6-local` with line 1 carrying the FULL 40-char SHA:
   `Fix review: merge fe39ece68414a81d92d21b2bced6230bc0b520a2`
   (or `Fix review: blocked fe39ece68414a81d92d21b2bced6230bc0b520a2` with exact blocking defect).
