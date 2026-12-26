Fix review: blocked a98364af36110146ad7c125d5b04770e775ca4ee conflict: git merge-tree --write-tree origin/main a98364af36110146ad7c125d5b04770e775ca4ee exits 1 with CONFLICT (content) in tools/ci/selftest_closures.json

Round: 1

## Block

- `a98364af36110146ad7c125d5b04770e775ca4ee` is stacked on an unmerged batch (`6e011d7b03`, merge-base `5b44b10d9568a950a21596fb828b72a1576135c3` against `origin/main` `d8f38327b87267b91f14ac81d5583ce166e986e0`), and `git merge-tree --write-tree origin/main a98364af36110146ad7c125d5b04770e775ca4ee` exits `1` with `CONFLICT (content): Merge conflict in tools/ci/selftest_closures.json`. `origin/main...a98364af36` carries 529 changed files (10,303 insertions, 3,893 deletions) from the unmerged base, whereas `6e011d7b03..a98364af36` modifies 62 files. `handoff-wip/r12-text-dev-docs-body` (`fb552336e97c10225712ae7bc038aa4c2e2ad486`) carries `REFUSAL` (`PREDICT governance / wave-script AGREEMENT UNMERGED: HEAD does not merge into d8f38327b872`) with no published PR body.
- Protected files changed vs `origin/main`: `RELEASE_NOTES.md` is modified directly in `6e011d7b03..a98364af36` (20 lines across `v11.0.2`, `v11.0.0`, `v10.4.11`, `v10.4.2`, `v10.2.6`, `v10.2.5`, `#3998`) and vs `origin/main`, and `tests/golden/card_claimed_drift.txt` is modified in `origin/main...a98364af36` (+2 lines `layout_editing_dragged` and `layout_editing_tidy` from the stacked base).
  Carry: R12-CLASS-CLOSE-GOV -- rebase R12-TEXT-dev-docs onto origin/main, drop RELEASE_NOTES.md edits if disallowed, and re-run body_push.sh before review

## Evidence

- Check 1 (`merge-tree`): `git merge-tree --write-tree origin/main a98364af36110146ad7c125d5b04770e775ca4ee` exited `1` (`CONFLICT (content): Merge conflict in tools/ci/selftest_closures.json`).
- Check 2 (governance/dev-doc accuracy, `policy_lint.mjs`, `env_drift.py`):
  - Reviewed `6e011d7b03..a98364af36` across 62 files (`.agents/`, `.claude/{rules,skills,workflows}/`, `.cursor/rules/`, `.github/CODEOWNERS`, `CLAUDE.md`, `RELEASE_NOTES.md`, `quality_scale.yaml`, `dev/README.md`, `dev/governance/{decisions,dimensions,roles,rules}/`, `dev/programme/plan-2026-09-open-issues.md`, `tools/audit/archscore/ABOUT.md`, `tools/audit/seat/{INSTRUMENTS.md,sweep_template.md,instruments/*.md}`). Policy files (`CLAUDE.md`, `dev/governance/**`, `.claude/**`, `.cursor/**`, `.agents/**`) are modified and require owner approval before merge. Doc updates align descriptions with the stacked base (removed dead CODEOWNERS entries, beat-job / CI-autofix / rule-count updates); `RELEASE_NOTES.md` edits are noted under Block.
  - `node tools/policy/policy_lint.mjs`: exited `0` (`TOTAL: 0 error(s) across 58 policy file(s)`, `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`); stderr carried `fatal: Not a valid object name audit-round2-evidence` because tags are omitted by `--no-tags`.
  - `node tools/policy/policy_lint.mjs --budgets`: exited `0` (all 58 per-file caps and all 5 aggregate caps within limits).
  - `node tools/policy/rules_sync.mjs --check`: exited `0` (`RULES-SYNC ok`).
  - `node tools/policy/fragments_sync.mjs --check`: exited `0` (`FRAGMENTS ok: 13 canonical fragment(s)` match across 3 scripts).
  - `node tools/policy/check-wave-script.mjs`: exited `0` (`329 passed, 0 failed`).
  - `python3 tools/audit/seat/selftest_wiring.py --check`: exited `0` (`182 self-testing, 182 wired, 0 unwired`, `0 index gap(s)`).
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: exited `0` (`claims hygiene: origin/main ok`); against merge-base `5b44b10d9568a950a21596fb828b72a1576135c3`: exited `0`.
- Check 3 (protected files): `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `tests/golden/claimed_drift.txt` are unchanged vs `origin/main`; `RELEASE_NOTES.md` is changed in `6e011d7b03..a98364af36` and vs `origin/main`; `tests/golden/card_claimed_drift.txt` is changed in `origin/main...a98364af36` (inherited from stacked base).
- Check 4 (privacy and whitespace scan): `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` exited `0` (`38 file(s) with a push site, 14 guarded, 7597 line(s) added since 5b44b10d9568 judged, 0 refused`). `git diff --check 5b44b10d9568...HEAD` exited `0`. Scanning `6e011d7b03..a98364af36` added lines found 0 absolute home directory paths or local usernames (only removed a legacy user-config path in `sweep_template.md`).
