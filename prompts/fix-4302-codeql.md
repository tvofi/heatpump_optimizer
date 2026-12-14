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
HPO_SEAT_KEY: role=fixer group=r11-antigravity-adoptions-4302-repair model=pro
- Role/Topic: `fixer` / `r11-antigravity-adoptions-4302-repair`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4302`
- Target base/head SHA: `c6cf74acf5699f4bb802d1a08391907428406556`
- Expected return ref(s): `refs/heads/handoff/r11-antigravity-adoptions-4302-repair`, `refs/heads/handoff-body/r11-antigravity-adoptions-4302-repair`

---

# Cloud Fixer Repair Brief: PR `#4302` (`r11-antigravity-adoptions`, head `c6cf74acf569`)

You are the **Fixer** (`dev/governance/roles/fixer.md`) repairing CI failures on **PR `#4302`** (`fix/r11-antigravity-adoptions-pr`, live head `c6cf74acf5699f4bb802d1a08391907428406556`, Antigravity `.agents/` workspace adoptions).

## Base & Workspace
- Create a fresh detached worktree at `c6cf74acf5699f4bb802d1a08391907428406556` in `/tmp/wt-fix-4302-$$`.
- Install merge drivers (`python3 tests/env_drift.py --install-merge-driver` and `python3 tests/ledger_merge.py --install-merge-driver` if present).
- Check `git merge-tree --write-tree origin/main HEAD` and merge `origin/main` cleanly if needed.

## Exact Failures to Repair
1. **3 CodeQL alerts in `tools/policy/rules_sync.mjs`**:
   - **Alert 1 (`js/incomplete-sanitization` at line 48)**:
     In `escCell(text)`:
     `return String(text ?? '').replace(/\\/g, '\\\\').replace(/\|/g, '\\|').replace(/\r?\n/g, ' ').trim()`
     (Must escape backslashes BEFORE escaping `|`, then verify `renderPolicyRulesSkill` output still passes `--check` and `--self-test`.)
   - **Alerts 2 & 3 (`js/file-system-race` at lines 346 and 349 in `--self-test`)**:
     Remove the `if (!fs.existsSync(target))` TOCTOU pre-check before `fs.readFileSync(target, 'utf8')` and `fs.writeFileSync(...)`. Use `try { const orig = fs.readFileSync(target, 'utf8'); ... } catch { ok(false, ...); }` directly on `target`.
2. **Any remaining test failures from run `49371531057`**:
   - Note `governance / instrument-self-tests` (`wrapper`/`record` on `origin/main` flake? Verify `git diff origin/main...HEAD -- tools/audit/seat/` is empty and check whether `instrument-self-tests` failure was an unrelated `origin/main` flake or anything touched by `rules_sync.mjs` / `agy_hook_bridge.py` / `pre-edit.sh`!). Re-run `node tools/policy/rules_sync.mjs --check`, `node tools/policy/rules_sync.mjs --self-test`, `python3 -I tools/policy/agy_hook_bridge.py --self-test`, `bash .claude/hooks/pre-edit.sh --self-test`, and check `49371531057` job logs (`fast 2/4`, `fast 4/4`, `coverage`, `closures`) via `gh` / `ci_predict.py` so zero branch-caused failures remain.
3. **Body `## Red checks` section**:
   - Explicitly answer any required reds from run `49371531057` (`CodeQL`, `gate`, `governance / instrument-self-tests`, etc.) under `## Red checks` with exact root cause and cheaper detector (`prepr.sh` / CodeQL), and validate every `## Friction` / `## Forward-carry` line ends with `Carry: dismissed: <reason>`.

## Mandatory Verification Before Handoff
- `node tools/policy/rules_sync.mjs --check` & `--self-test`
- `python3 -I tools/policy/agy_hook_bridge.py --self-test`
- `bash .claude/hooks/pre-edit.sh --self-test`
- `node tools/policy/policy_lint.mjs`, `--budgets`, `--hooks`
- `python3 tests/layout.py --guard` & `--self-test`
- `python3 tools/pr/ci_predict.py --base origin/main`
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` (`rc=0`)

## Handoff Delivery
Push code commit to `refs/heads/handoff/r11-antigravity-adoptions-4302-repair` and body commit to `refs/heads/handoff-body/r11-antigravity-adoptions-4302-repair` (verified via `tools/audit/seat/ref_privacy.py`), and report both SHAs in `status/fix-4302-codeql.json`.
