# verify-D13: ten votes

Counts and GitHub-reported durations only; nothing was timed on this box. Harnesses: `v_s1.py` (with `pulls_created.py`), `v_s2.py`, `v_s2_02.py`, `v_s3.py`; each header says how to run it.

Two pairs for the judge: D13-s1-01 with D13-s2-01 (verdicts held on refs), and D13-s1-02 with D13-s3-03 (pull requests landed by a batch).

## D13-s1-01: verify, medium

- Number: 0.852 posted against 0.698 joined; 27 of 162 merges flip; 55 unposted blocks against 30 posted
- Metric: merged PRs whose earliest verdict is `merge`, over posted verdicts alone and over posted plus blocked/merge ref verdicts at heads that no posted verdict line of the PR names
- Method: V1: measure.mjs and all five perturbations, offline. V2: v_s1.py, own regex and join over window.json as data, with the PR's created_at read from the API.
- Reproduced: 0.852 posted, 113/162=0.698 joined, 27 flipped, 55 hidden, 30 posted (exact); thread_factor 1.06, load1 1.84
- Independent: 113/162=0.698, 27 flipped, 55 unposted blocks; share of merges never blocked 137/162 posted against 109/162=0.673 joined
- Reachable: yes: the instrument and the relay refs are live; not Home Assistant code
- Class: P2 (one fact read at divergent sets of homes); I4 is the next nearest
- Seam rule enumerates: partly: --list names the flipped PRs, which are instances; it does not enumerate the ref homes or topic-named refs, as the finding itself says
- Attacks:
  - Perturbations: publish-blocks moved hidden blocks 55 to 0 and flips 27 to 0; hide-ref-block 55 to 54 and 113 to 114. Both in the stated direction.
  - Blocks from before the PR existed? No: with created_at from the API all 55 were committed after the PR opened (22 on probe/rev, 33 on probe/pre); the strict reading is still 27 flips.
  - Leave-one-day-out over 11 merge days: the yield gap is 0.154, range 0.122 to 0.169; no day carries it.
  - Definition attack: D13.md defines a verdict as a comment or a review, so --stats computes what it says, over posted verdicts. 'True' yield is therefore a wider definition, and the printed line does not say refs are left out.
  - Overlap: D13-s2-01 is the same fault seen by head instead of by PR; the two populations intersect on PR-numbered probe/pre refs.
  - Consequence: No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.

## D13-s1-02: weaken, low

- Number: 17 of 214 merged PRs have no row; first-verdict yield moves 0.852 to 0.855; non-exempt merges without a verdict 12 to 18
- Metric: PRs merged into main between the window's bounding commits (API list) whose number no first-parent commit's /pulls row names
- Method: V1: measure.mjs, merge_set.py (network) and the enumerate-carried perturbation. V2: v_s1.py section 02, splitting the 17 by merge commit, subject and posted verdict.
- Reproduced: 17 carried of 214; perturbed 16; only_api=17, only_window=1 (exact)
- Independent: 17 carried, 8 off first-parent and 9 on a carrier's commit; 6 without a verdict; yield 148/173=0.855 with them
- Reachable: yes: every batch merge produces it; not Home Assistant code
- Class: N-silent-zero (a set never enumerated reads as a clean zero)
- Seam rule enumerates: yes: merge_set.py lists all 17 and the one boundary case
- Attacks:
  - Reproduced exactly: 17, and only_window is #5048 alone. Perturbation: carried 17 to 16, merges 197 to 198.
  - None of the 17 is named by any /pulls row or any commit subject, so the gap line really is silent about them.
  - Definition attack: D13.md defines the population by first-parent merge commits. 8 of the 17 have a merge commit off that line and are outside it by definition; 9 share a first-parent commit with their carrier, which the one-row-per-commit map drops.
  - Severity: the yield moves by 0.003 when they are added. What is really hidden is coverage (6 more merges without a verdict) and #4809, carried with `blocked` as its newest posted verdict. The metric is still computed, so this is below the brief's `medium`.
  - Related: D13-s3-03 is the same batch-landing cause in another instrument (its 8 are the 8 off-line merges here).
  - No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.

## D13-s1-03: verify, low

