# D13-s1, round 13: first-pass yield and verdict coverage

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`, window `v11.0.0..baseline` (223 first-parent commits). Steps D13.M1 and D13.M2.

## Method

`fetch.mjs` reads the commit-to-pull-request map and drives the production `fetchWindow`; `refs.py` reads the verdict files on numbered refs; `snapshot.mjs` reduces both to `window.json` (first lines, times and digests, no comment text). `measure.mjs` runs offline on `window.json` through the production `enumerateMerges`, `statsHistogram` and `waveVerdictRe`. `merge_set.py` compares the merge numbers with the API list. `inner.json` is `fetch.mjs --shard prs` over the 17 numbers `merge_set.py` prints as only_api.

Finding ids here are this round's; "known open D13-s1-01" is the entry handed over in the task.

## Findings

### D13-s1-01 (medium, bug): First-verdict yield reads 0.852 where 0.698 is true: blocks held on refs are never posted or counted

Of the 138 merges whose first posted verdict is `merge`, 27 had a `blocked` verdict earlier on their own numbered ref that no comment carries, so `--stats` prints first-verdict yield 138/162 = 0.852 where joining the refs gives at most 113/162 = 0.698.

Reviewer seats publish a round as a commit on probe/pre-<N>-*, probe/rev-<N>-*, verdict/<N> or review/<N>; what reaches the pull request is often only the final merge verdict. fetchWindow asks for issue comments and reviews alone, and statsHistogram computes yield and rounds from those. 55 blocked and 74 merge verdicts at (head, verdict) pairs no comment names sit on the refs, against 30 posted blocks; the mean is 1.457 posted verdicts per merge and 2.253 joined. The first lines of all 44 blocks behind the 27 flips were read: each names a head no posted verdict names and was committed after its pull request opened. Two merges move the other way (first posted verdict blocked, an earlier ref verdict merge), so 138-27+2=113. Refs named by topic rather than number are not joined, so the hidden count is a lower bound.

- Metric: merges whose first posted verdict is merge while an earlier blocked verdict at an unposted head sits on a ref numbered for that pull request
- Hooks: `tools/policy/policy_lint.mjs:statsHistogram`
- Perturbation: node dev/audit/rounds/round13/D13/s1/measure.mjs --perturb publish-blocks: each hidden block becomes a comment of its pull request (what posting every verdict, or reading the refs, would deliver). --perturb hide-ref-block removes one hidden block. Observed: publish-blocks: hidden_blocks 55 -> 0, flipped 27 -> 0, posted_first_yield 0.852 -> 0.685; hide-ref-block: hidden_blocks 55 -> 54, true_first_yield 113 -> 114
- Null control: flipped_prs=0 (with the blocks posted, the posted and the joined reading have no flipped merge)
- Seams: `node dev/audit/rounds/round13/D13/s1/measure.mjs --list`
- Fix scope: Either the relay posts every verdict, blocked ones included, or the --stats walk also reads the numbered verdict refs and their archive tags; until then the yield line says it covers posted verdicts only.

### D13-s1-02 (medium, bug): Pull requests a batch carried to main are missing from the merge population: 17 of 214

enumerateMerges returns 197 merges for v11.0.0..baseline while 214 pull requests merged into main; the 17 missing ones were carried by a batch, and 6 of them hold no posted verdict.

fetchPullsBySha maps each first-parent commit to one pull request (rows[0]) and enumerateMerges keeps one per commit. When a batch or stacked head merges, GitHub marks every contained pull request merged, 9 of the 17 with a merge_commit_sha that is itself a first-parent commit of the window, but /commits/<sha>/pulls returned only the carrier. The gap line prints nothing for them, so the coverage and yield denominators shrink silently. Counted in, merges without a verdict that no rule exempts rise from 12 to 18. #4809 was carried with `blocked` as its newest posted verdict.

- Metric: pull requests into main merged in the window (API list) for which enumerateMerges returns no row
- Hooks: `tools/policy/policy_lint.mjs:enumerateMerges`
- Perturbation: node dev/audit/rounds/round13/D13/s1/measure.mjs --perturb enumerate-carried: one carried pull request is handed to enumerateMerges on a row of its own. Observed: carried 17 -> 16, merges 197 -> 198
- Null control: only_window=1 (#5048 alone: it is the baseline merge itself, and merged_at is one second after the commit time that bounds the list)
- Seams: `python3 -I dev/audit/rounds/round13/D13/s1/merge_set.py`
- Fix scope: Compare the enumerated numbers with the API list of merged pull requests for the window, add the carried ones as rows naming their carrier, and print their count.

### D13-s1-03 (low, bug): 16 verdicts were posted twice, and the second copy counts as a review round

16 of the 236 posted verdicts repeat the preceding comment of the same pull request (same first line, same first 400 characters), which lowers the one-round yield --stats prints from 116/162 = 0.716 to 100/162 = 0.617.

The copies follow within about four minutes, most within seconds. In #5021 the first copy carries the bus relay line and the second does not, so two posting paths ran. tools/pr/app_comment.sh posts without first reading the comments already there. statsHistogram puts the copy in its `repeat` row and takes the merge out of oneRound.

- Metric: posted verdicts whose first line and first 400 following characters equal those of the preceding posted verdict on the same pull request
- Hooks: `tools/policy/policy_lint.mjs:statsHistogram`
- Perturbation: node dev/audit/rounds/round13/D13/s1/measure.mjs --perturb drop-double-post removes one second copy. Observed: double_posts 16 -> 15, one_round_posted 100 -> 101, repeat_entries 20 -> 19
- Null control: 4 of the 20 repeat entries are not copies (verdicts at an unchanged head with different text are separate reviews and stay rounds)
- Seams: `node dev/audit/rounds/round13/D13/s1/measure.mjs`
- Fix scope: The poster reads the pull request first and refuses a verdict whose first line and nonce are already there; the counter does not take a repeat of the same verdict at the same head as a round.

Leave-one-out for D13-s1-01: the flipped share by merge day runs from 0.000 to 0.391 over 11 days; without the day with most flips (2026-12-24) it is 18/139 = 0.129.

## Non-findings

- known open D13-s1-01 still reproduces: merges with no parsable verdict: 35 of 197: 23 exempt by the ruling of 2026-12-30 (16 record/autofix, 7 handoff/selftest-absorb), 12 not exempt (#4977 #4971 #4965 #4956 #4968 #4973 #4974 #4959 #4954 #4957 #4801 #4812) (`node dev/audit/rounds/round13/D13/s1/measure.mjs --list`)
- known open D13-s1-01, second half: --stats now splits by title type, which still mixes exempt and skipped: class ci: 8 without a verdict, 7 exempt and 1 (#4954) not; fetchWindow keeps no head branch, which is what the exemption is keyed on (`node dev/audit/rounds/round13/D13/s1/measure.mjs`)
- the commit-to-pull-request map was read whole: api_failures=0 over 223 first-parent commits; the 26 without a pull request are 19 release stamps and 7 nightly-kill records (`node dev/audit/rounds/round13/D13/s1/measure.mjs`)
- no verdict arrived as a pull-request review: comments 236, reviews 0; both endpoints read (`node dev/audit/rounds/round13/D13/s1/measure.mjs`)
- verdicts outside the grammar: 1: #4812 carries its verdict on line 56 of the comment, reported by the production reader and not counted (`node dev/audit/rounds/round13/D13/s1/measure.mjs`)
- no comment list was cut off at one page: 0 pull requests with 100 or more comments or reviews (measured on raw.json from fetch.mjs) (`node dev/audit/rounds/round13/D13/s1/fetch.mjs raw.json`)
- rounds per merge, posted verdicts: mean 1.457, max 4, distribution 1x100 2x51 3x10 4x1; later rounds: 30 after a block, 24 re-verifying a moved head, 20 repeats (`node dev/audit/rounds/round13/D13/s1/measure.mjs`)
- coverage by author: hpo-author[bot] 34 of 192 without a verdict, dependabot[bot] 1 of 5 (#4956) (`node dev/audit/rounds/round13/D13/s1/measure.mjs`)
- one verdict put out of the grammar lowers coverage by one: covered 162 -> 161, outside_grammar 1 -> 2 (`node dev/audit/rounds/round13/D13/s1/measure.mjs --perturb reshape`)

## Coverage

- D13.M1: 214 of 214. 197 first-parent merges plus 17 carried by a batch, all read for verdicts on both endpoints; numbered refs joined for the 197 (the 17 were not joined with refs). Findings D13-s1-01, -02, -03 of this report.
- D13.M2: 214 of 214. Every merge classed by title type, lane, author and exemption. Known open D13-s1-01 met and still reproducing (12 of 197 not exempt, 18 of 214 with the carried ones).

## Leads

- unknown: `tools/audit/seat/batch_build.py` `readers`: #4809 reached main inside #4918 with `Fix review: blocked 8b2ac212...` as its newest posted verdict. Whether a later merge verdict exists on a ref was not checked.
- unknown: `tools/pr/app_approve.sh` `--carry`: 15 merges landed at a head their last posted verdict does not name (measure.mjs last_verdict_not_at_merged_head). Whether each was a valid carry (own diff unchanged) was not measured.
- D13-s2: `.claude/workflows/web-fix-wave.js` `VERDICT_CLASSES`: The posted blocks use class words the vocabulary lacks (double-fix, correctness, test-failure, logic-bug, fail-open, regression), and the 55 blocks only on refs use more (card-css, wrong-caption, rule-lost, policy-lint). A block-class table built from comments misses the 55.

## Harnesses

- `dev/audit/rounds/round13/D13/s1/measure.mjs`
- `dev/audit/rounds/round13/D13/s1/merge_set.py`
- `dev/audit/rounds/round13/D13/s1/fetch.mjs`
- `dev/audit/rounds/round13/D13/s1/refs.py`
- `dev/audit/rounds/round13/D13/s1/snapshot.mjs`

## Unfinished

None.

## Exposure

GitHub, as the D13 brief directs: commits, pull requests, comments and reviews of the window, and the r12-era verdict files on numbered probe/verdict/review refs and archive tags. dev/programme/RULINGS.md for the exemption ruling. The seat task text listed four known open findings.

## Output of `node dev/audit/rounds/round13/D13/s1/measure.mjs`

```
RESULT api_failures=0 count
RESULT first_parent_commits=223 count
RESULT direct_commits_no_pull=26 count
RESULT merges=197 count
RESULT covered=162 count
RESULT endpoint_comments=236 count
RESULT endpoint_reviews=0 count
RESULT outside_grammar=1 count
RESULT posted_first_yield=138/162=0.852 share
RESULT rounds_mean=1.457 verdicts/merge
RESULT rounds_max=4 verdicts
RESULT rounds_distribution=1x100,2x51,3x10,4x1 verdicts x merges
RESULT one_round_posted=100/162=0.617 share
RESULT repeat_entries=20 count
RESULT reverify_entries=24 count
RESULT repair_entries=30 count
RESULT double_posts=16 count
RESULT double_post_prs=16 count
RESULT one_round_single=116/162=0.716 share
RESULT rounds_mean_single=1.358 verdicts/merge
RESULT prs_with_numbered_ref_verdict=147 count
RESULT hidden_blocks=55 count
RESULT hidden_merges=74 count
RESULT posted_blocks=30 count
RESULT flipped_prs=27 count
RESULT true_first_yield=113/162=0.698 share
RESULT rounds_mean_joined=2.253 verdicts/merge
RESULT flip_share_by_day=11days,min=0.000,max=0.391 share
RESULT flip_share_without_top_day=18/139=0.129 share(dropped 2026-12-24)
RESULT no_verdict=35 count
RESULT no_verdict_exempt=23 count
RESULT no_verdict_not_exempt=12 count
RESULT exempt_branch_merges=32 count
RESULT class_untyped=1/24,exempt=0 none/window
RESULT class_audit=0/5,exempt=0 none/window
RESULT class_bugclasses=0/1,exempt=0 none/window
RESULT class_build=1/5,exempt=0 none/window
RESULT class_card=0/3,exempt=0 none/window
RESULT class_chore=0/3,exempt=0 none/window
RESULT class_ci=8/17,exempt=7 none/window
RESULT class_closures=0/1,exempt=0 none/window
RESULT class_deps=0/1,exempt=0 none/window
RESULT class_docs=4/7,exempt=0 none/window
RESULT class_feat=3/13,exempt=0 none/window
RESULT class_fix=0/22,exempt=0 none/window
RESULT class_gov=0/1,exempt=0 none/window
RESULT class_group=0/58,exempt=0 none/window
RESULT class_perf=0/1,exempt=0 none/window
RESULT class_plan=0/1,exempt=0 none/window
RESULT class_policy=0/2,exempt=0 none/window
RESULT class_record=16/19,exempt=16 none/window
RESULT class_records=0/1,exempt=0 none/window
RESULT class_refactor=0/1,exempt=0 none/window
RESULT class_rulings=0/1,exempt=0 none/window
RESULT class_scopes=0/1,exempt=0 none/window
RESULT class_test=1/5,exempt=0 none/window
RESULT class_tests=1/4,exempt=0 none/window
RESULT author_hpo-author[bot]=34/192 none/window
RESULT author_dependabot[bot]=1/5 none/window
RESULT last_verdict_not_at_merged_head=15 count
RESULT carried=17 count
RESULT carried_merge_commit_first_parent=9 count
RESULT carried_no_verdict=6 count
RESULT carried_verdicts=17 count
RESULT carried_last_blocked=1 count
RESULT all_merges=214 count
RESULT all_no_verdict_not_exempt=18 count
RESULT all_posted_first_yield=148/173=0.855 share
RESULT thread_factor=1.09 process_cpu/main_thread_cpu (node GC and JIT threads; counts only, no timing rests on it)
RESULT load1=0.07 load
RESULT swapins=0 count
```
