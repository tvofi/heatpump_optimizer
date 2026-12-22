Removes the two retired workflow scripts (`.claude/workflows/audit-fix.js` and `.claude/workflows/audit-wave.js`, card `E12-R-WORKFLOWS`, `ADR-R12-025`, source `dev/audit/yardstick/round12/EVALUATION.json` at `15632f0f71975a2fe9669d28093c2898ea54290e`) and the references tracked checks hold to them:

- `tests/closure.py`: dropped both paths from `INERT_EXCEPT`.
- `tests/closures.json`: dropped both phantom entries from `closures["tests/entities.py"]` via `python3 tests/closure.py prune`.
- `tests/case_closures.json`: dropped both paths from `tests/entities.py` span `'Nightly leftover A6/A11/A12/A13'` and from `files` (`617 -> 615`), re-indexed via `tests/case_select.py`'s `_entries` and `dumps` (0 `index_refusals`).
- `tools/ci/selftest_closures.json`: dropped both paths from `policy-lint-mutants` and `self-tests-outside-seat` via `tools/ci/selftest_scope.py`'s `prune_entries` and `write_table` in a single write (pruning one step at a time triggers `_collapse` to compare the unpruned step's 10 entries, including the 2 deleted files, against the 10 remaining tracked files and collapse it to `.claude/workflows/**`).

Neither `VERSION`, `manifest.json` version, nor `RELEASE_NOTES.md` was modified.

## Head

9ada18ba152af4d9506f6df7dbfbc8afbfe5c553

## Mutation proof

Reverted each cleanup independently in a temporary copy (working tree unchanged):

1. Restoring `.claude/workflows/audit-fix.js` and `.claude/workflows/audit-wave.js` into `tests/closures.json` without `INERT_EXCEPT` fails `closure.check()` (`rc=1`):
   `closure: files on the INERT list are inside a recorded closure (committed tests/closures.json): .claude/workflows/audit-fix.js, .claude/workflows/audit-wave.js`
2. Restoring both paths into `tests/closures.json` and `INERT_EXCEPT` fails `closure.check()` (`rc=1`):
   `PHANTOM: a committed closure lists a file that does not exist; ... tests/entities.py: .claude/workflows/audit-fix.js / .claude/workflows/audit-wave.js`
3. Dropping the two paths from `HEAD:tests/case_closures.json`'s `files` list without re-indexing produces 7 `case_select.index_refusals` entries (sample: `tests/features_inputs.py header: 615`, `tests/features_inputs.py header: 616`).

## Null control

At base `a8912b46825f7ab650b45c172e1630d8f8c82538`, both files exist (`37` and `109` lines, `9` `.claude/workflows/*.js` files) and `git grep -n 'audit-fix\.js\|audit-wave\.js' -- . ':!dev/audit'` returns 11 self-references plus 8 table/list references across `tests/closure.py`, `tests/closures.json`, `tests/case_closures.json`, and `tools/ci/selftest_closures.json`. At `9ada18ba152af4d9506f6df7dbfbc8afbfe5c553`, `7` `.js` files remain in `.claude/workflows/`, all `7` fail `node --input-type={module,commonjs} --check` as `codeql.yml` requires, and the grep returns empty. Live `tests/closures.json` has 0 non-real entries (`closure._is_real_file`).

## Figures

- `git ls-tree --name-only origin/main .claude/workflows/ | grep '\.js$' | wc -l`: 9 (base)
- `git ls-files .claude/workflows/ | grep '\.js$' | wc -l`: 7 (head)
- `git show origin/main:.claude/workflows/audit-fix.js | wc -l`: 37
- `git show origin/main:.claude/workflows/audit-wave.js | wc -l`: 109
- `python3 tests/closure.py selftest`: `ALL 137 closure shrink pins PASSED`
- `python3 tests/case_select.py --self-test`: `CASE-SELECT SELF-TEST: PASSED (89 checks)`
- `python3 -I tools/ci/selftest_scope.py --self-test`: `selftest_scope self-test: 185 checks, 0 failed`
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)`
- `node tools/policy/check-wave-script.mjs`: `310 passed, 0 failed`
- `python3 -I tests/throwaway_git.py --check`: `throwaway_git: 0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`

`PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh <body-file>` (code-keyed steps from first run before the 10-minute command wrapper closed stdout after `register check`):

```text
  ok       receipt                RECEIPT: none: not-ancestor
  ok       transport              [0s] no commit since the merge base writes under tools/audit/handoff/ handoff/
  ok       gate priority          0 (env, .gate-priority, then the critical-path default)
  ok       gate mode              [1s] MODE: FULL
  ok       policy_lint            [128s]  FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/ 
  ok       heavy slot             taken slot=0 label=prepr-1920488 expires_at=2026-12-22T16:22:23.254079+00:00
  ok       mutants                [314s] MUTANTS ok: every check this clone could drive turns the acceptance red when it is emptied -- corpus [checkIndex, checkDuplicates, checkBudgets, coverageOverTree, namedDocsOverTree, citationPresenceOverTree, orphanCapsOverTree, requiredContextsOverTree, checkProvenance, rowFreezeOverPlan, ruleBindingOverTree]; record [record-known-bad, checkRecord, checkTableSplit, checkRender, enumSkipLine, badRefLine, checkCounts, CAP_RES, checkPrBody, figureBlockProblems, frictionEntries, frictionKey, recordClassPaths, sunsetMarkerLine]
  ok       rules_sync             [0s] RULES-SYNC ok: every generated rule is the generated form of its source
  ok       fragments              [2s] FRAGMENTS ok: 13 canonical fragment(s) [GH_READ, GH_WRITE, GH_MERGE, GATE, DOC, WT, WT_REVIEW, RANK, tierOk, MERGE, mergePrompt, waitMainPrompt, stampPrompt] match every copy across 4 script(s)
  ok       hooks                  [13s] HOOKS ok: 4 wired hook(s) exist and pass their own --self-test
  ok       codeowners_gap         [5s] RESULT uncovered_files=0 count 
  ok       machinery ratchet      [61s]  ok nonproduction_merges 399 <= 454 + band 5; ok churn_per_kilo_product_lines 14750 <= 34898 + band 3636; ok target nonproduction_merges 399 <= 406 + band 5 (363 merge(s) past anchor 95e30c6d40ec, 48 down per 290);
  skip     brief_lint             no pinned path changed, so CI's briefs job reads this head's copy
  ok       field coverage         [810s] FIELD COVERAGE ok
  ok       agreement lane         [37s] AGREEMENT ok
  ok       register check         [2s] fold_ledger: 0 violation(s)