- Number: 16 second copies among 236 posted verdicts; one-round yield 100/162=0.617 against 116/162=0.716
- Metric: consecutive posted verdicts of one PR with the same verdict, head, first line and text digest
- Method: V1: measure.mjs and drop-double-post. V2: v_s1.py section 03, adding the seconds between copies and their nonces.
- Reproduced: 16 double posts; 100/162 to 116/162 (exact)
- Independent: 16 pairs (14 with an equal nonce); 100 to 116 of 162
- Reachable: yes: visible on merged PRs; not Home Assistant code
- Class: new; nearest N-record-before-send (dedup state kept apart from what was sent)
- Seam rule enumerates: no: the rule prints the count, not the sites; the posting callers are not enumerated
- Attacks:
  - Perturbation: 16 to 15, one-round 100 to 101, as stated.
  - Separate reviews with like text? No: 14 of 16 pairs carry the same bus nonce; the gaps are 7 to 135 s, 13 of them under 25 s. The 5 other same-head pairs differ in text, 4 of them 227 s to 3.4 h apart; they stay rounds.
  - Spread: 13 of 16 merged on 2026-12-29 and 12-30, so a recent posting path, not a steady rate.
  - Mechanism: app_comment.sh never lists existing comments (read in the tree). bus.sh does refuse a repeat, but by a local file of what that box posted, so a second box or path passes it. Which second path ran is not shown by either of us.
  - No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.

## D13-s2-01: verify, medium

- Number: 161 blocked (head, class) rounds on probe/pre-*, 129 landed; 0 read by either instrument
- Metric: distinct heads named `blocked` on the first line of a top-level verdict/result/draft file of a probe/pre-* commit in the window, that no merged PR's comment or review and no review/* commit names as blocked
- Method: V1: fetch_window.mjs then pre_verdicts.py --fetch, with the built-in perturbation. V2: v_s2.py, which reads the refs with plain git and counts heads instead of (head, class) pairs.
- Reproduced: 161 blocked, 161 unseen, 129 landed, 115 after the last counted block, 82 untaught words, perturbed 160 (exact); thread_factor 1.000, load1 4.50
- Independent: 174 unseen heads, of which 133 landed; 132 unseen without the top day
- Reachable: yes: batch_build.py's VERDICT_REF reads probe/pre-*, so the merge route accepts what the two counters do not read; not Home Assistant code
- Class: P2 (guard at one seam, missing at its sibling), as the finder guessed
- Seam rule enumerates: partly: it lists 909 probe/pre refs but leaves out probe/rev-*, where 22 more hidden blocks sit (D13-s1-01)
- Attacks:
  - Perturbation: one verdict republished on review/1 moved 161 to 160.
  - Mine counts 174 heads, 133 landed: 159 outside RESULT.md plus the 15 in RESULT.md the finding reports apart. The remaining gap of 2 to 161 fits the unit, since one head blocked under two classes is two rounds there and one here; I did not trace the two.
  - Posted under a later line of a comment? I accept any line of any comment, not only the first: still none.
  - Leave out the top day: 132 of 174 remain. Not one day's artefact.
  - Null: the last posted block in the snapshot is from 2026-12-24 and no blocked comment follows it, while the merge verdicts go on to 12-31 (112 posted after it), so the zero is the channel, not calm.
  - Are they rounds of merged work? 41 of 174 heads are not ancestors of the baseline (rebuilt or dropped), so 'rounds paid per merge' must use the landed 133, and only 45 of 174 sit on a PR-numbered ref: the other 129 cannot be joined to a PR by name.
  - Overlap with D13-s1-01: same fault; the judge should join them.
  - Consequence: No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.

## D13-s2-02: verify, low

