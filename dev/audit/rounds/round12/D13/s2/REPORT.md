# D13-s2, round 12: block classes (M3) and the friction histogram's keys (M6)

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Window: merges first-parent in `v10.0.0..3b7bae2f98`, 772 commits, 670 pull requests, 102 commits with no pull request (stamps and nightly records), `api_failures` 0.

## Method

`collect.py` and `collect_checks.py` read the API once into `window.json` and `checks.json`; the measuring harnesses run offline on those, through production's own parsers. A verdict's prose and an entry's evidence are cut from the fixture, by the functions `collect.py` now holds; every count was the same before and after the cut.

`tools/audit/` in the tree under test is main's later copy, as the round's set-up directs. `red_blocks.py` therefore reads the `inherited-named` row from the baseline commit as well: not ready there, ready in the later copy.

The buckets are this seat's own and stand in `block_classes.mjs`'s header.

## Blocks by class

| class | blocks | pull requests |
|---|---|---|
| ci-red (aliases folded) | 94 | 66 |
| mutation-vacuous | 83 | 62 |
| class-open | 82 | 68 |
| conflict (aliases folded) | 22 | 20 |
| introduced-red | 21 | 17 |
| harness | 14 | 12 |
| metric-gamed | 8 | 8 |
| head-moved | 7 | 7 |
| absorb-verify | 6 | 5 |
| carry-missing | 5 | 5 |
| architecture-unsound | 4 | 4 |
| product-tradeoff-regression, red-unanswered, root-cause-unrecorded | 1 each | 1 each |
| 44 untaught words | 72 | one row per word in the harness output |

| bucket | blocks |
|---|---|
| engineering | 276 |
| orchestration | 131 |
| record and body | 14 |

The 115 red-check blocks by check run: 20 inherited on the same step (22 by check name alone), 22 mixed, 51 the head's own, 20 with no failed leaf check. The last group's only failed checks, if any, are aggregates or body checks.

The match is by check and step name, so two causes inside one step would read as one. 14 of the 20 were followed directly by a `merge` verdict, 6 of the 20 by a verdict at the same head.

## Friction ids by file

Share naming one file: 175 of 432 (0.405) over the window; 46 of 62 after the refusal of 2026-12-18.

| file | spellings |
|---|---|
| `dev/governance/roles/fixer.md` (113) | fixer.md 79, dev/governance/roles/fixer.md 26, fixer 8 |
| `.claude/rules/gate-scoping.md` (17) | gate-scoping.md 10, gate-scoping 7 |
| `.claude/rules/ci-autofix.md` (11) | ci-autofix.md 6, ci-autofix 5 |
| `.claude/rules/finding-propagation.md` (10) | finding-propagation.md 7, finding-propagation 3 |
| `dev/governance/roles/orchestrator.md` (5) | orchestrator 2, orchestrator.md 2, dev/governance/roles/orchestrator.md 1 |
| `dev/governance/roles/designer.md` (4) | designer.md 2, designer 2 |
| `.claude/rules/ratchet-budgets.md` (3) | ratchet-budgets 2, ratchet-budgets.md 1 |
| `.claude/rules/defect-root-cause.md` (3) | defect-root-cause.md 3 |
| `dev/governance/roles/fix-review.md` (2) | fix-review.md 2 |
| `.claude/rules/brief-citations.md` (2) | brief-citations 2 |
| `CLAUDE.md` (2) | CLAUDE.md 2 |
| `dev/governance/roles/design-review.md` (1) | design-review.md 1 |
| `dev/governance/roles/root-cause.md` (1) | root-cause.md 1 |
| `dev/governance/roles/proposal-triage.md` (1) | proposal-triage.md 1 |
| names no file (257) | listed by the harness; `brief` 11, `dev/governance/rules/gate-scoping.md` 10, `prepr-closures` 8 lead |

## Findings

### D13-s2-01 (medium, bug): 20 of 115 red-check blocks were spent on a red main already carried

