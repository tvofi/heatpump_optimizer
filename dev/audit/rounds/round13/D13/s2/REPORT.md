# D13-s2, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Steps D13.M3 (block classes) and D13.M6 (friction keys). Window: v11.0.0 to the baseline, all of round 12 plus seven commits.

## Method

`fetch_window.mjs` snapshots the window from the API with every page. The other harnesses drive the production readers over it: `statsHistogram`, `fetchPullsBySha`, `enumerateMerges` and `frictionEntries` of `policy_lint.mjs`, `load` of `review_strength.py`, `read_verdicts` of `batch_build.py`. The engineering / record-and-body / orchestration bucketing is this seat's, stated in `block_classes.mjs`. A `landed` round is one whose blocked head is an ancestor of the baseline; it is not joined to a pull request.

## Findings

### D13-s2-01 (medium, bug, P2): Block-class readers miss 161 blocked review rounds published on probe/pre-* refs

Of the blocked review rounds published in v11.0.0..baseline, 161 stand only on probe/pre-<item>-<sha8> refs, which neither `policy_lint.mjs --stats` nor review_strength.py reads; 129 of their heads are ancestors of the baseline, and the two readers count 30 and 23 blocks.

Mechanism: batch_build.py's VERDICT_REF names verdict/<pr>, probe/rev-* and probe/pre-* as the homes a verdict is published at, and the batch route merges on them. fetchWindow reads only pull-request comments and reviews; review_strength.load reads only review/<pr>. When rounds moved ahead of the pull request, the pull request received only its final merge verdict. After 2026-12-24T02:18Z the readers count 0 blocks while 115 stand on probe/pre-*. The class-word check sits in bus.sh push-verdict and app_comment.sh, so 82 of the 161 carry a word VERDICT_CLASSES does not teach. A later home, RESULT.md on probe/pre-t-*, holds 15 more that batch_build cannot read either.

Metric: distinct (head, class word) blocked verdicts batch_build.read_verdicts reads on probe/pre-* in the window whose head no counted blocked verdict names. Perturbation: in a throwaway clone, republish one unseen probe/pre verdict as a review/1 commit with its own first line; 161 becomes 160.

Property: Every ref or endpoint the merge route accepts a review verdict from is read by every instrument that reports first-pass yield, rounds or block classes.

Seams: `git ls-remote origin 'refs/heads/probe/pre-*' 'refs/tags/archive/probe/pre-*'`

Command: `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && python3 dev/audit/rounds/round13/D13/s2/pre_verdicts.py --fetch --bus $TMPDIR/bus --snapshot $TMPDIR/window.jsonl`

Fix scope: One owner of the verdict homes, read by batch_build, review_strength and policy_lint --stats; rounds joined to the pull request that merged the head; the class-word check on the path that publishes a probe/pre verdict.

### D13-s2-02 (low, bug, N-vocabulary-drift): review_strength.py books the taught class code-defect as bookkeeping, not a real catch

review_strength.py counts 13 of the bus's 23 blocks in the window as real catches and 14 once REAL_CATCH holds `code-defect`, the word VERDICT_CLASSES teaches for a defect in the fixed code.

