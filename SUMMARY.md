STATUS: FINAL
# R12 pre-intake finder — D13, slice 2 of 3 (seat s2: steps M3, M6)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Slice rule: `scopes.json` D13 `seats` = [s1, s2, s3]; index 1 (remainder k-1 = 1) = s2 = steps M3, M6.
Harnesses are under `harness/` (run from the repo root at the baseline, with the files placed at `dev/audit/rounds/round12/D13/s2/`); their outputs at the baseline are `harness/m3.txt`, `harness/m6.txt` and `harness/m6g.txt`.

## Window and population
- Window: first-parent commits `v10.2.3..20d2f3a9` (2026-12-07 .. 2026-12-19).
- Enumerator: `python3 harness/fetch_window.py v10.2.3 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 window.json`
  → `RESULT commits=243 merges=197 non_pr_commits=46 api_failures=0`. The merges were resolved through `/commits/<sha>/pulls` (API mode), and the PR set matches `git rev-list --first-parent --merges --count` = 197 (compared as a set of numbers, not as totals). The 46 non-PR commits are stamp pushes.
- Verdicts are read from BOTH endpoints (issue comments and PR reviews) and ordered by timestamp.

## Coverage
| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M3 | `node harness/m3_block_classes.mjs window.json` (verdicts whose first line matches `^Fix review:\s*(merge\|blocked)`) | 325 verdicts / 149 blocked | 149 blocked (all) | 0 |
| M6 | `node harness/m6_friction_keys.mjs window.json` (`frictionEntries` over each body's `## Friction`) | 219 entries / 84 PRs | 219 (all) | 0 |
| M6 role guard | `git ls-files 'dev/governance/roles/*.md'` via `harness/m6_role_guard.mjs` | 18 contracts | 18 | 0 |

## M3 — block classes, three ways (window rows, `harness/m3.txt`)
Taught classes (VERDICT_CLASSES): 27. Rows by count: class-open 36, mutation-vacuous 27, ci-red 17, harness 7, metric-gamed 4, conflict 3, absorb-verify 3, head-moved 2, carry-missing 2. Untaught words: 48 verdicts across 25 words, each word on its own row. Outside the grammar: 0.
The bucketing is this seat's own and is stated in the harness header: engineering 91, unrouted (untaught/other) 48, orchestration 5, record-and-body 5.
18 of the 27 taught classes are unused in the window, including body, claims, version and the root-cause split. That matches fix-review.md C5, which moves paperwork into `Note:` lines under `merge`.

## M6 — friction histogram keys (`harness/m6.txt`)
Applying the brief's rule over the 58 `--budgets` paths: 71 of 219 entries (0.324) name exactly one file, 0 are ambiguous, 148 name no file, and 0 are unparsed.
Spellings per file: fixer.md — `fixer.md` 36, `dev/governance/roles/fixer.md` 5, `fixer` 3, `fixer.md#2` 3, `fixer.md#5` 2, `fixer.md#step-6` 1. gate-scoping.md — `gate-scoping` 7, `gate-scoping.md` 3. ci-autofix.md — `ci-autofix.md` 3, `ci-autofix` 3. finding-propagation.md — `.md` 2. root-cause.md 1, fix-review.md 1, ratchet-budgets.md (`ratchet-budgets`) 1.
Brief perturbations, all run:
- Re-spelling `ratchet-budgets` → `README.md` moves it to the ambiguous row (tests/README.md, dev/audit/README.md): `names_one_file=70 ambiguous=1`.
- Re-spelling it → `ratchet-budgets.md` leaves the file's count at 1 and changes only the spelling.

The brief's rule and `frictionKey` disagree on 60 entries (DIVERGE lines). 49 of them are finding D13-k2-2. 3 are bare `fixer`, which the keyer leaves verbatim by its documented design and the brief's rule resolves. 6 are canonical `dev/governance/rules/*.md` ids: they name no `--budgets` path because `--budgets` lists the generated `.claude/rules/` copies.

## Findings: 2 (`findings.jsonl`)
- D13-k2-1 (M3, medium): 48/149 blocked verdicts (32.2%) carry an untaught class word. These route to `other`, and bus.sh's exact-word mechanical dispatch misses 27 that are spellings of taught mechanical classes. Perturbation: teaching one word moves 48→42. Null control: 48.
- D13-k2-2 (M6, medium): the role-contract friction key depends on whether the contract has a legacy alias. The 7 moved contracts key to not-in-tree `tools/audit/briefs/` paths, and their bare or suffixed names stay verbatim and are refused by the pr-body contract. The 11 newer contracts resolve and are accepted. In the window, 49 entries across 22 PRs are filed under not-in-tree keys. Perturbation: BRIEF_FILE on the live directory moves 11→0. Null control: 11.
- Security/privacy (DX0) findings: 0.

## Non-findings (held)
- Grammar drift: 0 `Fix review:` lines outside VERDICT_RE, and 0 outside the merge|blocked population (`harness/m3.txt` RESULT lines).
- Merge enumeration: api_failures=0, and the PR set equals git's 197 first-parent merges.
- Friction vocabulary refusal (#4345, merged 2026-12-18): all 14 merges after it comply. 7 of them carry friction, and 24/24 entries resolve (`frictionResolves`). The 139 non-resolving entries all predate the refusal.
- Severity "high" condition (more block rounds on record/body than on engineering): does not hold. Engineering has 91 blocks against 5 for record-and-body.
- Ambiguous row: 0 entries at the window. The harness moves the row by exactly one under the README.md re-spelling.

## Leads (not findings, no harness)
- D13.md M6's rule matches `--budgets` paths, which list `.claude/rules/*.md` (generated), not the canonical `dev/governance/rules/*.md`. The 6 entries naming the canonical path read as names-no-file under the brief's rule. Owner: dev/governance/dimensions/D13.md.

## Coverage gaps
None in the slice.

## Exposure
GitHub REST read for the window: `/commits/<sha>/pulls`, `/pulls/<n>`, `/issues/<n>/comments`, `/pulls/<n>/reviews`.
