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
HPO_SEAT_KEY: role=fixer group=r11-antigravity-local-ports-4299-agreement model=pro
- Role/Topic: `fixer` / `r11-antigravity-local-ports-4299-agreement`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4299`
- Target base/head SHA: `c08bfb644f18e55fbde9395657ad3c796d56b607`
- Expected return ref(s): `refs/heads/handoff/r11-antigravity-local-ports-4299-agreement`, `refs/heads/handoff-body/r11-antigravity-local-ports-4299-agreement`

---

# Repair PR #4299 (`r11-antigravity-local-ports-4299-agreement`)

Repair the single root-cause failure on PR #4299 (`fix/r11-antigravity-local-ports`, head `c08bfb644f18e55fbde9395657ad3c796d56b607`, roster group `R11-ANTIGRAVITY-PORTS`).

## Measured CI Failure (One Root Cause Behind Both Red Checks)
1. **`governance / wave-script`**:
   - `UNREGISTERED "description:(.+)" in .claude/workflows/policy_lint.mjs, tools/audit/seat/agy_sync_from_claude.py`
   - `AGREEMENT REFUSED: one concept, readers that disagree or a grammar written twice and unregistered`
2. **`governance / instrument-self-tests` (`tools/pr/ci_predict.py --self-test`)**:
   - `ci_predict self-test: 5 failed` (`FAIL a grammar registered only in the head's copy is predicted red (rc 1)`), because `ci_predict.py --self-test` executes `tools/policy/agreement.mjs` against the tree and observes `unregistered=2` instead of `unregistered=1` due to `tools/audit/seat/agy_sync_from_claude.py:110`.

## Required Fix
1. Fetch `origin/fix/r11-antigravity-local-ports` (`c08bfb644f18e55fbde9395657ad3c796d56b607`) into an isolated detached worktree. Do NOT rebase or squash; add a clean repair commit on top of `c08bfb644f18e55fbde9395657ad3c796d56b607` (and if `origin/main` has advanced, merge `origin/main` cleanly if needed).
2. In `tools/audit/seat/agy_sync_from_claude.py` around line 110 (`extract_frontmatter_description` / frontmatter parsing):
   - Replace `re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)` with simple line-by-line key splitting over `fm.splitlines()` (e.g., splitting each line on `":"`, checking `key.strip() == "description"`, and stripping surrounding whitespace/quotes from the value) so no regex grammar duplicates `.claude/workflows/policy_lint.mjs` and `tools/policy/` does NOT need to be touched.
   - Keep `agy_sync_from_claude.py --self-test` 100% green and add/verify a test + mutant check covering the frontmatter `description` extraction and null control (missing description returns `""`).
3. Do NOT touch `.agents/**`, `AGENTS.md`, `tools/policy/**`, `VERSION`, `RELEASE_NOTES.md`, or `*_budgets.json`. Keep zero host-specific user paths anywhere in code, tests, commit messages, or the PR body.

## Verification & Handoff (`fixer.md`)
1. Run and verify all exit `0`:
   - `python3 -I tools/audit/seat/agy_sync_from_claude.py --self-test`
   - `node tools/policy/agreement.mjs` (`divergent=0 unregistered=0 dead=0 refused=0`)
   - `python3 -I tools/pr/ci_predict.py --self-test` (`ci_predict self-test: 0 failed`)
   - `python3 -I tools/pr/ci_predict.py --base origin/main`
   - `python3 -I tools/audit/seat/offline_spy.py tools/audit/seat/agy_sync_from_claude.py`
   - `python3 -I tools/audit/seat/mutant_run.py --diff origin/main...HEAD --probe` on the changed lines in `tools/audit/seat/agy_sync_from_claude.py`
   - `python3 -I tests/structure.py`
   - `node tools/policy/policy_lint.mjs`
2. Retrieve the existing PR #4299 body (from `origin/handoff-body/r11-antigravity-local-ports:BODY.md` or `gh pr view 4299 --json body`), update `## Head` to the new commit SHA, update `## Mutation proof` / `## Null control` if needed, and populate `## Red checks` answering BOTH `governance / wave-script` and `governance / instrument-self-tests` per `dev/governance/rules/defect-root-cause.md` (naming the process state and why `ci_predict.py` / `agreement.mjs` catches it, with wall-clock cost numbers).
3. Run `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body-file>` (`rc=0`).
4. Push code and body refs via the canonical handoff tools:
   - `bash tools/audit/seat/handoff_push.sh r11-antigravity-local-ports-4299-agreement`
   - `bash tools/audit/seat/body_push.sh r11-antigravity-local-ports-4299-agreement <body-file>`
