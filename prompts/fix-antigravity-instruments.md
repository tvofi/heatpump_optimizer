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
HPO_SEAT_KEY: role=fixer group=r11-antigravity-instruments model=pro
- Role/Topic: `fixer` / `r11-antigravity-instruments`
- Repository: `tvofi/heatpump_optimizer`
- Target base/head SHA: `240838661218ac7ac4f571b86baad9beb1ffc4a0`
- Expected return ref(s): `refs/heads/handoff/r11-antigravity-instruments`, `refs/heads/handoff-body/r11-antigravity-instruments`

---

# Implement Antigravity Instrument Support in `tools/audit/seat/` (`r11-antigravity-instruments`)

Owner directive: port the Claude-specific tracked instruments under `tools/audit/seat/` so Antigravity orchestrator & seat sessions work as first-class citizens without breaking any existing Claude Code workflows or tests. Exempt from the instrument freeze per `dev/governance/roles/orchestrator.md` section 5 ("an owner order").

## Hard Boundaries & Scope Separation
- **Do NOT touch** `.agents/**`, `AGENTS.md`, `tools/policy/rules_sync.mjs`, `tools/policy/policy_lint.mjs`, `tools/policy/agy_hook_bridge.py`, or `tests/closures.json` entries owned by `fix/r11-antigravity-adoptions` (already in flight).
- Keep every existing Claude Code codepath and `--self-test` passing unchanged; Antigravity support is additive / backward-compatible.
- Do NOT degrade `tools/audit/archscore/score.py --diff origin/main`, exceed any `tests/structure_budgets.json` metric, or add any host-specific user paths anywhere in code, tests, docs, or commit messages.

## Required Deliverables (All Offline Self-Tested)
1. **`tools/audit/seat/seat_gen.py` (+ `tools/audit/seat/seat_gen_selftest.py` if separate)**:
   - Update session binary PID discovery (`lock`) so `HPO_SESSION_PID` env override or Antigravity host process names (e.g., `antigravity`, `language_server`, or explicit `--pid`) work alongside `claude`, failing closed on dead/reused PIDs and live conflicting locks.
   - Add offline `--self-test` coverage for Antigravity session lock acquisition & conflict refusal + mutant checks.

2. **`tools/audit/seat/policy_reread_check.py`**:
   - Recognize Antigravity conversation `transcript.jsonl` / `transcript_full.jsonl` compaction boundary entries alongside Claude's `compact_boundary` subtype (inspect how compaction entries are shaped or support both `subtype == "compact_boundary"` and Antigravity's compaction checkpoint/summary markers cleanly without false positives).
   - Keep failing closed on malformed/missing stamps or future timestamps. Add `--self-test` coverage for Antigravity compaction events + null control + mutant.

3. **`tools/audit/seat/token_ledger.py` and `tools/audit/seat/session_yield.py`**:
   - Add Antigravity conversation brain directory ingestion (optional flag `--agy-brain <dir>`, plus supporting Antigravity transcript schemas cleanly in `sessions()` / `collect` / `session_yield`) while preserving exact compatibility with Claude `--projects` JSONL transcripts and leaving unread when a directory is absent.
   - Extract usage telemetry fields (input, output, cache read/creation where recorded; marked cleanly when absent), tool refusals / exit codes, and `HPO_SEAT_KEY` / seat header attribution.
   - Add offline `--self-test` cases with synthetic Antigravity brain fixtures and mutant checks.

4. **`tools/audit/seat/ref_privacy.py` and `tools/audit/seat/plan_public.py`**:
   - Extend host-path and local-tool attribution leakage guards to detect `.gemini/config/`, `.gemini/antigravity/brain/` paths alongside `.claude/` paths (without false-positiving on legitimate in-repo `.agents/` paths).
   - Update `--self-test` in both scripts to assert `.gemini` / `antigravity/brain` leaks are caught and refused.

5. **Instrument Usage Docs (`tools/audit/seat/INSTRUMENTS.md` / `tools/audit/seat/instruments/*.md`)**:
   - Update `instruments/seat_gen.py.md`, `instruments/policy_reread_check.py.md`, `instruments/token_ledger.py.md`, `instruments/session_yield.py.md`, `instruments/ref_privacy.py.md`, and `instruments/plan_public.py.md` (and `INSTRUMENTS.md` one-liners only if changed) accurately describing the Antigravity options and behaviors while keeping doc sizes clean (`ref_privacy`, `policy_lint.mjs`, `moved_paths.py`, `tmp_paths.py`).

## Verification & Handoff Protocol (`fixer.md`)
1. Write failing tests first for each change, implement the clean minimal refactor/addition, verify `--self-test` passes for every modified instrument and `tools/audit/seat/selftest_wiring.py --check`.
2. Verify `GATE_SCOPE=auto` scoped checks:
   - `python3 -I tests/structure.py`
   - `python3 -I tests/entities.py`
   - `python3 -I tools/audit/archscore/score.py --diff origin/main` (`dS >= 0`)
   - `python3 -I tools/audit/seat/bare_array.py --check` / `shell_hazard.py --check` / `tmp_paths.py --check` / `ref_privacy.py --check`
   - `node tools/policy/policy_lint.mjs` and `node tools/policy/brief_lint.mjs` (if touched)
   - `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) ./tests/run.sh` (or `tools/pr/prepr.sh` scoped).
   - Run `python3 -I tools/audit/seat/mutant_run.py` on your changed lines and record every killed/survived mutant accurately.
3. Build a compliant PR body (matching `.github/PULL_REQUEST_TEMPLATE.md`: `## Summary`, `## Closes`, `## Root cause` / `## Red checks` if any, `## Verification`, `## Architecture score`, `## Residual risks`, `## Forward-carry`, `## Head`) with exact command outputs and zero host home paths.
4. Push code commit to `refs/heads/handoff/r11-antigravity-instruments` and body commit to `refs/heads/handoff-body/r11-antigravity-instruments` (via `tools/audit/seat/body_push.sh`), verify both refs with `git ls-remote`, clean up any `handoff-wip/*` ref, and stop cleanly.