In v10.0.0..3b7bae2f98, 20 of the 115 `blocked` verdicts classed ci-red or introduced-red sit at a head whose every failed leaf check, on the same failed step, was already failing on main at that time.

`bus.sh post` grades a merge verdict with head_ready.decide at stage `verdict`; at the baseline its row `inherited-named` answers not-ready/red-inherited, so a reviewer who meets main's red can only post `blocked`, which opens another round. 10 of the 20 fall on 2026-12-10, after dev/audit/rca/inherited_red.py was wired into dispatch (78bd021648, 2026-12-03). After the baseline, main's copy of the row waives a named inherited red at `verdict`; no verdict in this window was posted under it.

- Command: `python3 dev/audit/rounds/round12/D13/s2/red_blocks.py`; value 20, exact.
- Perturbation: --perturb main-green: every main check run reads success, so class_red returns introduced; observed 0.
- Null control: 9 of 306, the same split over blocks of every other class: 2.9 % against 17.4 %.
- Leave one out: 5 days, 1 to 10 blocks a day; 10 remain without the largest.
- Fix scope: Confirm that main's later waiver of row `inherited-named` covers a red in a non-required check such as governance / instrument-self-tests (10 of the 20 name it), and count the class again over the next window; no second mechanism before that count.

### D13-s2-02 (medium, bug): VERDICT_CLASSES has no word for a code defect, so those blocks land on `other`

72 of the window's 421 `blocked` verdicts carry a class word outside VERDICT_CLASSES and VERDICT_ALIASES, and 25 of them, under 15 different words, say the code is wrong, for which the vocabulary has no plain word.

The taught list names test, harness, record and check-state faults. A reviewer who finds a defect writes their own word (code-defect 8, regression 3, bug 2, twelve others once each); parseVerdict routes each to `other`, and statsHistogram gives each its own row. dev/audit/README.md names `defect` and `claim-refuted` as block classes to route on, and the list holds neither. The alias map of 5b94bb85c6 folds check-state and conflict words only.

- Command: `node dev/audit/rounds/round12/D13/s2/block_classes.mjs`; value 72, exact.
- Perturbation: --perturb teach: `code-defect` joins VERDICT_CLASSES in memory; observed 64.
- Leave one out: 6 weeks, untaught share 0.108 to 0.269; 0.158 without the week with most untaught blocks, 0.171 overall.
- Fix scope: Teach one code-defect word in VERDICT_CLASSES and fold its synonyms, and those of mutation-vacuous already listed in FRICTION_FAMILIES, through VERDICT_ALIASES.

### D13-s2-03 (low, bug): The bare-role guard of the friction keyer covers 7 of 18 role contracts

frictionResolves takes the bare name of 11 of the 18 contracts under dev/governance/roles/ for the contract file, although policyKeyIndex states that no role contract's bare name is claimed.

BRIEF_FILE matches ^tools/audit/briefs/, the contracts' former directory. A contract that existed before the move is canonicalised to that path and stays guarded; one added since has no such path. So `designer: stale:` is accepted and filed on designer.md, while `fixer: stale:` is refused. In the window 4 entries on 3 pull requests were filed this way, two of them `evaluator-review-sha` and `evaluator-builder-done-form`.

- Command: `node dev/audit/rounds/round12/D13/s2/friction_keys.mjs`; value 11, exact.
- Perturbation: --perturb roles: BRIEF_FILE also matches dev/governance/roles/ and dev/governance/dimensions/, edited in memory; observed 0.
- Fix scope: Match the present contract directories in BRIEF_FILE, with a fixture row for one contract from each side of the move.

### D13-s2-04 (low, hygiene): `--budgets` prints rules at the generated path, so canonical ids name no file

Of the 62 friction entries merged since the contract began refusing unresolvable ids, all 62 resolve in production and 16 name no `--budgets` path, each spelled dev/governance/rules/<rule>.md.

