# D13-s1: first-pass yield, rounds per merge, verdict coverage

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Window `v10.0.0..baseline`: 772 first-parent commits, 670 merged pull requests, `api_failures=0`.

## Method

`fetch_window.py` froze the window into `window.json`; the other harnesses replay that file through the production readers, so they need no network. `rereview.py` also needs a clone holding the verdicted heads. A verdict is a comment or review whose first line matches the brief's regex. Lanes in M2 are by head branch and author. The reviewers' bus refs were not read, so `rereview.py` hands `measure` the comment verdicts and stubs its roster and absorb halves.

## Measured outputs

| output | value |
|---|---|
| first-verdict yield | 324 / 552 = 0.587 |
| rounds per merge with a verdict | mean 2.022, max 14 |
| merges with no parsable verdict | 118 / 670 |
| of those: record, absorb, dependabot, other | 51 of 60, 31 of 40, 3 of 9, 33 of 561 |

Rule beside each lane: `fix-review.md` gives absorb a verdict form; no rule text exempts record or dependabot; `other` owes a verdict.

## Findings

### D13-s1-01 (medium, D13.M1): flow_metrics counts almost every re-review of a merged pull request as unchanged code

Over v10.0.0..baseline, flow_metrics.measure prints 158 merge-to-merge re-reviews of unchanged code; diffed against each merge's first parent the same rounds hold 18, of which 16 repeat the same head.

pr_patch diffs a head against its merge base with `tree`, origin/main by default. Once the pull request has merged, the head is an ancestor of main, the merge base is the head itself and the diff is empty, so any two verdicted heads compare equal: 147 of the 150 pairs that follow a merge verdict on a different head. The self-test's changed-diff arm uses a head that main never merged, so it passes.

- Command: `python3 dev/audit/rounds/round12/D13/s1/rereview.py <repo>` gives 158 re-reviews printed (18 true).
- Perturbation: diff each head against the first parent of its pull request's merge commit instead of the branch tip (--perturb); observed 18.
- Null control: `python3 dev/audit/rounds/round12/D13/s1/rereview.py <repo> --perturb` gives 2: pairs on different heads with an unchanged patch: 2 of 150 under both readings when the base is the merge's first parent; 0 empty patches.
- Fix scope: pr_patch takes the merge's first parent for a merged pull request; a self-test arm re-reviews a changed diff before the merge and measures after it.

### D13-s1-02 (medium, D13.M2): 23 merges that quote their verdict below the first line are counted as carrying none, unreported

statsHistogram reads 118 of 670 merges as carrying no verdict and 0 lines outside the grammar; 23 of the 118 quote a full `Fix review: merge <sha>` on a later line of a comment or review.

The reader takes only a body's first line, and its outside-the-grammar report is gated on that same line. From 2026-12-02 on, some merges' verdict reached the pull request only inside an approval or merge note, so 23 of the 33 uncovered code merges are a posting shape rather than a missing review, and nothing in the output says so.

- Command: `python3 dev/audit/rounds/round12/D13/s1/coverage.py` gives 23 merges.
- Perturbation: move each quoted verdict to its comment's first line (--perturb); observed 0.
- Null control: `python3 dev/audit/rounds/round12/D13/s1/coverage.py` gives 0: merges in the record, absorb and dependabot lanes that quote a verdict below the first line.
- Fix scope: The reader reports a verdict found below the first line as its own outside-the-grammar row; the merge path posts the verdict through app_comment.sh, whose first-line check already exists.

### D13-s1-03 (low, D13.M2): The coverage-by-class line puts 66% of merges in one untyped class

443 of 670 merges fall in `(untyped)`, and `ci` holds 40 automated absorb merges beside 23 seat-authored ones, so the line cannot separate a merge a lane exempts from one that skipped review.

prClass keys on a conventional title type, while most pull requests are titled by group id or plain sentence. The 33 uncovered code merges are spread over 9 classes. The comment above prClass cites delivery-status-tracking.md for a record exemption that rule no longer states.