```

`PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=9ada18ba152af4d9506f6df7dbfbc8afbfe5c553 GATE_SCOPE=auto bash tools/pr/prepr.sh <body-file>` (remaining steps through completion):

```text
  ok       body path              not directly in a shared root
  ok       merge-base             [0s] a8912b46825f7ab650b45c172e1630d8f8c82538
  ok       code steps             reused from the receipt at 9ada18ba152a: no heavy slot, and the steps keyed to the code alone are dropped
  ok       transport              [0s] no commit since the merge base writes under tools/audit/handoff/ handoff/
  skip     code-keyed steps       PREPR_SKIP_CODE: heavy slot, gate mode, policy_lint, mutants, rules_sync, fragments, hooks, codeowners_gap, machinery ratchet, brief_lint, field coverage, agreement lane, register check
  ok       temp paths             [1s] tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since a8912b46825f
  ok       ref privacy            [2s] ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 312 line(s) added since a8912b46825f judged, 0 refused
  ok       shell hazard           [0s] no shell hazard on an added tools/**/*.sh line
  ok       inline walks           [2s] every inlined repo_root walk matches the canonical helper
  skip     code-keyed steps       PREPR_SKIP_CODE: pinned graders, self-test, wave-script
  ok       no version edit        [0s] 
  ok       claim files            [0s] byte-identical to origin/main
  ok       claims hygiene         [1s] claims hygiene: a8912b46825f7ab650b45c172e1630d8f8c82538 ok
  skip     closures               PREPR_SKIP_CLOSURES is set -- closures-autofix is the only check left
  ok       merged structure       [60s] STRUCTURE RATCHET PASSED (tests/structure.py at 9ada18ba152a, HEAD merged with origin/main)
  ok       ci predict             [9s] CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen) (at 9ada18ba152a, HEAD merged with origin/main)
  skip     code-keyed steps       PREPR_SKIP_CODE: diff mutants, no-copies
  ok       layout guard           [1s] layout: GUARD: 0 refusal(s) against a8912b46825f
  skip     code-keyed steps       PREPR_SKIP_CODE: throwaway git, claims register
  ok       preflight              [1s] 
  ok       pr-body                [2s] PR-BODY: 0 error(s) in /tmp/r12-eval-r-workflows-scratch/BODY.md -- no budget leaf raised over a8912b4682...9ada18ba15
  ok       figures                [0s] FIGURES: 5 resolved, 4 not verified, 0 refused
  ok       figure blocks          [0s] figure_block verify: 0 stored block marker(s) refused
  ok       carry                  [1s] CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s), at origin/handoff/audit-r11-roster 1b269844fb
  info     carry targets          no roster group answers for branch 
  skip     unpinned sites         the diff adds no unpinned mutation site
  skip     push order             HEAD is detached, so no branch of this repository is the pull request's head
  skip     ancestry reds          HEAD is detached or the branch unnamed, so no remote branch of this repository is the pull request's head
  skip     receipt                PREPR_SKIP_CODE set, so no full run and none written
  skip     receipt ref            PREPR_SKIP_CODE set, so the code lane did not run and none written
PRE-PR: 9ada18ba152af4d9506f6df7dbfbc8afbfe5c553 00000000000000000 rc=0 elapsed=81s; full log: /tmp/prepr-log.V7HJlBtj (PREPR_VERBOSE=1 prints it on stdout)
```

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