- Number: 13 of 23 bus blocks real; 14 with code-defect; one code-defect verdict in 1159 blocks of all time
- Metric: blocked review/* verdicts in the window that review_strength.load marks real, with and without `code-defect` in the set
- Method: V1: pre_verdicts.py's second metric. V2: v_s2_02.py, by word over the window, over all time and over the guardrail's last 20 and 30.
- Reproduced: bus_blocked 23, bus_real 13, with code-defect 14 (exact)
- Independent: 13 and 14 of 23; 1 of 1159 over all time; guardrail last 30: 15 and 16
- Reachable: yes, for one verdict so far; not Home Assistant code
- Class: N-vocabulary-drift
- Seam rule enumerates: yes: the rule prints the 25 taught words left as bookkeeping, code-defect among them; it does not say which are left so on purpose
- Attacks:
  - Perturbation: 13 to 14, as stated.
  - Size: exactly one verdict (#4834, 2026-12-22) is affected out of 1159. The guardrail's all arm (last 30) reads 15 or 16 against a trip at 4 or fewer, so no decision moves.
  - 'In silence' does not hold: the header prints `taught bookkeeping`, which lists code-defect, and the docstring names that row as the place a new word waits until judged.
  - The self-test pins REAL_CATCH word for word to the study record, so the omission is a pending judgement behind a pin, and extending the list needs the record changed too.
  - Still a fault: the word the posters now demand for a defect in the code reads as bookkeeping while the refused words `defect` and `regression` read as real.

## D13-s3-01: weaken, low

- Number: governance share 0.172 against 0.339 with the two machinery jobs
- Metric: seconds of executions named in a list over all seconds, each PR commit's executions paid once over the window, plus push executions at first-parent main commits
- Method: V1: findings.py gov on a fresh fetch (8301 readings, 0 failures), identical to the recorded output. V2: v_s3.py section 01, lists parsed as text and own enumeration of commits.
- Reproduced: 0.172 to 0.339; 16924 to 33448 s/merge (exact)
- Independent: 0.165 to 0.334
- Reachable: yes: both jobs run on every PR; not Home Assistant code
- Class: I4 (two definitions of one concept disagree); the finder's N-vocabulary-drift is next
- Seam rule enumerates: yes: run by me from the two lists' text, it gives arch-instrument and closures; the reverse difference has 5 non-required jobs
- Attacks:
  - Perturbation: adding the two ids moves 0.172 to 0.339; the 5 shared ids move nothing.
  - Split: closures alone is 0.129 and arch-instrument 0.040 of all seconds, so the halving is mostly `closures`.
  - Design attack: tests/entities.py asserts as a null control that `closures` is NOT in GOV ('the code gate's own jobs are not governance'). Leaving it out is a tested decision, not an omission; only arch-instrument is unsorted, and that moves the share by 0.04.
  - The disagreement stands all the same: gate.py's MACHINERY_JOBS cites an owner ruling that closures grades the process. Each list computes its own stated metric, so this is two definitions of one word, not an instrument unable to compute its metric.
  - Holds since 2026-12-24 too: 0.192 against 0.389.
  - No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.

## D13-s3-02: verify, medium

- Number: cfr_ci 0.064 over all heads against 26/83=0.313 over concluded; cfr_merge_keyed 0.574 against 0.352
- Metric: main heads whose latest ci.yml push run concluded failure, over all heads and over heads whose run concluded success or failure
- Method: V1: findings.py cancelled, identical to the recorded output. V2: v_s3.py section 02, from the run listings joined to the check runs by suite.
- Reproduced: 322 of 405 cancelled; 0.064/0.313; 0.574/0.352 (exact)
- Independent: 26/405=0.064, 26/83=0.313, 77/134=0.575, floor 0.190
- Reachable: yes: supersession cancels main runs daily; not Home Assistant code
- Class: N-silent-zero (nearest: an unmeasured member counted as a clean one)
- Seam rule enumerates: yes by reading, as it is prose and not a command: the rate() calls at dora_keys.py:200-203 and 390-393 are the ones it names, and the head-keyed ones are rightly left out
- Attacks:
  - Perturbation moves both rates as stated, in opposite directions.
  - 322 of 405 main heads were cancelled: cancellation is the normal case, above half of the day's heads on 18 of 20 days, so this is not an edge.
  - My cross-table: 51 cancelled runs already held a red job and 271 did not. Counted as the merge keying does, by any red job, that gives 77/134=0.575, beside 0.313 over concluded runs: the asymmetric rule alone carries the difference.
  - A red job in a cancelled run is a genuine red, so 0.352 is not 'the' truth either: counting every red seen over all heads gives a floor of 0.190, and the cancelled runs may hide more. What is proved is that the two printed rates are not comparable and that one is far too low.
  - Disclosure attack: the docstring states the rule (#4515) and cfr_merge_unmeasured is printed, but cfr_ci prints no cancelled count.
  - No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.

## D13-s3-03: verify, medium

- Number: 8 of 356 merges void the main row; credited to their landing commit it prints
- Metric: merged PRs into main whose merge commit is an ancestor of the baseline and not one of its first-parent commits
- Method: V1: findings.py mainrow, identical; null control m5_cost.py over 2026-12-12..19. V2: v_s3.py section 03, own ancestry test and own main-row sum.
- Reproduced: 8 merges; n/a to 4554/11580/0.282 (exact)
- Independent: the same 8 numbers, 8 of 8 ancestors; own row 3749/11369/0.248
- Reachable: yes: every batch that merges a member's head; not Home Assistant code
- Class: I4 (first-parent membership and ancestry used as one definition of 'on main')
- Seam rule enumerates: yes: run by me, it returns exactly the 8
- Attacks:
  - Perturbation: n/a to 4554 governance and 11580 gate s/merge, as stated. Null week: 5148, 14625, 0.26, equal to the recorded values.
  - Could a fetch clear it, as the message advises? No: all 8 commits are already ancestors of the fetched main, so the advice is wrong.
  - One such merge is enough, and 7 of the 8 fell in the window's second week and 1 in its third, so a batch-landing period voids the row regularly.
  - My own row reads 3749 and 11369 s/merge, share 0.248, because I count push-event suites only; the finder's 4554 takes other events at the commit in. The row's existence, not its level, is the finding.
  - It fails closed with n/a and a message, so it misleads nobody about a value; it is still an instrument that cannot compute its own metric, the brief's `medium`.
  - Same cause as D13-s1-02, other instrument.

## D13-s3-04: weaken, low

- Number: 0.410 of mutation-pins seconds cancelled, 0.244 of PR CI seconds; 0.254 and 0.150 without five PRs
- Metric: seconds of cancelled mutation-pins executions over all its seconds, over every commit the window's PRs list
- Method: V1: findings.py pins, identical. V2: v_s3.py section 04, own commit enumeration, per-job table and a top-five drop.
- Reproduced: 0.41 cancelled, 0.244 share, 20175 s/merge, control 0.133 (exact)
- Independent: 0.410, 0.244, 20175 s/merge, control 0.133; top five dropped 0.254 and 0.150
- Reachable: yes: runs on a PR whose `mutation` job is red; not Home Assistant code
- Class: new; nearest N-gate-yield (cost of a gate against its catch)
- Seam rule enumerates: no: by its own threshold (above 0.133) it also returns coverage 0.197, instrument-self-tests 0.177 and closures 0.142
- Attacks:
  - Perturbation: dropping the largest PR moves 0.41 to 0.368, as stated. Control: 0.133 for every other job.
  - Concentration: five PRs of the 133 that ran the job hold 0.478 of its seconds. Without them it is 0.150 of PR seconds and 0.254 cancelled: still about twice the control, but not the headline.
  - Newest part of the window (merged since 2026-12-24): 0.325 cancelled over 58 PRs, so it persists at a lower rate.
  - Does the cost exceed what it catches? Not shown: a cancelled shard served a head that had been replaced, and 141 of 389 measured heads ran with no shard cancelled. The cancelled seconds are 0.10 of PR CI seconds.
  - The workflow already limits it: a comment there cites an owner decision of four shards at once. This is a cost trade-off, as the finder's own `hygiene` class says; neither of the brief's medium or high tests is met.

## D13-s3-05: verify, low

- Number: 81 of 356 merges change their red set when the read stops at mergedAt; red gate 53 against 86
- Metric: merges whose set of check names latest-red at the merged head differs with and without a started_at <= merged_at cut
- Method: V1: findings.py late, identical. V2: v_s3.py section 05, from the all-attempts listings, naming what moves.
- Reproduced: 81 moved, 53 to 86, control 1 (exact)
- Independent: 81/356, 53 to 86; 69 by `gate`
- Reachable: yes: a label, body edit or gate sweep after a merge re-runs gate; not Home Assistant code
- Class: N-provisional-gate-red-read-final
- Seam rule enumerates: yes: latest_by_name has two callers; at_head (dora_keys.py:424) is the head-keyed one, and :417 reads the merge commit, which has no merge instant to bound
- Attacks:
  - Perturbation: red gates 53 to 86; the finder's control (all attempts, no cut) moves 1 merge.
  - What moves: `gate` at 69 merges; 23 merges move in some other name too (coverage-ratchet and nightly-status 7 each), so it is more than gate re-settling.
  - Did those PRs merge on a red gate? 10 of the 81 had an earlier green gate at the same head before merging, so part of the 86 is itself a provisional red; the cut is the right bound, but 86 is not 'merged red'.
  - Leave-one-day-out from the finder's cells: 0.205 without the top day against 0.228.
  - The figure drifts with every later run, so a closed window cannot be re-measured exactly; today it still gave the recorded 81.
  - No gate, threshold or scorecard reads this figure (the consumer search found self-tests and the D13 brief only); the house never meets it, a developer reading the report does.