CLAUDE.md calls dev/governance/rules/ canonical and .claude/rules/ generated. `--budgets` prints the generated path, so the canonical spelling, which frictionKey canonicalises, fails the match D13's step 6 defines.

- Command: `node dev/audit/rounds/round12/D13/s2/friction_keys.mjs`; value 16, exact.
- Perturbation: --perturb canonical: the rule paths `--budgets` prints read dev/governance/rules/; observed 0.
- Fix scope: Print the canonical path in `--budgets` as its `locate` already does for moved contracts, or have D13's step 6 count by frictionKey; one of the two.

## Non-findings

- Blocks on engineering outnumber blocks on record and body, so the brief's `high` condition does not hold: engineering 276, orchestration 131, record-and-body 14, of 421 (`node dev/audit/rounds/round12/D13/s2/block_classes.mjs`).
- Every `Fix review:` first line in the window parses under VERDICT_RE: outside_grammar 0 of 1116 verdicts (`node dev/audit/rounds/round12/D13/s2/block_classes.mjs`).
- No verdict arrived as a pull-request review; both endpoints were read: verdicts_from_reviews 0 (`node dev/audit/rounds/round12/D13/s2/block_classes.mjs`).
- Reshaping one blocked verdict out of the grammar lowers the count by one: blocked 421 -> 420 (`node dev/audit/rounds/round12/D13/s2/block_classes.mjs --perturb reshape`).
- The alias map folds what it names: 56 blocks written under one of its 13 words read as ci-red or conflict (`node dev/audit/rounds/round12/D13/s2/block_classes.mjs`).
- No comment or review list reached the 100 rows fetchWindow reads: longest list under 100 over 670 merges; api_failures 0 (`python3 dev/audit/rounds/round12/D13/s2/collect.py`).
- The id refusal of a19c1a0304 holds: every later entry resolves: late_accepted 62 of late_entries 62; over the whole window one_file is 175 of 432 (0.405), mostly before it (`node dev/audit/rounds/round12/D13/s2/friction_keys.mjs`).
- No entry is ambiguous or unparsed: ambiguous 0, unparsed 0 of 432 (`node dev/audit/rounds/round12/D13/s2/friction_keys.mjs`).
- An entry re-spelled README.md moves to the ambiguous row, one re-spelled without `.md` moves no file's count: ambiguous 0 -> 1 and ratchet-budgets.md 3 -> 2; ambiguous 0 and ratchet-budgets.md 3 -> 3 (`node dev/audit/rounds/round12/D13/s2/friction_keys.mjs --perturb ambiguous; node dev/audit/rounds/round12/D13/s2/friction_keys.mjs --perturb bare`).

## Harnesses

- `dev/audit/rounds/round12/D13/s2/collect.py`
- `dev/audit/rounds/round12/D13/s2/collect_checks.py`
- `dev/audit/rounds/round12/D13/s2/universe.mjs`
- `dev/audit/rounds/round12/D13/s2/block_classes.mjs`
- `dev/audit/rounds/round12/D13/s2/red_blocks.py`
- `dev/audit/rounds/round12/D13/s2/friction_keys.mjs`

## Lead

- `tools/audit/seat/merge_train.py`, classify --pr: On 2026-12-10 several verdicts blocked on governance / instrument-self-tests steps that classify marked INTRODUCED, while the same steps were failing on main; whether its scope read was corrected since is not measured here.

## Unfinished

Nothing in the two steps. A re-read of the last 21 commits, taken as a check on `collect.py` after the prose cut, met the API's rate limit; the cut was applied to the fixture already read.

## Exposure

GitHub API, as the brief directs: /commits/<sha>/pulls, pulls, issue comments, reviews, check runs and jobs for the merges first-parent in v10.0.0..3b7bae2f98, and main's history. While locating the grammar, a search over the checkout showed header lines of round 5, 10 and 11 D13 harnesses, one naming an earlier round's untaught-block count; none was opened or used. Code comments in policy_lint.mjs and web-fix-wave.js cite earlier findings.
