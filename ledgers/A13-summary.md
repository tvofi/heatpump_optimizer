# A13 summary — D5-s10 slice (.claude/hooks/*.sh, .claude/workflows/*.js, tools/plan/**)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, read in $WT (no edits there); perturbations were run in a separate worktree, $OUT/A13/pt, which has since been removed.

## Counts

- units=463 rowed=463 (`text_ledger.py check --dim D5 ledger.tsv <17 files>`: unrowed=0 orphan=0 malformed=0; `--plant`: plant_refused=1)
- claims=437, no-claim=26 (separators, `noqa` lines, `*:END` markers)
- verdicts: true=421, false=7, stale=3, unverifiable=6
- findings=7 (6 x C1, 1 x C5), all low

## Findings (findings.jsonl; harnesses in $OUT/harness/A13/)

| id | file | criterion | baseline -> perturbed |
|---|---|---|---|
| A13-1 | .claude/hooks/pre-edit.sh | C1: `.cursor/rules` said to be generated from `.claude/rules/`, and the refusal says to edit that dir. The real source is `dev/governance/rules/`. | wrong_source 1 -> 0 |
| A13-2 | .claude/hooks/session-start.sh | C1: "fifth and sixth lines" — the distance lines are actually the 4th and 5th; "HANDOVER trap 11" does not resolve | ordinal_mismatch 2 -> 0 |
| A13-3 | .claude/hooks/stop-selfcheck.sh | C1: "13 of 13 passing" — the self-test runs 16 helper cases | count_gap 3 -> 0 |
| A13-4 | tools/plan/size_durations.py | C1/C2: module docstring's model is wrong on 5 points (missing key `sizes_by_class_hours`, pooled `round_hours`, p90 `carries_per_part`, `sizes_hours` formula, active vs span hours) | contradicted 5 -> 4 |
| A13-5 | tools/plan/replan.py | C1: says six slots (default is 20); says only six started groups begin at t0 (all start); says `--measure-ci` is the one network path (`--measure-sizes` is another) | contradicted 3 -> 2 |
| A13-6 | tools/plan/group_costs.py | C1: the draw-acceptance rule (fired + minimum) is not what `simulate` applies | below_minimum_accepted_pct 49 -> 0 |
| A13-7 | .claude/workflows/web-fix-wave.js | C5: 14 sentences over 40 words, in 10 of 29 units | long_units 10 -> 9 |

Stale rows with no finding of their own:
- session-start.sh L99: says "three measured JSON ledgers"; .gitattributes routes 7 paths to ledgermerge.
- stop-selfcheck.sh L2: the header's "three-dot diff only / same set policy_lint measures" no longer holds; the changed set now includes index, worktree and untracked paths, and the prefix list is deliberately wider.
- replan.py L2202: "six in flight, eight working" are the fixture's caps, not the rule.

## Non-findings (checked, held)

- Hook self-tests in $WT: pre-bash 46/0, pre-edit 28/0, session-start 24/0, stop-selfcheck 29/0. always-fails exits 2 with "0 passed, 1 failed", as stated, and is not wired in settings.json.
- pre-bash parser: the known gaps are as documented (`sudo -u root pkill`, `$K x`, `p=$(pgrep x); kill $p` are not seen). Checked by reading the parser plus the self-test probes.
- web-fix-wave.js `VERDICT_RE` (node test, 9 inputs): merge or blocked with a 40-hex SHA parses, with or without a class; an abbreviated SHA, `PASS — merge`, shapeless text after the SHA, and a bare `blocked` are refused, all as the comment at L278 says.
- web-fix-wave.js VERDICT_CLASSES ⊇ bus.sh MECHANICAL_CLASSES (bus.sh L723 vs the literal). `policy_lint.mjs` holds blockClasses and statsHistogram (14 hits).
- audit-fix.js and audit-wave.js prompts are byte-identical, as their hand-mirror comments say. No workflow .js has an import. The web-*.js GH_READ fragment blocks have identical md5.
- audit-verify.js `panelOf`, `shardsFor` and `rcaOwed` match their comments. audit-find.js BOXES matches its placement comment, and DIMS covers every `dev/governance/dimensions/D*.md` (19).
- group_costs.py: MODEL_FACTOR = the measured dollars-per-hour ratios (27.8/7.7 = 3.6, 3.1/7.7 = 0.40, 1.7/7.7 = 0.22). The CLAMP is applied to blended hours, scale and overhead (L284, L317, L325). The self-test passes.
- size_durations.py: `pctl` vs numpy.percentile, 200 random cases, 0 mismatches. The self-test reports 0 failed.
- replan.py:
  - `substantive`, `merge_topic`, `levels`, `wall_minutes`, `wall_start_minutes` and `wall_segments` behave as their docstrings say (executed).
  - durations.json Analyze cap_minutes=30 with cancelled_rate 0.067.
  - The self-test with REPLAN_MUTATION_CHILD=1 reports 0 failed (234 ok).

## Unverifiable

- pre-bash L253: the "3 ms vs 26 ms" timings. This host measured 13.9 ms vs 78.4 ms.
- pre-bash L321/L327: cite PR 3294 and verdict 6718280627. GitHub reads were not allowed.
- group_costs L69: cites an incident path in the state dir, which is not in the tree.
- audit-verify L1: cites /mnt/project-files/audit-r9/PLAN.md, which is absent from the host.
- audit-wave L1: makes an inference about the workflow runtime's evaluation model, which cannot be checked here.

## Coverage, depth and gaps

- Every unit's text was read together with the code it sits on: the hooks in full, and the JS/Python with the code around each unit.
- Executed checks on every row:
  - the file's self-test (node --check for the JS);
  - a `git grep -F` of each backticked identifier or path (158 units carry tokens). Four tokens flagged as missing are false positives: `origin/main` is a ref, `record/` is a branch prefix, and the audit-wave lib path is one the comment itself says was not created.
- Per-claim executions were done only for the claims listed above.
- About 421 rows are `true` on the strength of reading the code plus the file-level self-test and token grep, not a dedicated per-unit script. That is especially so for the long rationale and history comments in replan.py (221 units) and the workflow .js files.
- not_reached: none by enumeration.
- C4 (history ratio) was not measured mechanically. Many web-fix-wave.js, stop-selfcheck.sh and replan.py units are mostly history; no C4 finding is filed.

## Side effects and exposure

- Running session-start.sh `--self-test` in $WT runs its installers for the claimnotes and ledgermerge merge drivers when they are missing. git config is shared with /home/user/heatpump_optimizer; both drivers are set there now, and I cannot tell whether they were set before. The self-test also wrote role-pack-*.md under the $WT git dir.
- Exposure: a `git grep "start at 15"` incidentally listed dev/audit/rounds/round11/D5/s10/workflow_claims.py (a prior round's file, one line). It was not opened or used.

## for D6

None raised. All units in this slice are code comments.
