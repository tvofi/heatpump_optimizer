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
HPO_SEAT_KEY: role=fixer group=r12-policy-ui-screenshot-review-r2 model=flash
- Role/Topic: `fixer` / `r12-policy-ui-screenshot-review-r2`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4798`
- Target base/head SHA: `a39da34c30`
- Expected return ref(s): `refs/heads/handoff/r12-policy-ui-screenshot-review-r2`, `refs/heads/handoff-body/r12-policy-ui-screenshot-review-r2`

---

Repair PR #4798 (branch fix/r12-policy-ui-screenshot-review, head a39da34c30).
CI failed on governance / wave-script:
  node tools/policy/check-wave-script.mjs
  FAIL ...and a contract without the detectable example is refused (negative control) the predicate cannot fail

Check out origin/fix/r12-policy-ui-screenshot-review, run `node tools/policy/check-wave-script.mjs`, see what phrase or example in dev/governance/roles/fix-review.md or design-review.md triggered the negative control failure, and adjust the wording while keeping:
1. Rendered preview / Chromium screenshot verification across EVERY supported setup combination for new or reshaped card/SVG views in both design-review.md and fix-review.md.
2. `node tools/policy/check-wave-script.mjs` PASSES.
3. `node tools/policy/policy_lint.mjs --budgets` PASSES (within line/token/corpus caps).
Push your fix to your return ref (refs/heads/handoff/r12-policy-ui-screenshot-review-r2).
