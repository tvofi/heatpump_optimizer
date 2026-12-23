# Judge, round 12: the late D11 and D13 findings

24 findings: 5 verified, 3 weakened, 15 duplicates of open issues, 1 refuted, 0 void, 0 unreproduced. The claimed numbers reproduced, and every harness moved in the stated direction under its own perturbation. D11-s3-01 was re-run on a sample.

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`, main `d92805c868dc0cd558f0b95c643a9781fc9f41a7`.

## Survivors: the eight register rows

| id | ruling | severity | class | my number and its perturbation | goes to |
|---|---|---|---|---|---|
| D11-s3-01 | verified | medium | I1 | 477 of 1067 refusals as recorded; 40 of 40 re-run sites agree; one arm added: 10 -> 9 | R12-GOV-selftest-seat |
| D11-s3-03 | verified | medium | I1 | 4 of 4 controls blind to `-e` dropped in the untraced branch; 2 with an arm added | R12-GOV-selftest-seat |
| D13-s1-01 | verified | medium | N-silent-zero | 158 -> 18 | R12-GOV-metrics |
| D13-s1-04 | verified | low | I5 | 85 -> 84 | R12-GOV-policy-dedup |
| D13-s2-04 | verified | low | N-vocabulary-drift | 16 -> 0 | R12-GOV-metrics |
| D13-s2-01 | weakened | low (was medium) | N-gate-yield | 20 -> 0; 10 without its largest day | R12-DESIGN-REVIEW-READINESS |
| D13-s3-01 | weakened | low (was medium) | N-silent-zero | 0 -> 128 | R12-GOV-metrics |
| D13-s3-05 | weakened | medium, claim narrowed | N-structure-blind | 0.184 -> 0.494; 0.386 at the merged head | R12-GOV-metrics |

The groups are named from the draft roster on plan/r12. It does not yet list these owner files in any group: flow_metrics.py, head_ready.py, d11lib.py, selftest_step.sh, selftest_scope.py.

## Duplicates of open issues

| id | issue | what it adds to the issue |
|---|---|---|
| D11-s2-01 | #4645 | 77 of 618 over the longer window; 54 with no recorded reason (verifier) |
| D11-s2-02 | #4596 | 143 of 618; 108 when the whole comment is read (verifier) |
| D11-s2-03 | #4610 | still 0 of 5 release ZIPs attested |
| D11-s2-04 | #4599, #4602 | nothing new; one of its three divergences is real |
| D11-s2-05 | #4606 | four more keys: absorb-verify, carry-audit, fixer-step-2, features-freeze |
| D11-s2-06 | #4603 | the `raise` entry holds a clause that no policy file states (verifier) |
| D11-s2-07 | #4602, #4607 | decisions 0005 and 0006; seven CODEOWNERS patterns that match nothing |
| D11-s3-02 | #4630 | remerge_main_selftest.py; selftest_wiring.py stays green over all five files |
| D13-s1-02 | #4509 | 23 pulls, among them all 15 of the issue |
| D13-s1-03 | #4510 | the class that mixes lanes is `ci` (verifier) |
| D13-s2-02 | #4511 | 72 of 421 |
| D13-s2-03 | #4512 | four dimension briefs resolve bare too (verifier) |
| D13-s3-02 | #4515 (b) | 302 of 497 |
| D13-s3-03 | #4516, #4514 | 0.797 -> 0.223; `record` clears 0 of 497 |
| D13-s3-04 | #4515 (a) | 24 of 497 |

The duplicate match was run for #4509, #4510, #4606 and #4630. For the others it rests on reading: same metric, same seam, same form of perturbation.

## Refuted

D13-s3-06. The share does move, 0.230 -> 0.249, but by construction. arch-score is a job that `gate` needs and it grades code structure, so its seconds are gate cost. The judge of #4517 did not uphold the same half. This goes against the verifier's vote.

## Policy

D13-s1-04 needs policy text, so the owner approves it. No other survivor needs a policy change.

## Limits

- The 1067 refusal sites of D11-s3-01 were sampled, not repeated. 477 is an upper bound, because a site that cannot be reached, or that another test covers, still counts.
- What is marked as the verifier's in JUDGE.json was read, not measured again.
- `policy_lint --stats` prints no histogram for this window (#4507). D11-s2-05 was judged by running the production statsHistogram over a fresh capture (`harness/offstats.mjs`).
- The finder trees differ from the baseline outside the round directory. I re-ran the harnesses in trees at the baseline and got the same claimed numbers.

`REGISTER-ROWS.json` holds the rows for plan/r12. `runs/` holds the output of my runs: `b_` is a tree at the baseline, `m_` a tree at main.
