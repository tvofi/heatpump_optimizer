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
HPO_SEAT_KEY: role=fixer group=r11-antigravity-instruments-4300-repair model=pro
- Role/Topic: `fixer` / `r11-antigravity-instruments-4300-repair`
- Repository: `tvofi/heatpump_optimizer`
- Pull request: `#4300`
- Target base/head SHA: `0793299943b80a6bbd31ab6828c4b8ca822f3896`
- Expected return ref(s): `refs/heads/handoff/r11-antigravity-instruments-4300-repair`, `refs/heads/handoff-body/r11-antigravity-instruments-4300-repair`

---

# Cloud Fixer Repair Brief: PR `#4300` (`R11-ANTIGRAVITY-INSTRUMENTS`, head `0793299943b8`)

You are the **Fixer** (`dev/governance/roles/fixer.md`) repairing every blocking defect cited in `origin/verdict/4300` (`e099e9684994`, comment `7712724842`) on **PR `#4300`** (`fix/r11-antigravity-instruments`, live head `0793299943b80a6bbd31ab6828c4b8ca822f3896`).

## Base & Workspace
- Read `origin/verdict/4300:verdict.md` (`e099e9684994`) in full first so you see every line, mutant, and assertion the adversarial reviewer cited!
- Create a detached worktree at `0793299943b80a6bbd31ab6828c4b8ca822f3896` in `/tmp/wt-fix-4300-$$`, install merge drivers, and check if `origin/main` merges cleanly (`git merge-tree --write-tree origin/main HEAD`).

## Exact Blocking Findings in `origin/verdict/4300` to Fix
1. **`tools/audit/seat/token_ledger.py`**:
   - **Double-counting cached Gemini tokens**: subtract `cachedContentTokenCount` (and `cached_content_token_count`) from `promptTokenCount` (clamped `>= 0` if needed) so cached tokens are NOT double-counted into `input_tokens`, `tokens`, or `group_costs`.
   - **Snake_case `usage_metadata` keys**: handle both camelCase (`promptTokenCount`, `cachedContentTokenCount`, `candidatesTokenCount`, `thoughtsTokenCount`, `totalTokenCount`) and snake_case (`prompt_token_count`, `cached_content_token_count`, `candidates_token_count`, `thoughts_token_count`, `total_token_count`) Gemini usage metadata fields cleanly.
   - Add failing-first self-test cases proving both fixes (plus null control with zero cache) and kill all `21/111` surviving diff mutants!
2. **`tools/audit/seat/ref_privacy.py:186`**:
   - Cover the `jetski/conversations` path check cleanly and kill the `2/15` surviving diff mutants in `--self-test`.
3. **`tools/audit/seat/seat_gen.py:34-37`**:
   - Fix handling of the space in macOS `Google Antigravity.app` path and test it in `--self-test`.
4. **`tools/audit/seat/session_yield.py:353`**:
   - Prevent parallel `functionCall` parts from overwriting each other at `session_yield.py:353` and kill all `27/136` surviving diff mutants!
5. **`tools/audit/seat/policy_reread_check.py`**:
   - Add self-test assertions killing all `14/42` surviving diff mutants!

## Mandatory Verification Before Handoff
- Run every touched tool's `--self-test`:
  - `python3 -I tools/audit/seat/token_ledger.py --self-test`
  - `python3 -I tools/audit/seat/ref_privacy.py --self-test`
  - `python3 -I tools/audit/seat/seat_gen.py --self-test`
  - `python3 -I tools/audit/seat/session_yield.py --self-test`
  - `python3 -I tools/audit/seat/policy_reread_check.py --self-test`
  - `python3 -I tools/audit/seat/plan_public.py --self-test` (if touched)
  - `python3 -I tools/audit/seat/selftest_wiring.py --check`
- Run `python3 tools/audit/seat/mutant_run.py --copy-tree --diff origin/main...HEAD --cmd "..." --probe` / `--all` on every changed script to confirm **0 unkilled diff mutants remain**!
- Answer the earlier `gate` red in `## Red checks` (note any `nightly-status` note is outside owed-reds).
- Run `python3 tests/structure.py`, `python3 tests/comment_ratchet.py --base origin/main`, `python3 tools/pr/ci_predict.py --base origin/main`, and `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` (`rc=0`).
- Every `## Friction` / `## Forward-carry` line MUST end with `Carry: dismissed: <reason>`.

## Handoff Delivery
Push code commit to `refs/heads/handoff/r11-antigravity-instruments-4300-repair` and body commit to `refs/heads/handoff-body/r11-antigravity-instruments-4300-repair` (verified via `tools/audit/seat/ref_privacy.py`), and report both SHAs in `status/fix-4300-blocked.json`.
