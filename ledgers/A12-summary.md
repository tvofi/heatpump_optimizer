# A12: D5 sub-finder, seat D5-s10 slice tools/policy/**, baseline 20d2f3a9

units=1157 rowed=1157 (ledger.tsv; `text_ledger.py --dim D5 --plant check ledger.tsv <22 files>`:
units=1157 rows=1157 claims=1121 unrowed=0 orphan=0 malformed=0 plant_refused=1)

## Verdicts
- claim 1121: true 1061, false 13, stale 13, unverifiable 34
- no-claim 36: section banners, linter pragmas, and splitter artefacts. A regex literal or a `,` read as a
  comment counts as a splitter artefact, for example policy_lint.mjs#02acafd1db.* and agreement.mjs#efd2b7af60.
- unverifiable: units where every sentence describes a past measurement or review event (a commit, a round
  or a count at that time). These were not re-run.
- vendored: tools/policy/vendor/markdown-it.min.js has two rows. Its licence banner ("markdown-it 14.1.0 @license MIT")
  is true, and markdown-it.LICENSE is present. Its second unit is a splitter artefact inside minified code, so it is no-claim.

## Findings (7, all low, hygiene): findings.jsonl
Every harness is under $OUT/harness/A12/. Each perturbation ran in a private worktree (since removed), and the
harness reading moved from the baseline value to the stated value.
- A12-1 agreement.mjs, C1. The comment lists the dispositions pair:, module: and not-a-concept:. Discovery also accepts
  identical:, which 26 of 37 registry entries use. Readings: unnamed_kinds 1 -> 0.
- A12-2 policy_lint.mjs, C2/C1. Eleven header usage lines run `node .claude/workflows/policy_lint.mjs`, which node
  cannot load. The comment says there are "exactly three extensionless tracked files"; 16 are tracked. The :6115 comment
  claims an exact-equality pin, but the code checks one direction only. The comment says "eleven BLOCK CLASSES"; the
  executed blockClasses() returns 27. Readings: false_claims 13 -> 12, taken under each of two separate one-line edits.
- A12-3 friction_issues.mjs, C2. Three usage lines name `.claude/workflows/friction_issues.mjs`, which is not tracked.
  Readings: usage_dead 3 -> 2.
- A12-4 budget_raise_gate.py, C1. The :1290 comment says "one score line ... must be the figure". The executed
  score_check() accepts only the LAST score line. Readings: contradictions 1 -> 0.
- A12-5 policy_lint_envmatrix.mjs, C1. The comment says "thirteen outcomes"; DECLARED_ROWS holds 16.
  Readings: mismatch 1 -> 0.
- A12-6 fragments_sync.mjs, C1. The header says "five web-*.js" twice; the script itself compares 4.
  Readings: false_mentions 2 -> 1.
- A12-7 brief_lint.mjs, C1. The comment says "still reports the other two"; 15 acceptances are summed.
  Readings: mismatch 1 -> 0.

## Non-findings (checks that held)
- `fragments_sync.mjs` exempts `.claude/workflows/fragments_sync.mjs` from the keyless-push scan, and this is not a dead
  path. counts.mjs `canon()` spells the file's live path the old way. The self-test passed (20 passed, 0 failed) with
  both exemptions load-bearing.
- Self-tests executed:
  - agreement 233/233 probes
  - check-wave-script 302 passed
  - friction_issues 105
  - budget_raise_gate 305 checks
  - figure_lint 22
  - figure_census 13
  - fragments_sync 20
  - role_pack 35
  - agy_hook_bridge 76
  - agreement_py 7
  - sweep 21 assertions
  - field_coverage ok
  - rules_sync `--check` ok
- Comment counts that held:
  - COUNT_RULES has 9 rules (policy_lint "the other eight"; policy_lint_mutants "all nine count rules").
  - FRICTION_THRESHOLD is 3.
  - SHINGLE is 12.
  - The record mode prints four lines.
  - There are five aggregate caps (always_loaded_tokens, corpus_tokens and 3 roles).
  - REQUIRED_931DFFE has 10 entries with 1 conditional ("the nine below").
  - EXPECTED_SHAPES is 6.
  - agreement_py has eight cases.
  - Rounds 11 and 13 sit outside the old cadence.
