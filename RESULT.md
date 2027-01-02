INCOMPLETE
# R13-RECORDS-ONE-READER: trial before the design
Stood on main 33fe6194ce6a, plan/r13 c789cdac7bd3, roster 9a6fa3a5d829, design/r13-one-record-wip 769347bf79, handoff-wip/r13-gate-1b-4 4a46bc9b7c29; the counts go stale when the gate branch or the one-record design lands. Data: the GitHub answers finder D13-s1 recorded for v11.0.0..9b111749abb5, 223 first-parent commits and 214 merged pull requests, 17 of them carried (merged inside the batch merge of another one). I made no GitHub API call. "By reading" marks what I did not run.
## 1. The size does not fit
- Merges are touched by 149 functions in 56 files, runs by 338 in 67, verdicts by 193 in 43: a search by pattern outside self-tests, so an upper bound.
- Files with a pattern of their own: verdict line 23 (18 by search, 5 by reading), merge subject 8, set of run outcomes 14.
- Smallest change: one owner per fact, move only the readers the twelve findings name, and add a check that refuses a new private pattern, with the present ones on a list that may only shrink. proof_watch.py says agreement_py.py refuses a copy of its verdict pattern, yet 22 other files hold one of their own and nothing under tools/policy names parse_verdict.
- If the group must be cut, sections 4 and 5 come first: the verifier found no gate or threshold that reads the D13 figures.
## 2. The planned files and order do not fit
- The plan names batch_build.py, review_strength.py, round_metrics.py, app_comment.sh and ci_pause.py. The findings also sit in policy_lint.mjs (four), dora_keys.py, governance_cost.py, livehead_cancels.py, bugclasses.json, bus.sh, gate.py, tests/entities.py and web-fix-wave.js. None names round_metrics.py.
- "After R13-PLAN-one-date" shares no file with this group (its diff at 86a3118ce398).
- Missing: after R13-GATE-writer-reviewer. Its new tools/ci/seats.py reads verdicts, and its own merge pattern names 187 of the 214.
- Missing: an order with R13-POLICY-standin, R12-OWNER-BUG-CAUSE and R13-CHECKS-SAY-RED (policy_lint.mjs), with R13-DOCS-CHANGE-FIRST (bus.sh), and with part 2 of the one-record design, which moves the places verdicts lie in.
## 3. Merges
| reader | of 214 |
|---|---|
| lists by merged_at: size_durations.fetch_rest, d11lib.merged_prs (by reading) | 214 |
| stamp.parse_window, delivery_status.collect, fold_ledger.merged_prs, loop_ledger._pr_of, and the rule of enumerateMerges on the recorded answers | 197, no carried one |
| flow_metrics.merges, round_metrics.merge_rows, the patterns of review_strength and machinery_ratchet, record_row (enumerate_merges keeps only two-parent commits and so takes a squash merge for a direct push) | 187, also without the 10 squash merges |
- Owner: the merged_at list says whether, ancestry says where. My one-pass version of the walk in loop_ledger._history finds the landing commit of 17 of 17 carried ones. No reader names one too many.
- Without the API: pull request heads from one git ls-remote joined by ancestry, plus the squash subjects, name all 214 and two too many (#5029 and #5042, whose heads lie inside #5030 and #5048).
- Can go: stamp.pr_from_subject or delivery_status.subject_number (alike on all 3649 first-parent subjects of main); the number patterns of topic_grammar and review_strength (they miss 640), machinery_ratchet (636), fold_ledger and loop_ledger (4).
- In the records: carried #4896 is in no release note; carried #4909, #4910, #4912, #4914 and squashed #4798, #4800, #4803, #4813 have no delivery row (#4800 and #4813 only bring records).
## 4. Verdicts
- Ten texts to 18 readers gave 9 different sets of answers. All agree only on a clean "Fix review: merge SHA".
- "Fix review: blocked SHA" without a class is a block to 12 of them and nothing to proof_watch.parse_verdict, the natural owner. #4962 had two such in the window.
- "request_changes" is a block to none. RESULT.md on the probe/pre-t refs held 96 fix reviews at 01:26Z on 2 January: 58 merge, 13 blocked, 25 in words parse_verdict does not take (19 request_changes, 4 changes needed, 2 blocked without a class). No script under tools names RESULT.md.
- Owner: parse_verdict for the line, batch_build.VERDICT_REF for the places. Widen parse_verdict first: it is stricter than those 12, so moving them to it as it stands hides blocks. app_comment.sh takes the same three texts and can stay strict.
## 5. Posted once
- Cause, by reading: bus.sh remembers its posts in a file on one machine, and app_comment.sh, the only poster in the tree, never reads the thread. Trial on a throwaway copy with stubs, posts sent per rule for "already there":
| texts handed over | main | any earlier same text | newest has the same text | same first line |
|---|---|---|---|---|
| merge, same merge | 2 | 1 | 1 | 1 |
| merge, same line carried to the next head | 2 | 2 | 2 | 1 |
| merge, blocked, first merge again | 3 | 2 | 3 | 2 |
- Only "the newest verdict comment has the same whole text" is right in all three. The first-line rule of the finder harness loses a carried verdict; the "any" rule leaves the block as the newest word.
- In the window 16 pairs share their whole text, 7 to 135 seconds apart with no verdict between, so one read before the post should stop all 16. Two posters at the same moment would still both post. Not found: what posted the second time.
- Self-test of app_comment.sh: main passes 92 of 92. With the newest rule its gh stub must first answer the read of the thread, or every posting case fails; with a stub that answers an empty thread 92 pass and 0 fail.
## 6. Runs
- Ten outcomes to 19 readers gave 13 different sets of answers. A cancelled run is red to 8, unmeasured to 4, absent to 6, and has its own word in 1. By reading, gate.py calls it unread, prelude.py walks past it on main, and sweep.py lists it among the clean ones.
- Owner: merge_train.run_state with latest_runs, given a fourth word, cancelled. A merge decision takes it as not green; a rate leaves it out and prints how many. postmerge.py:254 and merge_train.py:3195 already write that word by hand. latest_by_name in dora_keys.py needs a time bound (issue 5498).
- Cause of a cancel, by reading: the annotation of the run names a timeout, a concurrency cancel or an account, so ci_pause and a person on the same account look alike. paused.json cannot be the source: resume_all removes the record and only a log line is left. The cause has to be written at the cancel, off the host of the train.
- Can go: review_packet.RED, the GREEN sets of ci_rerun.py and ruleset_cutover.py, and the same three words in record_row.not_green.
## 7. First failing tests
1. app_comment.sh: the three sequences of section 5 send 1, 2 and 3 posts.
2. parse_verdict: a block without a class is a block whose class is unread.
3. enumerateMerges and record_row: a batch merge that landed two pull requests gives two rows.
4. governance_cost: a merge off the first-parent line is booked on its landing commit and the main row prints (issue 5380).
5. dora_keys: a cancelled run is unmeasured in every main-side rate and its number printed; a run started after the merge is not read.
6. review_strength and policy_lint --stats: a block that stands only on a probe ref is counted; a taught class neither list judges fails the self-test.
7. livehead_cancels: a cancel by ci_pause is outside the class, also after the resume.
## 8. Traps and questions
- Ask the owner before building issue 5379: tests/entities.py asserts that closures is not in GOV, gate.py cites an owner ruling that it grades the process.
- The review_strength self-test pins its class list to a study record; the taught class code-defect is missing (issue 5465).
- Settle with the one-record design who keeps the list of places a verdict lies in, RESULT.md included, and whether reviewers are taught "blocked" or the reader takes "request_changes".
- Issue 5483 is in the roster entry, not in the plan list, and I found no text for it: open and unbuilt.
Left: what posted twice; where ci_pause writes the cause; a trial of the three owners in place (parse_verdict widened before its 12 looser readers move, one row per landed pull request in enumerateMerges and record_row, the fourth word in run_state). The scripts are in the job folder, not on this ref.
