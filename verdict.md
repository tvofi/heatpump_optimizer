Fix review: blocked 330d9deca0c159d74729bff24a84acd829ecdc6f conflict: merge-tree against origin/main exits 1 on tools/audit/seat/r10_deeplink_mutants.py and tools/ci/selftest_closures.json
pending-ci: gate

Round 2, delta review of `git diff 1f8f10500d478c3cb001023bbe43cf8b93ecd3e2..330d9deca0c159d74729bff24a84acd829ecdc6f` (3 commits, 37 files, +174/-167), plus a targeted scan of `cf72e91a17..330d9deca0c159d74729bff24a84acd829ecdc6f` (129 files, +2540/-2431, all under `tools/`) because round 1's class finding asked that every split sentence in the commit be checked. Every round-1 prose finding (items 1-17 in `probe/pre-text-comments-tooling-tools-1f8f1050-local` at `dbe5386d036b213e8f727d9fcd8329c6dd4716e2`) is resolved and code is unchanged; the sole block is the unmerged conflict with `origin/main` under `fix-review.md` step 13.

## Blocking findings

1. `git merge-tree --write-tree refs/remotes/origin/main 330d9deca0c159d74729bff24a84acd829ecdc6f` (with `origin/main` at `d8f38327b87267b91f14ac81d5583ce166e986e0`, and likewise against `bb113e71a625d0147772f1ef50977e09192b802e` cited in `BODY.md`) exits 1 with two conflicting paths outside the claim files:
   - `tools/audit/seat/r10_deeplink_mutants.py` (1 hunk, lines 312-320): `origin/main` commit `d678adf527` updated `X25`'s anchors; this branch's round-1 commit edited the comment line immediately beneath `X25`. Clean at `cf72e91a17`, so this conflict is introduced by this branch.
   - `tools/ci/selftest_closures.json` (7 hunks): `origin/main` commit `57602b4ec8` removed 12 lines while stacked base `cf72e91a17` added 749 and removed 24. Already conflicts at `cf72e91a17`; untouched by `cf72e91a17..330d9deca0`.
   - `tests/closures.json` resolved cleanly via `LEDGER-MERGE` (`inert_reads.tests/class_ratchet.py`, 1997 entries).
   Carry: R12-TEXT-comments-tooling

## Round-1 findings verified resolved

Items 1-17 of `dbe5386d036b213e8f727d9fcd8329c6dd4716e2:verdict.md` were re-checked against the tree at `330d9deca0c159d74729bff24a84acd829ecdc6f`:

- Items 1-7 (false statements): `tools/audit/classes/n_uncleared_issue.py:12` now names `ConfigNotices.report` (`SetpointNotices` has 0 hits; `class ConfigNotices` is at `custom_components/heatpump_optimizer/setpoint_check.py:43`); `tools/audit/seat/replay_draws.py:11-16` restores one command per line matching `argparse`; `tools/audit/carry_audit.py:166-168` matches lines 300-307 (`note_sec` skips `NOTE_HEADING` on `blocked`; `kind_sec` consults it for every verdict and feeds `nonblock_words`); `tools/audit/seat/roster_lib.py:49-54,105-108` names `closing_stage`, `roster_edit.hold_done`, `roster_sync.hold_open`, and `roster_edit.close_discharged` (and `len(KINDS) == 21`); `tools/policy/check-wave-script.mjs:19-20` no longer says "It is INERT" (`tests/closure.py` lists it in `INERT_EXCEPT` at lines 982 and 1161); `tools/ci/gate.py:9-10` names tag `archive/probe/design-ci-rev4` (`1371a0a6ba74c3bbc7448abfd5f3320796d203ba`); `tools/audit/seat/ref_privacy.py:14-18` scopes the scratch-worktree sentence to the historical incident.
- Items 8-13 (split meaning/predicate): `tools/audit/seat/bus.sh:43-46`, `tools/policy/policy_lint.mjs:2721`, `tools/policy/policy_lint.mjs:7454-7456`, `tools/policy/policy_lint.mjs:2738-2739`, `tools/audit/seat/review_carry.py:12-19,126-129`, and `tools/audit/seat/round_metrics.py:77-80` all restore their subject, verb, joiner, or condition.
- Items 14-15 (unparsable splits and stray closing parens): all 6 phrases in `tools/policy/policy_lint.mjs:371-372,420-421,546-547,817-820` and `tools/policy/check-wave-script.mjs:14-15,231-232` are repaired; the stray closing parens in `tools/audit/seat/train.sh:17`, `tools/audit/seat/pr_args.sh:137`, and `tools/ci/sweep.py:39` are removed; `tools/audit/seat/pr_args.sh:1052` closing backtick and `tools/audit/seat/record_row.py:1491-1493` parens are clean.
- Items 16-17 (notes): `tools/audit/seat/plan_table.py:28` replaces "checks three things" with the listed checks; `tools/pr/prepr.sh:25` now cites `governance.yml`'s `instrument-self-tests` job (verified at `.github/workflows/governance.yml:465`).