- Facts about the tree that held:
  - `git ls-files` is 1517058 bytes, over the 1 MiB execFileSync default (counts.mjs, brief_lint.mjs).
  - Every role pack is longer than 10000 characters (`role_pack.py sizes`).
  - `.gitignore` carries `.*.mutant-*.mjs` for both directories.
  - The closures-, claims- and mutation-autofix jobs exist in tests.yml.
  - Commit `bc0f17ddb` exists.
- C2 path scan (`c2scan.py`, `c2paths.py`): every path a comment names that is missing from the tree falls into one of
  three groups:
  - a synthetic fixture name (POLICY-NOTES.md, docs/X.md, tests/deep.py);
  - a quoted history item (tools/audit/gate_lock.py inside a quoted friction entry);
  - a pre-move spelling that tests/layout.json's move map resolves. That covers 26 in policy_lint.mjs, which follow the
    file's own documented `canon` convention and were rowed true.
- Backticked identifiers (`c2tick.py`, a git grep for each one outside comment lines): 654 unit/token pairs. Every
  identifier that resolved nowhere was a tokenisation artefact (`COUNT_RULES.filter`, `identity-author.token`, `wf.includes`, `verification.reason`,
  `Array.prototype.sort`), not a dead name.

## C3/C4/C5 (mechanical; no finding filed)
- c5.py on the 21 non-vendored files counts units holding a sentence over 40 words, using text_ledger's own splitter.
  policy_lint.mjs has 149/477, brief_lint.mjs 20/108, friction_issues.mjs 14/62 and budget_raise_gate.py 14/79.
- Many of these hits are tables or usage blocks that the splitter merges into one "sentence", so the count is an upper
  bound. Real long sentences do exist (policy_lint.mjs:1 has a 44-word one).
- History-majority units (heuristic): 17 in policy_lint.mjs and at most 3 in each other file.
- No finding is filed for C3, C4 or C5, because the brief gives priority to C1 and C2 and the C5 counter is
  inflated by the splitter.

## Coverage and gaps
- All 1157 units were read against the code they sit on.
- Reading was done in condensed passes. For 251 long units, the first pass stopped at a prefix of 330 to 900 characters,
  and their tails were read in a second pass (tail0-5.txt). So no unit's text went unread.
- Most units have no targeted executed check of their own. 45 units carry one (special.tsv). For the rest, the verdict
  rests on a read of the code plus these mechanical checks:
  - the file's self-test;
  - identifier resolution;
  - path resolution.
  The `command` and `result` columns say so for each row.
- The ledger's `true` verdict for history-flavoured or design-rationale prose is a judgement made on reading. It is not
  a re-execution.
- Programs not executed:
  - `policy_lint.mjs --self-test` hit the 300 s timeout. `--self-test` is not one of its modes; `--list` was run instead.
  - `brief_lint.mjs`'s default run was partial (over 300 s).
  - `policy_lint_envmatrix.mjs` needs CI arguments, so it was not run.
  - `policy_lint_mutants.mjs` was not run.
  Units that describe these programs' runtime behaviour rest on reading plus the specific checks above.
- not_reached: none.

## Leads (outside D5 comment truth; no harness)
- tools/policy/agreement_py.py:54-56 (`SEARCH`) still lists `tools/seat`, a directory the tree does not have. The
  comment at :51-53 describes this correctly. This is a code hygiene lead for the D7 seat.

## for D6
- None. No document sentences were in this slice.

## Exposure
Read for this task:
- dev/governance/roles/COMMON.md, dimensions/D5.md and criteria/D5-criteria.md
- text_ledger.py's docstring
- CLAUDE.md, loaded by the harness
- To check comment claims: tests/layout.json, .gitignore, the job names in .github/workflows/*.yml,
  .claude/workflows/web-fix-wave.js (VERDICT_CLASSES), tools/release/stamp.py (RECORD_CLASS_RES),
  .claude/hooks/session-start.sh and policy_budgets.json
- Output from running the tools/policy programs. The brief_lint default run printed roster and carry lint lines.
No earlier findings were sought, and no GitHub reads were made.
