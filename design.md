# Design: R12-GOV-metrics

- **Read at:** code `3ed506859c` (`origin/main`; its one later commit is the v11.0.8 stamp). Row: `handoff/audit-r12-roster` `384498ec20`. Judges: `058b103409`, `c906a7af22`. Harnesses: `r12pre/find/D13-k1`, `-k2`, `-k3`, `D11-k2`, and `2b6bc9edf6`, `1c24cdd62f`, `dce878ca1c`, `a953fade52`.
- **Predecessor:** R12-INSTR-CLASS-BARRIERS, `a60e7960d6`, is already an ancestor of the base. It touches no file named here. Revalidate only if main moves these files.
- **Second version**, on `design-verdict/gov-metrics` `6fc0d0e86d`: p1.1, p2.6 and their evidence rows are new; p1.5, p1.7, sections 5 and 8 take its notes and routed decisions.
- **Rule of the whole design:** a metric reads one named thing, and a reading that was not taken prints `n/a` with its reason, never 0, never a pass.

## 1. Owners and split

Each metric has one owner; no change needs two. Three pull requests, in this order, because `tools/policy/policy_lint.mjs` and `.github/workflows/governance.yml` are hot and the other two do not touch them.

| part | owns | findings |
|---|---|---|
| p1 verdicts and friction | `tools/policy/policy_lint.mjs`, `tools/policy/friction_issues.mjs`, the `merge-subject-pr` entry of `tools/policy/agreement.mjs`, `.claude/workflows/web-fix-wave.js`, posters `tools/audit/seat/bus.sh` and `tools/pr/app_comment.sh`, the window step of `.github/workflows/governance.yml` | #4507 #4508 #4509 #4510 #4511 #4512 #4605, D13-s2-04 |
| p2 rates and cost | `tools/audit/round4/D11/d11lib.py` (reads, `bare`), `dev/audit/rounds/round4/D11/dora_keys.py`, `tools/audit/round4/D11/governance_cost.py`, `tools/audit/seat/flow_metrics.py`, `dev/governance/config/cfr_exclusions.json`, the job lists in `tests/entities.py` and their reader `governance_jobs()` in `tools/policy/agreement_py.py` | #4513 #4514 #4515 #4516 #4517, D13-s1-01 D13-s3-01 D13-s3-05 |
| p3 topics, harnesses, friction records | `tools/audit/seat/topic_grammar.py` (read by `bus.sh orphans`), `dev/audit/harnesses/r12_d14_gh_inputs.py`, `dev/audit/harnesses/r10_rca_flush_dispatch.py`, `dev/audit/rca/` | D14-s1-82 D14-s1-83 D14-s1-84, the ten friction issues, four key records |

`.claude/workflows/web-fix-wave.js` and `.github/workflows/governance.yml` are code-owned: p1 needs tvofi's review and says so in its body. No budget is raised. No file under `dev/governance/rules/`, `roles/` or `dimensions/` changes.

## 2. State at the base

Finder harnesses re-run on the base, finding by finding ("holds" means the defect is still there):

| finding | reading at the base |
|---|---|
| #4507 | **mostly gone**: the finder's window now reads 571 classified, 477 with a verdict (was 0), since #4884 skips stamps. Left: a non-stamp `(#N)` that does not confirm, and D13-k1-5's subject fallback |
| #4508 | holds: one failed `/pulls/4323` gives `classified_merges=0` after 759 requests |
| #4512 | holds: 18 contracts, 11 resolve bare and suffixed, 7 filed under a missing path |
| #4605 | holds: 14 ids at threshold in the week, 1 inside any one release |
| D13-s2-04 | holds: 16 of 62, 0 when perturbed |
| D13-s1-01 | holds: 158, 18 when perturbed |
| D13-s3-01 | holds: 0 of 128 merges reached; control 581 of 581 |
| D13-s3-05 | holds: 0.184 of the bill |
| D14-s1-82, -83, -84 | hold: 57 of 69; 3729.25 min; 4 merges |
| #4509 | holds: 94 merges carried none, no row for the lower-line verdicts |
| #4510 | holds: 386 merges `(untyped)`, no group class |
| #4511 | half done: spellings fold on read, no poster checks the word. Reviewer's run of `block_classes.mjs` (`1c24cdd62f`) on the base: 72 of 421 blocked verdicts untaught, 44 words |
| #4513 to #4517 | hold by reading of both files. Not re-run: the finder's cache is not on its ref, so the fixer rebuilds it with that ref's `d13_collect.py` first |