- Command: `node dev/audit/rounds/round12/D13/s1/yield.mjs` gives 443 merges in (untyped).
- Perturbation: give each title without a conventional type one (--perturb type); observed 0.
- Null control: `node dev/audit/rounds/round12/D13/s1/yield.mjs --perturb answer` gives 443: a verdict added to one merge moves coverage by one and leaves this count alone.
- Fix scope: Class a merge by head branch and author (record, selftest-absorb, dependabot, other) and drop the stale citation.

### D13-s1-04 (low, D13.M2): 85 automated-lane merges carry no verdict and no rule text exempts them

51 record, 31 selftest-absorb and 3 dependabot merges carry no verdict; no rule in dev/governance exempts them, and fix-review.md states a verdict form for the absorb pull request.

The lanes merge on an App approval or an owner-account approval by their own workflow or guard. The rule text was removed or never written: fix-review.md maps SELFTEST-ABSORB VERIFIED to a merge verdict, and 31 of 40 absorb merges post none; RULINGS.md says a merge verdict precedes every merge.

- Command: `node dev/audit/rounds/round12/D13/s1/yield.mjs` gives 85 merges.
- Perturbation: post one verdict comment on one uncovered absorb merge (--perturb answer); observed 84.
- Null control: `node dev/audit/rounds/round12/D13/s1/yield.mjs --perturb type` gives 85: retitling merges does not move the count.
- Fix scope: One sentence in fix-review.md naming the three lanes and the guard that replaces the verdict in each; policy, so the owner approves it.

## Non-findings

- Every first-parent commit of the window was asked of the API and none failed; 772 commits, 670 merged pull requests, 102 direct commits (stamps and nightly kill records). `python3 dev/audit/rounds/round12/D13/s1/fetch_window.py <repo>`: api_failures=0
- Measured output: first-verdict yield 324 of 552 = 0.587; by week of merge it runs 0.475 to 0.684. `node dev/audit/rounds/round12/D13/s1/yield.mjs`: brief_yield=0.5870
- Measured output: 1116 verdicts over 552 merges, mean 2.022 rounds, max 14 (#4154, #3872); 278 merges had one verdict. `node dev/audit/rounds/round12/D13/s1/yield.mjs`: rounds_mean=2.022 rounds_max=14
- The brief's loose regex and the wave's VERDICT_RE agree on every verdict line of the window, so no yield figure depends on which is used. `node dev/audit/rounds/round12/D13/s1/yield.mjs`: wave_yield=0.5870 brief_yield=0.5870 wave_outside_grammar=0
- Rounds after the first split into 398 repairs, 150 re-verifications of a moved head and 16 repeats at the same head. `node dev/audit/rounds/round12/D13/s1/yield.mjs`: later_repair=398 later_reverify=150 later_repeat=16
- Re-verifying a moved head is not idle: 44 of 150 such rounds returned blocked, and 148 of 150 read a changed branch patch; review_carry answers FRESH-REVIEW on all 150. `python3 dev/audit/rounds/round12/D13/s1/rereview.py <repo>`: next_blocked=44 true_unchanged=2
- Every parsable verdict arrived as an issue comment, and reading reviews adds none. `node dev/audit/rounds/round12/D13/s1/yield.mjs`: endpoint[issue comment]=1116
- flow_metrics.measure's first-pass count agrees in rule with the comment reader: 313 of 537 over non-record merges judged before their merge. `python3 dev/audit/rounds/round12/D13/s1/rereview.py <repo>`: measure_first_pass=313/537
- Coverage falls by exactly one when one verdict is re-shaped out of the grammar, and the line is then reported. `node dev/audit/rounds/round12/D13/s1/yield.mjs --perturb reshape`: 552 -> 551, outside 0 -> 1
- 10 code merges quote no full verdict below a first line; 8 of them cite a verdict or a review ref in prose, #4182 has no comment or review and #4801 cites an evaluation approval. `python3 dev/audit/rounds/round12/D13/s1/coverage.py`: lane[other] 10 quote none

## Unfinished

None: both steps examined all 670 merges.

## Exposure

GitHub API at read: /commits/<sha>/pulls for the window, /pulls/<n>, /issues/<n>/comments, /pulls/<n>/reviews of its 670 merged pull requests; main's history; dev/governance; the review entries of dev/programme/RULINGS.md; bugclasses.json. One inbox note from the orchestrator.
