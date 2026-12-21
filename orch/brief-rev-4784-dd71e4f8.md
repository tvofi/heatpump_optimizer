# Independent Delta Fix Review: PR #4784 (`R11-DOCS-TRUTH-DELTA`, critical path)

You are an **independent fix-review seat** (`dev/governance/roles/fix-review.md`) on Antigravity Cloud (`cloud-1`).
This is the **final gate** before Round 11 closeout (`closeout.py --apply`) and the `v11.0.0` stamp!

## Exact Targets
- **PR**: `#4784` (`fix/r11-docs-truth-delta-p2-1219-pr`)
- **Head SHA to review**: `dd71e4f8f8eba18753474269814b07e097e9d040`
- **Previously reviewed head (merge verdict)**: `e8f6db470ff34b8ac58833668230878272b0ac0b` (`Fix review: merge e8f6db470ff34b8ac58833668230878272b0ac0b` on `refs/heads/probe/rev-4784-7ae6b722`)
- **Base (`origin/main`)**: `7cb371d3e16b1708619134def3f7dd8a3f43db62` (already includes `#4333` and `#4359`)
- **Pre-minted bus nonce**: `121fca2144f14f2ee194b8b828c9f439`
- **Return ref**: `refs/heads/probe/rev-4784-121fca21` (push your full verdict commit with `Fix review: merge dd71e4f8f8eba18753474269814b07e097e9d040` OR `Fix review: blocked dd71e4f8f8eba18753474269814b07e097e9d040 <reason>` and `VERDICT.md` + `bus.sh push-verdict` if available).

## Verified CI Status at `dd71e4f8f8eba18753474269814b07e097e9d040`
- GitHub required `gate`: **`SUCCESS`** (including `tests / closures` PASS, `tests / coverage` PASS, `governance / instrument-self-tests` PASS, `pr-contract / pr-contract` PASS, `budget-raise-gate` PASS, `arch-score` PASS).
- Only red: non-required `tests / nightly-status` (last `workflow_dispatch` `50715060230`), already answered in `## Red checks`.

## What to Review (Adversarially, in a detached worktree at `dd71e4f8f8eba18753474269814b07e097e9d040`)
1. Inspect the full delta `e8f6db470ff34b8ac58833668230878272b0ac0b..dd71e4f8f8eba18753474269814b07e097e9d040` and the three-dot diff `git diff $(git merge-base origin/main dd71e4f8f8eba18753474269814b07e097e9d040)...dd71e4f8f8eba18753474269814b07e097e9d040` (should be ~15 files, +77/-34, 0 code-owned files, 0 budget raises).
2. Verify every conflict resolution from merging `origin/main` (`7cb371d3e16b`) into `#4784` (specifically `tests/structure_budgets.json`, `tests/mutation_ledger/killed_by/flow_lift.py/*`, `tests/config_flow_steps.py`, and any docs/strings) kept both sides cleanly with zero dropped assertions or accidental edits.
3. Verify the PR body accurately matches head `dd71e4f8f8eba18753474269814b07e097e9d040` (note: any non-blocking paperwork item ends `Carry: dismissed: <reason>` or `Carry: <GROUP>` so `carry_audit.py` accepts it).
4. Re-run independently in your detached worktree:
   - `PYTHONPATH=tests/hastub python3 tests/assistant.py`
   - `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`
   - `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`
   - `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies`
   - `PYTHONPATH=tests/hastub python3 tests/structure.py`
   - `python3 tests/env_drift.py --claims-only origin/main`
   - `node tests/md_tables.mjs`
   - `python3 tools/audit/archscore/score.py --diff origin/main`
5. Publish your verdict cleanly using nonce `121fca2144f14f2ee194b8b828c9f439`:
   - Prefer `bash tools/audit/seat/bus.sh push-verdict 4784 dd71e4f8f8eba18753474269814b07e097e9d040 121fca2144f14f2ee194b8b828c9f439 <verdict-file>` (pushes `refs/heads/probe/rev-4784-121fca21` with commit message `Fix review: merge dd71e4f8f8eba18753474269814b07e097e9d040` or `Fix review: blocked ...`).
   - Do NOT include agent attribution, `Co-Authored-By`, or local host paths.
