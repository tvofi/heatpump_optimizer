# D11 s3 (files tools/policy/**) -- controls that fired

Trees: private clone of baseline 20d2f3a9 at out/B/tree (mutation lane), worktrees out/B/tree2, out/B/tree3 (hand perturbations). PYTHONPATH=tests/hastub, private HPO_PLANDATA. Drivers: out/B/h/empty_drive.mjs (empty one function's return, run assertAcceptance), out/B/h/replace_drive.mjs (exact one-occurrence replacement).

## policy_lint.mjs check classes (enumerated from `node tools/policy/policy_lint.mjs --list` plus every `check:` literal in tools/policy/*.mjs)
--list: citations, counts, no-gh, budgets, orphan-caps (prints as [budgets]), index, duplicates, pr-body, named-docs, citation-presence, coverage, provenance, required-contexts, row-freeze, rule-binding, record, render, stats, sunset. Printed but not in --list: known-bad, table (checkTableSplit), (driver), probe; --hooks prints HOOKS ok/REFUSED.

- baseline default run: `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes`, rc=0 (required-contexts bypass_actors field printed as skip: token cannot see it).
- mutation lane: `node tools/policy/policy_lint_mutants.mjs` -> 25 PIN (corpus: checkIndex, checkDuplicates, checkBudgets, coverageOverTree, namedDocsOverTree, citationPresenceOverTree, orphanCapsOverTree, requiredContextsOverTree, checkProvenance, rowFreezeOverPlan, ruleBindingOverTree; record: record-known-bad, checkRecord, checkTableSplit, checkRender, enumSkipLine, badRefLine, checkCounts, CAP_RES, checkPrBody, figureBlockProblems, frictionEntries, frictionKey, recordClassPaths, sunsetMarkerLine), entry exit-status DRIVEN (1 red / 0 green), `MUTANTS ok`, rc=0, 7m23s. Every PIN line names a FIXTURE VACUOUS refusal, i.e. the mutation applied (no CRASH / not-applied rows).
- classes with NO mutant in the lane, driven by hand (empty_drive, each assertAcceptance rc=1): checkNoGh (`no-gh produced 0 error(s) ... 1 required`), checkCitations (`citations produced 0 ... 5 required`), checkSunset (`sunset produced 0 ... 5 required`), checkNamedDocs, checkOrphanCaps, checkRowFreeze, checkCitationPresence, checkCoverage, checkRuleBinding, recordDiffParity, mergeRecordClass, statsFamilies (5 refusals), frictionIds (`stats produced 12 ... 19 required`), frictionResolves, failingCheckNames, redsOverCommits, redOwed, inheritedReds, redHistoryRecordLine; statsHistogram -> acceptance throws (process would exit non-zero).
- hand-driven and NOT caught in the acceptance: lintFile (finding 1), applyKnownBad (finding 2), detectorFires (sunset input; info-only class, over-fires rather than silences -> no refusal at stake, not a finding), knownBad emptied (fail-closed in the default run: all 5 recorded defects would surface as errors).
- no-gh per-arm: lossy and general arms each removable with FIXTURE ok 96 (finding 3).
- --hooks: `node tools/policy/policy_lint.mjs --hooks <fixture>`: missing/empty/unreadable/broken/self-test-fails/bad-matcher/bad-type/bash-under-edit-matcher rc=1; star/no/empty/bash-matcher rc=0; own settings `HOOKS ok: 4 wired hook(s)` rc=0. Control lives in tools/pr/prepr.sh --self-test.
- fixture deletion: removing tools/policy/fixtures/policy-rot/no-gh.md:3 -> `FIXTURE VACUOUS: check 'no-gh' produced 0 error(s) on the rot fixtures, 1 required`.
- policy_lint_envmatrix.mjs: run started, stopped at the time limit before a verdict (see coverage.tsv).
- library modules: dependencyBumpProblems emptied -> `FIXTURE VACUOUS: the Dependabot contract's control(s) stayed silent`; dependabotManifests emptied -> `FIXTURE VACUOUS: the Dependabot arm refused a clean dependency bump`; inspectRender emptied -> `check 'render' produced 0 error(s) ... 4 required`.
- canonical rule sources (dev/governance/rules/*.md) are not in policyFiles() (58 = 68 corpus-filter paths less the 10 sources); a plant there is caught only through the generated .claude/rules copy, which rules_sync --check forces to match. Positional run on the source does report it (3 errors). Chain holds; not a finding.

## Readings
- `policy_lint.mjs --budgets`: always-loaded ~3610 tokens vs cap 3349 (+500 band = 3849); corpus ~72271 vs 72206 (band 72706); role fixer 6269 vs 5852 (band 6352); role record 7237 vs 7405; role policy 9988 vs 9958 (band 10458). Four of five aggregates sit above their cap inside the band. Per-file: 58 files, 34 at zero line headroom, 29 at zero token headroom.
- `policy_lint.mjs --stats --since v10.4.10` (run in the shared wt, read-only, github remote): 58 merged PRs; 28 carried a parsable verdict, 30 none; first-verdict yield 9/28 = 0.321; verdict classes over threshold: merge 20, class-open 9, mutation-vacuous 4, harness 3, other(untaught) family 3; friction ids over threshold: tools/audit/briefs/fixer.md 11 PRs/25 entries, .claude/rules/gate-scoping.md 7/9, .claude/rules/ci-autofix.md 4/6; WOULD OPEN: 7 issue(s). In the private clone (local origin) the same mode correctly prints `skip merge-enumeration ... UNCHECKED` and `Printing no histogram rather than a histogram of zeroes`.

## brief_lint.mjs
- no-arg acceptance: FIXTURE/CARRY/CONTROL/LEGACY-CONTROL/LEGACY-LISTED-CLEAN/TREEREV/PLAYBOOK/REPIN ok, rc=0 (7m12s).
- hand: lintAfterEdges emptied -> `FIXTURE VACUOUS: shape-defects acceptance pins missing: [edge-probe] after: 'no-such-group'` rc=1; checkShape emptied -> FIXTURE VACUOUS + `ISSUELESS VACUOUS` rc=1; lintPlaybook emptied (bare return) -> TypeError, rc=1.

## rules_sync.mjs --check (private tree3, each reverted)
baseline `RULES-SYNC ok` rc=0; --self-test 17 passed. Edit .claude/rules/gate-scoping.md -> DRIFT rc=1; edit .cursor/rules/claim-files.mdc -> DRIFT rc=1; orphan .cursor/rules/zz-orphan.mdc -> ORPHAN rc=1; orphan .claude/rules/zz-orphan.md -> ORPHAN rc=1; delete .claude/rules/ci-autofix.md -> `missing the generated form` rc=1; edit .agents/skills/policy-rules/SKILL.md -> DRIFT rc=1; reformat .agents/hooks.json -> DRIFT rc=1; frontmatter-only `paths:` edit -> DRIFT rc=1.

## Instrument self-tests (tree3)
agreement.mjs 233/233; agreement_py.py 7/0; agy_hook_bridge.py 76/0; budget_raise_gate.py 305/0; field_coverage.mjs ok; figure_census.mjs 13/0; figure_lint.mjs 22/0; fragments_sync.mjs 20/0 and no-arg FRAGMENTS ok (13 fragments, 4 scripts); friction_issues.mjs 105/0; role_pack.py 35/0; row_files_replay.py ok; sweep.mjs 21 assertions 0 failures; check-wave-script.mjs 302/0, and perturbing audit-verify.js "Do not file issues" -> 301 passed 1 failed rc=1.

## M5 non-findings
- rules copies, fragments, hooks wiring, figure blocks: each repeated mechanical shape already has a script (rules_sync, fragments_sync, --hooks, figure_lint) whose perturbation fired above.
- `policy_lint.mjs --self-test` in governance.yml:1010 is not a flag the script defines; it falls through to the default run (duplicate of policy-docs), so it is a redundant step, not a missing control (lead for D13 cost).
