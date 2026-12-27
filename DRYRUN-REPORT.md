# R12-CLOSEOUT-CLEANUP Dry-Run Verification Report

Base: `origin/main` (`5611498b4ebc778f4cd4d701c5237d5a0f93e474`)
Roster inspected: `origin/handoff/audit-r12-roster` (`dev/programme/rosters/wave-r12-groups.json`)
Closeout scope: `R12-CLOSEOUT-CLEANUP` (`tools/audit/seat/closeout.py`, `tools/audit/seat/prune_refs.py`, `tools/audit/seat/instruments/closeout.py.md`)

## 1. Non-Destructive Pre-Cleanup Fixes (`handoff/r12-closeout-cleanup-p1`)

- `tools/audit/seat/closeout.py`:
  - Updated `MAX_BRANCHES` from `2` to `3` (and docstring target from `1-3` to `1-4`: `main` plus at most three development branches, per 2026-12-25 owner order for maximum 4 branches).
  - Added round-12 assertions to `self_test()` verifying `self_group_for("x/wave-r12-groups.json") == "R12-CLOSEOUT-CLEANUP"` and `roster_blockers` on a round-12 roster exempting `R12-CLOSEOUT-CLEANUP` while blocking on `R11-CLOSEOUT-CLEANUP`.
- `tools/audit/seat/instruments/closeout.py.md`:
  - Updated stale `R10-CLOSEOUT-CLEANUP` reference to `R<N>-CLOSEOUT-CLEANUP (derived from --roster-file)`.

## 2. `self_group_for` & Closeout Instrument Dynamic Checks

- `python3 tools/audit/seat/closeout.py --self-test`: `59 checks, 0 failed` (PASS)
- `python3 tools/audit/seat/prune_refs.py --self-test`: `139 checks, 0 failed` (PASS)
- `python3 tools/audit/seat/roster_lib.py --self-test`: `135 checks, 0 failed` (PASS)
- Dynamic round derivation across `wave-r9..r13-groups.json`:
  - `self_group_for("wave-r9-groups.json")` -> `R9-CLOSEOUT-CLEANUP`
  - `self_group_for("dev/programme/rosters/wave-r10-groups.json")` -> `R10-CLOSEOUT-CLEANUP`
  - `self_group_for("dev/programme/rosters/wave-r11-groups.json")` -> `R11-CLOSEOUT-CLEANUP`
  - `self_group_for("dev/programme/rosters/wave-r12-groups.json")` -> `R12-CLOSEOUT-CLEANUP`
  - `self_group_for("x/wave-r13-groups.json")` -> `R13-CLOSEOUT-CLEANUP`
  - `report_dir_for("dev/programme/rosters/wave-r12-groups.json")` -> `dev/audit/rounds/round12`
  - Negative controls (`notes.json`, `wave-r12-groups.txt`, `wave-groups.json`) all raise `RosterNotFound`.

## 3. Closeout Dry-Run (Non-Destructive)

- Roster readiness (`closeout.roster_blockers`):
  - `DRY: --apply would REFUSE: 72 group(s) other than R12-CLOSEOUT-CLEANUP not done`
  - `R12-CLOSEOUT-CLEANUP` is excluded from blockers (`False`).
  - `roster_lib.closeout_exempt` exempts 37 groups (`R12-RESERVE-01`..`36`, `R12-INSTR-D5-SEAT-CONTINGENT`), 0 exempt issues.
- Ref plan (`closeout.plan_refs` / `prune_refs.plan(..., lossless=True)`):
  - `rules: delete-merged-into-main=426, keep=9, keep-named-by-open-pr-or-group=170, keep-open-group-design=1, keep-unproven-unmerged=37, keep-young-tip=8532`
  - `plan: 426 tag(s), 426 delete(s), 8749 kept` (note: in a `--no-tags`/single-branch checkout, `8,609` unfetched tip SHAs read as unreadable-age `keep-young-tip`; `--apply` fetches `+refs/heads/*:refs/remotes/origin/*` first).
- Step 1 (`in-main`): `BLOCKED` on 5 expected pre-closeout items absent from `origin/main`:
  - `dev/programme/rosters/wave-r12-groups.json`
  - `dev/programme/round12/state/{PLAN-TABLE,FLOW-BOARD,RESUME-CURRENT,NEXT-SESSION-PROMPT}.md` (or `dev/archive/rounds/round12/state/...`)
  - `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)` (PASS).