Mechanism: VERDICT_CLASSES gained `code-defect` (#4511) and the posters now refuse `regression` and `defect`, which REAL_CATCH/REAL_EXTRA hold. REAL_CATCH was not extended, so a code defect named with the only accepted word reads as bookkeeping. The guardrail's last line names only words neither real nor taught, so a taught one is never listed there; the header's `taught bookkeeping` row does list it.

Metric: blocked bus verdicts in v11.0.0..baseline that review_strength.load marks real. Perturbation: load(..., REAL_CATCH | {'code-defect'}); 13 becomes 14.

Property: Every taught block class is judged real or bookkeeping on purpose; a newly taught class cannot default to bookkeeping in silence.

Seams: `python3 -c "import sys;sys.path[:0]=['tools/audit/seat'];import review_strength as r;print(*r.class_sets(r.verdict_classes(open(r.WAVE_SCRIPT).read()),r.REAL_CATCH|r.REAL_EXTRA)['taught bookkeeping'],sep='\n')"`

Command: `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && python3 dev/audit/rounds/round13/D13/s2/pre_verdicts.py --fetch --bus $TMPDIR/bus --snapshot $TMPDIR/window.jsonl`

Fix scope: Judge code-defect in REAL_CATCH, and have the self-test refuse a taught class that neither list judges.

D13-s2-01 by day: 42, 41, 34, 41, 3 (12-23 to 12-27); 119 without the largest day.

## Non-findings

- No blocked verdict on a merged pull request was spent on a body, figure, carry or root-cause answer: the brief's `high` condition does not hold: blocked=30: engineering=21 record_and_body=0 orchestration=9 unbucketed=0 (197 merges, api_failures=0). `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && node dev/audit/rounds/round13/D13/s2/block_classes.mjs $TMPDIR/window.jsonl`
- Six blocks carry an untaught class word, each on its own row (double-fix, correctness, test-failure, logic-bug, fail-open, regression); all six predate the posters' refusal of 2026-12-25: untaught=6. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && node dev/audit/rounds/round13/D13/s2/block_classes.mjs $TMPDIR/window.jsonl`
- One `Fix review:` line stands outside the grammar and is reported, not folded in (#4812, line 56 of a comment): outside_grammar=1; perturbed: blocked 30 to 29, outside 1 to 2. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && node dev/audit/rounds/round13/D13/s2/block_classes.mjs $TMPDIR/window.jsonl`
- fetchWindow's single 100-item page loses nothing in this window: the fully paginated snapshot holds no pull request with more than 100 comments or reviews: over100=0. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl, then count items per pull request`
- Every Friction rule id in the window names exactly one --budgets file: entries=2 one_file=2 ambiguous=0 unnamed=0 share=1.000; CLAUDE.md=1, dev/governance/rules/ci-autofix.md=1. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && node dev/audit/rounds/round13/D13/s2/friction_keys.mjs $TMPDIR/window.jsonl`
- README.md is ambiguous; ratchet-budgets.md and ratchet-budgets name the same one file: perturbed README.md ambiguous=1; both ratchet spellings on_ratchet_file=1, ambiguous=0. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && node dev/audit/rounds/round13/D13/s2/friction_keys.mjs $TMPDIR/window.jsonl`
- The Friction id refusal (#4345) holds: after it every id resolves for production's keyer: before 132 of 370 entries, after 64 of 64; one-file share since v10.0.0 193 of 434. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/wide.jsonl v10.0.0 && node dev/audit/rounds/round13/D13/s2/friction_keys.mjs $TMPDIR/wide.jsonl v10.0.0`
- Observation, no mechanism found, so not a finding: Friction entries fell from 432 over 650 merges (v10.0.0..v11.0.0) to 2 over 197 (v11.0.0..baseline). The refusal is not the cause: 62 of its 64 later entries precede v11.0.0. Gap: whether friction fell or seats stopped writing it cannot be told from merged bodies: 434 entries over 847 merges, 2 of them over the last 197. `node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/wide.jsonl v10.0.0 && node dev/audit/rounds/round13/D13/s2/friction_keys.mjs $TMPDIR/wide.jsonl v10.0.0 && node dev/audit/rounds/round13/D13/s2/fetch_window.mjs $TMPDIR/window.jsonl && node dev/audit/rounds/round13/D13/s2/friction_keys.mjs $TMPDIR/window.jsonl`
- Known open D13-s2-04 no longer reproduces: --budgets prints the ten rules at their canonical path: rows under .claude/rules/ = 0, under dev/governance/rules/ = 10. `node tools/policy/policy_lint.mjs --budgets`

## Coverage

- D13.M3: 223 of 223 by `git log --first-parent --format=%H v11.0.0..9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 223 first-parent commits: 197 merged pull requests, both endpoints read with every page, api_failures=0; the other 26 commits resolve to no pull request. All 30 blocked verdicts classed and bucketed, taught words with no verdict listed (block_classes.out). Beyond the enumerator: 880 probe/pre-* refs (pre_verdicts.out). D13-s1-01 met: 35 of 197 merges carry no parsable verdict.
- D13.M6: 58 of 58 by `node tools/policy/policy_lint.mjs --budgets | awk '$2 ~ /^[0-9]+$/ && $1 ~ /\.md$/ {print $1}'`. Every id of every Friction entry on the 197 merges matched against all 58 paths; repeated since v10.0.0 (847 merges, 434 entries). D13-s2-04 met and no longer reproduces.

## Leads

- D13-s1: `tools/policy/policy_lint.mjs` statsRoundsLine: First-verdict yield (138 of 162) and rounds per merge are read from pull-request comments and reviews only, so rounds reviewed on probe/pre-* before the pull request opened are absent from M1; see D13-s2-01.
- D13-s1: `tools/audit/seat/scorecard.py` Y_rev / M_first: Both lines take verdicts.json; check whether its producer reads probe/pre-* refs.
- unknown: `dev/governance/roles/fix-review.md` Note: <class>: <text>: The contract asks for a class word on each Note line of a merge verdict; no code reading those lines was located, and many class slots hold prose.

## Harnesses

- `dev/audit/rounds/round13/D13/s2/fetch_window.mjs`
- `dev/audit/rounds/round13/D13/s2/lib.mjs`
- `dev/audit/rounds/round13/D13/s2/block_classes.mjs`
- `dev/audit/rounds/round13/D13/s2/friction_keys.mjs`
- `dev/audit/rounds/round13/D13/s2/pre_verdicts.py`
- recorded output: the `.out` files beside them

## Unfinished

Nothing in M3 or M6. The brief's paragraph on pricing `scorecard.py`, the pre-round metrics and the token ledger is under no numbered step, so this seat did not measure it.

## Exposure

GitHub API of tvofi/heatpump_optimizer: /commits/<sha>/pulls, /pulls/<n>, its issue comments and reviews for the pull requests merged in v10.0.0..baseline (847); the review, verdict and probe refs and their archive tags. Bodies and verdicts name earlier findings; none was used as evidence.