## Notes (non-blocking)

2. Note: `tools/audit/seat/plan_table.py:28` lists seven of `_self_test`'s check groups and omits the `models column` check; it does not say "only", so the sentence is true as written.
   Carry: dismissed: accurate non-exhaustive summary

3. Note: the two `INERT READS` (`tools/audit/seat/row_position.py`, `tools/audit/seat/run_twins.py`) noted in round 1 remain unchanged in `tests/closures.json` and belong to `ci_predict.py --apply-inert` or the closures autofix outside this half.
   Carry: R12-TEXT-comments-tooling

4. Note: `python3 tools/audit/check_scopes.py --repo .` exits 1 on `D5 s2` (`4577` over `4500`, identical to base and round 1) and one unclassified policy file under `tools/policy/` that already exists at `cf72e91a17`. Neither is introduced by `cf72e91a17..330d9deca0`.
   Carry: dismissed: pre-existing at base

5. Note: `brief_lint.mjs` (reached `carry-1686.json` with 0 errors before the 10-minute command timeout), `tests/structure.py` (queued behind `brief_lint.mjs`), `ci_predict.py --base cf72e91a17` (timed out after `check_scopes.py`), `tests/entities.py`, and the full gate were not completed in this shared environment; `acorn` is absent so `.mjs` verification checked that every changed line sits inside comments rather than comparing acorn ASTs; `bash --pretty-print` is unsupported here so shell checks used `bash -n` plus code-prefix identity.
   Carry: dismissed: environment limit noted

## What holds

- Delta and full-range scope: `cf72e91a17..330d9deca0` touches 129 files, all `M` under `tools/`, with no mode changes and no edit to `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`, `tests/closures.json`, or either claim file. `dev/governance/roles/fix-review.md` matches `origin/main`.
- Code equivalence (`cf72e91a17..330d9deca0`): all 101 Python files have equal ASTs with docstrings stripped; all 19 shell files pass `bash -n` and have identical non-comment code prefixes before `#`; all 9 `.mjs` files changed comment lines only (the 2 lines without a leading `//` or `*` are interior lines of a `/* ... */` block comment in `tools/site/day_chart.mjs`).
- Split-sentence scan (`cf72e91a17..330d9deca0`): paren imbalances are paired across adjacent lines, backtick count shifts in `tools/audit/carry_audit.py:21,231` come from triple-backtick fences, `tools/audit/seat/cloud-setup.sh`'s `variables()` indeed prints 8 lines, `tools/audit/seat/bus.sh`'s updated inline helper comments (`snapshot`, `mkc`, `mkd`, `chk`, `fx`) match their bodies, and no new false statement or unparsable split was found.
- Checks passing at `330d9deca0c159d74729bff24a84acd829ecdc6f`: `policy_lint.mjs` (`TOTAL: 0 error(s) across 58 policy file(s)`), `policy_lint.mjs --budgets`, `policy_lint.mjs --verdict-class conflict`, `rules_sync.mjs --check`, `fragments_sync.mjs --check`, `check-wave-script.mjs`, `carry_audit.py --self-test` (`468 checks, 0 failed`), `git diff --check cf72e91a17..330d9deca0`, `ref_privacy.py guard --ref 330d9deca0 --commits 330d9deca0 --over cf72e91a17`, and `ref_privacy.py body-lines` on the delta patch.
- Combination matrix: not applicable. No product file or executable code changed, so no D12 row can move and the null control is the AST / comment-stripped identity above.