- Step 2 (`refs`, dry): `ok` (0 failures; dry run writes nothing).
- Step 3 (`local`, dry): `local: 0 to remove, 0 kept`, `step local: ok`.
- Step 4 (`issues`, dry, `--successor 3394`): `BLOCKED` (`159 open issue(s) beyond the successor #3394 await a disposition, first #3313`; 160 total open non-PR issues; 7 open PRs).
- Remote ref inventory (`git ls-remote`):
  - `9,175` remote heads across `30` families (`461` unique tip SHAs present locally in single-branch checkout, `8,609` unfetched).
  - `11,817` `refs/tags/archive/*` tags on `origin`.

## 4. Stale Refs & Bare Citations Check

- `origin/main` `CITATION_PATHS` (`.claude`, `.github`, `dev/governance`, `dev/programme/rosters`, `CLAUDE.md`, `AGENTS.md`, `README.md`):
  - `1,117` distinct ref citations; `1` still exists as a live head on `origin` (`handoff/audit-r11-roster` in `dev/programme/rosters/wave-r11-groups.json`).
- `wave-r12-groups.json` (`origin/handoff/audit-r12-roster`):
  - `188` distinct ref citations; `171` currently exist as live heads on `origin` (protected while round 12 is open by `prune_refs.named_refs`; to be retargeted to `archive/...` at round-12 closeout).

## 5. Dead Docs Beyond Owner-Approved 2

- Per `dev/programme/RULINGS.md` (2026-12-25): owner approved deleting 2 items (`.claude/workflows/web-decomp-stage.js`, and `tools/audit/seat/codeql-triage-poll.sh` with `tools/audit/seat/instruments/codeql-triage-poll.sh.md`), and ruled that pictures and logos (`docs/img/brand/*.svg`, `docs/img/readme/*.svg`) stay.
- At `origin/main` (`5611498b4ebc778f4cd4d701c5237d5a0f93e474`):
  - Both owner-approved dead items are already absent.
  - Dead docs beyond the owner-approved 2 still present on `origin/main`: `dev/governance/roles/standing-roster.md` (8 lines) and `dev/governance/roles/standing-tick.md` (7 lines) — left untouched pending owner approval (their removal also requires updates to `CLAUDE.md`, `dev/audit/README.md`, `dev/programme/HANDOVER.md`, `dev/governance/config/policy_budgets.json`, and `tests/entities.py`).
- `tests/layout.py` reports `4` dead layout entries (`dev/programme/round*/phases.json` glob and 3 `.claude/workflows/carry-{1774,1795,201}.json` retired entries), `0` gitignore findings, `0` guard refusals.

## 6. Unreferenced Harnesses Check (`dev/audit/harnesses/`)

- Tracked files (excluding `__init__.py`): `505` (`486` unique basenames).
- Unreferenced anywhere outside `dev/audit/harnesses/` + `wave-r12-groups.json`: `0` (both by basename and by exact relative/full path).
- Unreferenced in non-historical live files (excluding `dev/archive/`, `dev/programme/`, `dev/audit/{rounds,rca,waves}/`, `closures.json`, `selftest_closures.json`, `wave-r12-groups.json`): `240` (historical/round-evidence harnesses), `265` referenced in live files or R12 roster.

## 7. Carry, Closure, Policy & Privacy Checks

- `python3 tools/audit/carry_audit.py --self-test`: `468 checks, 0 failed` (PASS)
- `python3 tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r12-roster roster`: `0 legacy carries; 0 stranded carry(ies)` (PASS)
- `node tools/policy/brief_lint.mjs`: `0 error(s) across 43 file(s)` + all acceptance self-tests PASS
- `node tools/policy/policy_lint.mjs`: `0 error(s) across 58 policy file(s)`, `KNOWN-BAD: 5 of 5`, `FIXTURE ok: 98 error(s) hold 329 pins` (PASS)
- `node tools/policy/policy_lint.mjs --budgets`: PASS
- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok` (PASS)
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED` (PASS)
- `tests/closures.json` path existence check: `0` missing paths (PASS)
- `tests/closure.py select` on `handoff/r12-closeout-cleanup-p1` diff: `MODE: SCOPED -- 0 script(s) run, 44 scoped out` (PASS)
- `python3 tools/audit/seat/ref_privacy.py --check` & `guard --strict`: `0 refused` (PASS)
- `python3 tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries` (PASS)
- `python3 tools/audit/seat/selftest_wiring.py --self-test`: `51 checks, 0 failed`; `--check`: `182 wired, 0 unwired, 0 index gap(s)` (PASS)
- `python3 tools/pr/ci_predict.py --base origin/main` (`orphans`, `layout`, `privacy`, `under-scoped`, `inert-siblings`, `left-inert`): `0` red predicted (PASS)