## 3. Shape

**p1**
1. *Window map (#4507).* `fetchPullsBySha` already skips stamp subjects. Any other commit whose `(#N)` does not confirm still voids the window. Separate the two causes `confirmGapMerge` merges into one boolean: `confirmed | other-merge | unread`. `other-merge` (the pull request was read and names another merge commit) skips that commit and counts it on a printed `GAP` row; `unread` still fails the window. `enumerateMerges` and `mergedPRs` read subjects through `resolvePrFromCommit(subject, [])`, which already tries `Merge pull request #N` first.
   *Second reader.* `tools/policy/agreement.mjs` declares this offline mode blind to `Merge pull request #N` and refuses an answer there. p1 drops that `narrow` entry and its comment, so the mode is compared like the other three readers. Its reason was that a zero from the fallback is the could-not-enumerate signal. No code reads that zero: every mode keys on `why`, and the run summary greps `merge-enumeration`. The comment above the exports of `policy_lint.mjs` ("deliberately not widened") goes too.
   *After a failed enumeration* (`why` set) the subject list is a count, never a population:
   - `--stats`: as today, no fetch and no histogram; its header count is now the real one.
   - `--sunset`: takes the arm `--stats` has: no `fetchWindowShared` call, `fetchError = why`, so honour rules print "not evaluated". Today it fetches the near-empty list, gets an empty map and can propose rules on no data; widened alone it would ask three reads per merge of an API that just failed.
   - `--record`: judges no disposition. It prints `RECORD: n/a (<why>); <n> merge(s) read from subjects, not judged`, skips `checkRecord` and the `record|` known-bad comparison, and still runs the table, cap and render checks, which read the tree and alone set the exit code. The summary stays UNCHECKED. Judging the list would print REFUSED on numbers no read confirmed.
   - `--record-known-bad --since`: exits 2 and writes nothing, since it would store that list as a measurement.
   - `enumSkipLine` keeps its `skip`, `merge-enumeration` and UNCHECKED words; its last clause becomes: numbers read from subjects are unconfirmed and nothing was judged over them.
2. *Retry (#4508).* `ghGet` tries again once, after 2 s, on a curl failure or HTTP 5xx, never on 4xx. The count prints as `retries=<n>` in the STATS header. `ghGetList` inherits it.
3. *Verdict below line one (#4509).* The first-line rule stays. In `statsHistogram`, a body whose first line is no verdict but which holds `^Fix review:` lower down goes to `unclassified` as `#<pr> (<endpoint>, line <n>)`. It is not counted as a verdict. The `STATS ENDPOINTS` sentence says first lines only.
4. *Lane class (#4510).* `prClass` returns `group` for `^R\d+-[A-Z0-9]`; other keys are unchanged. A second row prints the D13 brief's four lanes from one map: fix and feature (`fix`, `feat`, `group`), record and chore, bot cycles, other.
5. *Class words (#4511).* Reading already folds red and conflict spellings (#4822). Left: nothing checks the word when it is posted. Add `policy_lint.mjs --verdict-class <word>`: prints the taught word (rc 0), or rc 1 with the taught list. `push_verdict` in `bus.sh` and the verdict arm of `app_comment.sh` call it and refuse on rc 1; any other rc also refuses, naming the tool, since a seat can post again. Teach `code-defect`, and `seat-refused`, which `tools/audit/seat/cloud_dispatch.py:389` orders seats to post and no list holds: without it the new refusal would silence refusing seats. Both need a `null` row in `VERDICT_CLAUSES`, or `tools/audit/seat/review_strength.py` refuses. Neither joins `MECHANICAL_CLASSES`. Aliases: `bug` to `code-defect`; `mutation-survivor`, `mutation-survivors`, `mutant-survives`, `test-gap` and `tests-gap` to `mutation-vacuous`, since each says a wrong change would pass the tests; `seat-stopped` to `seat-refused`, since neither judged the head. The committed window has its reasons stripped, so these six fold on the word alone; the raw spelling stays in `why`. The other untaught words are refused with the taught list, and the seat posts again.
6. *Friction key (#4512, D13-s2-04).* One helper `livePath(p)`: `locate(p, at)` with an `at` that denies `p` itself, so a moved or lifted file resolves to its destination and every other path stays. `cmdBudgets` prints it; `policyKeyIndex` returns it as the value and still claims the legacy spelling as a candidate. `BRIEF_FILE` tests the live path against `dev/governance/(roles|dimensions)/`. One rule then holds for all of them: `<name>.md`, any path and `<name>-step-<N>` resolve; a bare `<name>` does not, since `orchestrator` names a seat (measured reason in the comment above `BRIEF_FILE`). **Contract effect:** `checkPrBody` starts accepting `fixer-step-5` and starts refusing the bare names of the 11 newer roles and of the four dimensions without a legacy path. The refusal text gains that form for a role.
   Issue titles move with the key. `pickNormalized` in `friction_issues.mjs` finds the old title through the same normaliser; a self-test row pins it for a role and for a rule, so no second issue opens.
7. *Recurrence window (#4605).* `friction_issues.mjs --window <iso>` prints the last first-parent commit before the Monday 07:00 UTC one week before the current one's; the workflow only wires it. On `schedule` and `workflow_dispatch` the histogram and the filer use it. The cron is weekly, so windows tile. On a stamp push the release histogram still prints and the filer does not run.
   *Cache.* The file is keyed on the window's two commits, so two windows in one file evict each other. The weekly histogram gets its own, `window-week.json`; `--record`, `--sunset` and the stamp's histogram keep `window.json`. `--sunset` reads friction from the release window, as today: a week is shorter and would propose more rules as quiet. Cost: one extra walk of the week on `schedule` and `workflow_dispatch`.

**p2**
1. *Reads.* `merged_prs(since=None)` orders by `UPDATED_AT` descending and pages until `updatedAt < since` (a merge is never newer than its update), with no page cap; the window start enters the cache name. A failed page raises. `git()` raises on a non-zero exit. `check_runs(sha, every_attempt=False)` adds `filter=all`. `bare` moves here. Callers `merge_census.py`, `standards_scorecard.py` and `verdict_sample.py` beside `dora_keys.py` pass nothing and read every page.
2. *Window required (D13-s3-01).* `dora_keys.py` exits 2 unless `D11_WINDOW_START`, `D11_WINDOW_END`, `D13_SINCE` and `D13_HEAD` are all set; the header gives the old values as an example. A rate over no merge is `n/a`. The 1000-run listing cap prints `window_cut=true` when the oldest run is newer than the start, and the rates it feeds print `n/a`.
3. *Workflow key (#4513).* Runs key on the file name in `path`. For a failed `ci.yml` run, its failing jobs' unit (`tests / x`, `governance / x`) fills `cfr_tests` and `cfr_governance`; before the cut-over `tests.yml` and `governance.yml` do. A new `cfr_ci` row carries the workflow itself. A failed run whose jobs were not read makes the unit rows `n/a`.
4. *Merge keying (#4515).* Only check runs in the check suite of the merge commit's own `ci.yml` push run count. Each merge is `failed` (a failing job, cancelled or not), `passed` (`gate` succeeded) or `unmeasured`. The rate is failed over failed plus passed; `cfr_merge_unmeasured` prints beside it. `cfr_keyings` and `cfr_by_name` take an optional `n_head`, so the pin in `tests/entities.py` (0.09 / 0.134 at n=67) holds unedited.
5. *Exclusions (#4514, #4516).* `cfr_keyings` drops on `bare(name)`. An entry whose name no merge in the window delivered prints `cfr_exclusions_unmatched` and exits 1. The artifact gains `diff_independent: {"nightly-status": {reason, citation}}`, separate from `excluded_jobs`, and the run prints `cfr_head_diff_dependent` beside the unchanged `cfr_head_keyed`. `_keying` keeps its ban for `excluded_jobs` and names the new key.
6. *Cost (#4517, D13-s3-05).* All sums use every attempt. Three rows print, never one total alone: `head` (merged head), `earlier_heads` (the pull request's other listed commits), `main` (push and `workflow_run` checks at the window's first-parent commits, over merges; scheduled and dispatched suites left out). `body_rounds` counts `pr-contract` runs that were not skipped. GOV gains `sweep-self`.
   *One source for the pin.* `tests/entities.py` gains, beside `_GOV_FILES`, `_GOV_CI_JOBS = ["sweep-self"]` and `_NOT_GOV_CI`, every other job of `.github/workflows/ci.yml`, `arch-score` included. It seeds `_GOV_FILE_JOBS` with the first and refuses a `ci.yml` job in neither list, in both, or a listed name `ci.yml` lacks. `_NOT_GOV_CI` holds the callers `pr-contract` and `budget-raise-gate`, whose own jobs are in GOV, so overlap with GOV is no error. `governance_jobs()` reads `_GOV_CI_JOBS` from that source text, as it reads `_GOV_FILES`, adds it to its pin and exits when the list is missing; it carries no job name of its own. GOV stays the other reader. Do not add `ci.yml` to `_GOV_FILES`: both readers take every job of a file listed there. The entry's label in `agreement.mjs` names the new list. Commits lost to a force-push are not listed; the header says so.
7. *Re-reviews (D13-s1-01).* `pr_patch(repo, base, head)` returns `None` for an empty patch. `measure` passes the first parent of the pull request's merge, looked up over all merges of `--tree` and not only the window's, or the tree tip when unmerged. Equal heads count as before; a `None` on either side counts as `unresolved`.

**p3**
1. *Orphans (D14-s1-82).* `topic_grammar.py` gains `owes_pr(topic)`, false for the return families `audit-` and `prepr-` under an optional round prefix, and `attempt_base(topic)`, which strips one `-r<N>`. A `topics` arm answers a whole list in one process. `bus.sh orphans` skips a topic that owes none, on its own summary count, and its merged-pull-request test also reads the base topic, still requiring the merge at or after the tip. `collect_orphaned_handoff` imports the same two functions. Unknown families stay reported.
2. *Ledger (D14-s1-83).* `flush_dispatch.landed(job)` reads the conclusion of the step `Report whether the slice reached main`; `r12_d14_gh_inputs.py` calls it in place of its copy. A job without that step answers `None`, printed as unknown.
3. *Names (D14-s1-84).* `MAIN_GRADED_CHECKS` reads the keys of `diff_independent` and matches on the last ` / ` segment. `PUSH_WORKFLOWS` stays.

```mermaid
sequenceDiagram
  participant G as governance.yml record
  participant F as friction_issues.mjs
  participant P as policy_lint.mjs --stats
  G->>F: --window now (schedule, dispatch)
  F-->>G: since = week-start commit
  G->>P: --stats --since
  P->>P: livePath keys, first-line verdicts, skipped and retried reads printed
  P-->>F: would-open lines (schedule, dispatch only)
  F->>F: exact title, else normalised legacy title
```

## 4. Alternatives rejected

- *Skip every unconfirmed `(#N)`:* an unread `/pulls/N` would then lose a real merge silently, the class being closed.
- *Count a verdict on any line:* `parseVerdict` reads line one, so `--stats` and the wave would disagree on 15 merges.
- *Claim bare role names for all 18:* reopens the seat-and-contract mix the index was built to avoid.
- *Lower `FRICTION_THRESHOLD` to 2:* moves 1 to 10 of 23 ids and files single repeats. *A trailing window on each stamp:* a closed issue with a new window string is refiled (`decide`), and stamps came 23 times in a week.
- *Add `nightly-status` to `excluded_jobs`:* hides a real red from the merge keying too.
- *Rate over merges with a concluded gate:* drops the 14 cancelled merges that did fail.
- *Keep `narrow` and give the fallback a second function:* two readers of one subject inside `policy_lint.mjs`, the class that registry refuses.
- *Derive the pin as `ci.yml` jobs less `_NOT_GOV_CI`:* `wave-script` restores the lists from the base but reads `ci.yml` at the head, so a pull request adding a job there reads `divergent=1` and cannot repair it. Measured with a planted job; the explicit list reads 0.
- *Key `landed` on `Record the killed sites on main`:* that step stays green on a refused push (judge).

## 5. Sibling sites

`git grep -nE "merged_prs\(|check_runs\(" -- tools/audit dev/audit/rounds/round4` (covered in p2.1; the seat tools' own `check_runs` are another function; `dev/audit/rounds/round10/D13/s3/d13_s3.py` also calls it and keeps the default). `git grep -nE "mergedPRsFromWindow\(|enumerateMerges\(|mergedPRs\(" -- tools`: the four modes of p1.1, the fixtures, and `agreement.mjs`. `git grep -n governance_cost -- tools tests`: two pins of GOV, both in p2.6. `git grep -n merge-base -- tools/audit/seat`: `review_strength.py:324` already uses the merge's first parent; the rest compare open heads. `git grep -n "mutation-ledger-push" -- dev/audit/harnesses tools tests`: two readers of `landed`, both in p3.2. `git grep -nE "seat-refused|Fix review: blocked" -- tools .claude`: `cloud_relay.sh` carries verdicts on to `push-verdict`, so the check there covers it; its fixtures need taught words. No D12 setup is touched: nothing here reaches `custom_components/`.

## 6. Evidence, by file

| fix | failing test first | control that must not move | mutation target |
|---|---|---|---|
| p1.1, p1.2 | `tools/policy/policy_lint.mjs` loop fixtures: a window with an `other-merge` commit; a getter failing once with 504 | `unread` still voids; a 404 is asked once; no failure gives `retries=0` | the cause branch; the 5xx test |
| p1.1, second reader | `python3 -I tools/policy/agreement_py.py --run` on the head's own files: with only the fallback changed, `divergent=2499`, REFUSED | base and full shape read `divergent=0`; a commit subject naming no pull request still answers null | the `narrow` drop; the fallback's resolver call |
| p1.1, failed enumeration | subprocess per mode with a stub `curl` failing `/commits/<sha>/pulls`: no per-PR read in `--sunset`, `RECORD: n/a` and rc 0, `--record-known-bad` rc 2 with the file unchanged | same window, map working: all four as on the base; a split table still gives `--record` rc 1 | each mode's `why` arm |
| p1.3, p1.4 | fixture review with the verdict on line 3; an `R12-X: y` title | verdict total unchanged; `fix:` titles unchanged | the lower-line scan; the group pattern |
| p1.5 | `bus.sh --self-test` and the `app_comment.sh` self-test refuse `zz-word` | every taught word, alias and `seat-refused` passes | the rc test in each poster |
| p1.6 | table over `git ls-files dev/governance/roles dev/governance/dimensions dev/governance/rules`: all spellings, value tracked | `README.md` stays ambiguous; `gate-scoping` keeps one key | the `BRIEF_FILE` test, `livePath` |
| p1.7 | `friction_issues.mjs --self-test`: throwaway repo, three releases in one week; ids once per release; `--sunset` after the weekly histogram says `served by` for the map | a run 5 h late gives the same start | the week arithmetic; the second cache name |
| p2.6, the pin | `agreement_py.py --run` on the head's own files: `sweep-self` in GOV alone, or in `_GOV_CI_JOBS` alone, `divergent=1`; `tests/entities.py` refuses a planted `ci.yml` job | both: `divergent=0`; a planted `ci.yml` job leaves this lane at 0; a missing list exits 1 | the list read in `governance_jobs()`; the partition check |
| p2 | new `--self-test` arms in `d11lib.py`, `dora_keys.py`, `governance_cost.py` over a stub `gh`, plus the changed-diff-after-merge arm in `flow_metrics.py` | `cfr_head_keyed` unmoved by p2.4; pinned 0.09 / 0.134; truly unchanged pair still counts | each filter, each `n/a` branch |
| p3 | `topic_grammar.py`, `bus.sh` and `r12_d14_gh_inputs.py` self-tests, routing red / push refused / green | owed handoff on the synthetic origin stays listed; refused push reads 10 | the family test, the step name, the segment split |

**The two `agreement_py.py --run` rows are the fixer's to run and quote in the body.** The `wave-script` job restores the readers from the base, so the pull request's own check stays green on either fault and main goes red after the merge. The run needs full history and tags.

The finder's harness runs at both ends for every row of section 2; the judges' controls are repeated. `dora_keys.py`, `governance_cost.py` and `r12_d14_gh_inputs.py` run in no CI step today: p2 and p3 register their self-tests in `instrument-self-tests` with `tools/ci/selftest_closures.json`, else the pins guard nothing. No golden and no claim file moves. New files are classified in `tests/closure.py`.

## 7. Friction issues and records (p3)

- #3313, #3314, #3369, #3637, #3706, #3922: run `--stats` over v11.0.0 to main after p1; close each with its count per 100 `merge` verdicts against the round-11 figure in `dev/programme/triage/r12-friction-status.md`. A key still at or over 3 pull requests in a week gets a record naming what the merged countermeasure misses, not a closure.
- #3656: a live watcher is not needed to get the 20 readings. A harness reads the last 20 dispatches' heads, first owed red and verdict time, and prints minutes an early return would have saved and wrong returns. `dev/programme/RULINGS.md` records the watcher as built; no code holds it. **Question for tvofi:** does a reading of past dispatches satisfy the 20-dispatch shadow? Until answered, #3656 stays open; the routing does not change here.
- #3961 and carry 0 need files only the orchestrator host holds: `carry-shadow.jsonl` and the train log with `green-at`. **The dispatch attaches both**; without them these two items are blocked, by name, in the fixer's return.
- #4792, #4793: theme the entries of v10.4.22 to main, one record each under `dev/audit/rca/`.
- `absorb-verify`, `carry-audit`, `features-freeze`: one record each, with the cause. The last two cannot recur as keys: `checkPrBody` now refuses an id that names no policy file. The first is a taught verdict class, so its record weighs the blocks it raised. `fixer-step-2`: recorded refusal, since p1.6 folds it into `fixer.md`, whose record is `dev/audit/rca/R11-FRICTION-FIXER-MD.md`. Evidence: `dev/audit/rca/r11-friction-families/`.

## 8. Serial position, closures and open points

- `dev/audit/harnesses/r10_rca_flush_dispatch.py` is shared with R12-GOV-scan-coverage; `policy_lint.mjs` and `governance.yml` with R12-GOV-selftest-policy; `bus.sh` with R12-GOV-selftest-seat. The second to merge re-measures.
- p2.5 lands before p3.3, which reads its key. p1 and p2 both edit `tools/policy/agreement.mjs`, different entries, in the stated order.
- **Open decisions.** tvofi: the #3656 question of section 7. Orchestrator: attach `carry-shadow.jsonl` and the train log with `green-at` to the p3 dispatch, or #3961 and carry 0 return blocked; correct the row's text on #3758.
- **#4762** closes at the last part. `tools/audit/classes/n_silent_zero.py` scans only `custom_components/heatpump_optimizer` and `tools/replay`, so its count says nothing about these members: the body cites a sweep of the p1 and p2 files with that enumerator's families.
- **#3758** does not follow from this group, against the row's text: its members are product and replay findings of round 11, none here (the reviewer confirmed it). It closes only if each is merged and the recorded 52 seams carry a reason; otherwise it goes back to the orchestrator.
- Text carry: p1.3, p1.6 and p2 change sentences in the tools' own headers; the fixer matches them against the row's text-finding list and names each hit.
