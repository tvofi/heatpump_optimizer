# Verification of D11 round 12, seats s2 and s3

Baseline 3b7bae2f98, main e24da1b7f0. The s3 harnesses ran at main 733cc7fc7f. No two of the ten are duplicates.

| id | vote | severity | my number | kind | owner | at main | policy change |
|---|---|---|---|---|---|---|---|
| D11-s2-01 | weaken | high | 77 of 618 merges without a green `gate`; 23 carry a recorded reason, 54 none | gate | `tools/audit/seat/postmerge.py` | yes: postmerge.py gained a check of NON-required reds only (12a5353..8d3c9d5); no change at main reads a merge without a green `gate`. Live: 5 of the 29 merges after the baseline have no green `gate` at the head (#4811, #4834, #4839, #4847, #4860) | yes: orchestrator.md section 11 must name the bypass and its record line |
| D11-s2-02 | weaken | medium | 108 of 618; 23 of them outside record, absorb and dependabot pulls (14 production); 12 with no merge verdict of any kind (6 production) | gate | `tools/audit/seat/merge_pr.sh` | yes: no change to pr-contract.yml or merge_pr.sh since the baseline; live, 5 of the 29 merges after the baseline have no merge verdict comment naming the head: 2 record, 2 absorb and #4817 | yes: a sentence stating the exempt classes |
| D11-s2-03 | verify | medium | 0 of 5 release ZIPs attested, 5 of 5 tree tars attested by my own lookup | production | `.github/workflows/release.yml` | yes: release.yml unchanged since the baseline | no |
| D11-s2-04 | weaken | low | 1 of 3 | process | `.claude/skills/steward/SKILL.md` | yes: every cited statement is unchanged at main | yes: steward SKILL.md S8, orchestrator.md section 11 |
| D11-s2-05 | verify | low | 7 of 7 keys at 3 or more pulls (8, 7, 5, 5, 5, 4, 4) with no root-cause record | process | `tools/policy/policy_lint.mjs` | yes: no document names any of the seven at main; friction in the window after the baseline was not counted | no |
| D11-s2-06 | verify | low | 88 to 103 entries, 26,389 to 32,017 bytes; 5 of the 6 entries can go whole, 1 only in part | process | `dev/programme/RULINGS.md` | yes: 103 entries and 32,017 bytes at main | no: RULINGS.md is not policy; graduating the residual clause would be |
| D11-s2-07 | verify | low | 2 records whose status fields disagree (0005, 0006), 0018 stale rather than contradictory; 7 of 86 owner patterns dead; 3 handover statements false; 35 of 99 distinct cited paths not in the tree | process | `dev/governance/decisions/` | yes: same numbers at main (0018 was edited, its status line was not) | yes: 0005, 0006 and 0018 status lines |
| D11-s3-01 | verify | medium | 26 of 58 sampled refusals (45%, 95% interval 32 to 58%) survive; the finder has 477 of 1067 (45%) | gate | `tools/audit/seat/ (109 tools; merge_pr.sh, handoff_push.sh, body_push.sh and tools/pr/push.sh first)` | yes: ci_priority.py still 10 of 13 at main; 402 of the 477 sit in files unchanged since the baseline, 16 of the tools changed | no |
| D11-s3-02 | verify | medium | 5 control files nothing runs; 9 CI-run controls blind to a swallowed push failure, 1 unrun control red | gate | `tools/audit/seat/selftest_wiring.py` | yes: same 5 files and the same green wiring check at main | no |
| D11-s3-03 | verify | medium | 0 controls red with -e dropped from the untraced branch; 2 red with the same edit in the traced branch | gate | `tools/ci/selftest_scope.py` | yes: identical result at main | no |

## D11-s2-01: weaken, high

Metric: merged pulls whose merge commit is on main's first-parent line and whose head has no successful check-run or commit status named `gate`, from any app, completed before merged_at.

Method: own_merges.py (own fetch, from the pull list, not the commit map); recorded_reason.py; ciproxy_cover.py.

- finder harness re-run: 77 of 618, 60 red, 42 production, 67 unrecorded; --grant 10 gives 67; null `prelude` 3: reproduced
- population: my harness prints 78 of 619: it also lists #3529, an outside pull adopted and merged as #3717 under the same merge commit. Dropped here, so the two populations are equal
- commit statuses and other apps counted as green: no change: 77
- reason under-counted: yes: the finder's pattern finds 10 of 77; 17 of the 77 name a passing `ciproxy/<PR>-<sha>` stand-in run at the merged head and 6 more an admin bypass, allow-red or CI starvation, so 54 are without a reason, not 67. Null: the same rule over the 541 green merges matches 37
- stand-in run confirmed from its ref: not possible: 47 ciproxy refs remain, none for these 77 pulls; the comment's word is the only record
- red is real: 60 last concluded failure and 17 had no concluded run; some failures are the early `still being judged` refusal, quoted on #4218 and #4224, so `red` is not `the code failed`
- severity: critical needs a merge that got past the control; these were made by an account that may bypass, and RULINGS.md line 42 permits the toggle if logged. What fails is `log it`: high, an obligation called enforced that nothing enforces

## D11-s2-02: weaken, medium

Metric: merged pulls with neither a non-author `Fix review: merge` naming the merged head, anywhere in a comment or review, nor an earlier such verdict plus an approval at the head.

Method: own_merges.py, verdict_classes.py (class from the merge's own diff).

- finder harness re-run: 143 of 618, 35 production; perturbed verdict count 407 to 402: reproduced
- definition: the finder reads only line 1 of a comment by the tree's grammar; reading the whole text gives 108, not 143 (the harness prints 109 with #3529, see D11-s2-01). Not comparable as counts, same phenomenon
- class split: 83 of the 108 are record (49) or absorb (34) pulls, 2 dependabot
- `no rule exempts them`: partly wrong: fix-review.md gives the absorb pull its own one-command verdict, and merge_train.py --bot-prs admits the record pull with no review verdict, behind record_row.py's own check. The record exemption lives in the instrument, not in a rule
- the rest are unreviewed: not shown: #4251, #4258, #4260 and #4268 cite a merge verdict on a probe ref in a comment that is outside the grammar
- severity: bounded: approval is present on all but 10 pulls and 23 ordinary merges are affected

## D11-s2-03: verify, medium

Metric: releases among the last 5 whose heatpump_optimizer.zip sha256 has a GitHub attestation.

Method: live_reads.py: the digest GitHub publishes on each ZIP asset, looked up as an attestation subject; finder harness re-run; release.yml and hacs.json read at both refs.

- perturbation: --subject zip-of-tree: 5 of 5, as stated
- is the ZIP what users install: yes: hacs.json has zip_release true and filename heatpump_optimizer.zip
- is there any other signature: 0 of 5 releases carry a signature asset
- still at main: release.yml is byte-identical at origin/main: the one attest step has the tree tar's digest as its only subject
- independent number: v11.0.1 to v11.0.5: ZIP 0 of 5, tar 5 of 5, and each tar attestation names only the source tree; an all-zero digest has none

## D11-s2-04: weaken, low

Metric: mandates whose statements, read with their surrounding paragraph, tell a seat to do different things.

Method: rule_context.py prints each statement with its paragraph at both refs; judged by reading.

- finder harness re-run: 6 stated twice, 3 divergent; --point red-check gives 2: reproduced. But the `divergent` label is a literal the author typed per group, so the harness counts presence, not divergence
- red checks: divergent: defect-root-cause.md and fix-review.md make an unanswered owed red a Note resolved at merge; steward SKILL.md S8 calls it a blocked verdict; orchestrator.md says any red, the rule says only a required one
- ruleset name: not a mandate to a seat: 0007 is a dated record of what landed; both require the same owner review
- delivery row: not divergent: 0015's sentence explains why triage has its own directory, and delivery-status-tracking.md itself says the nightly beat still writes a row per merge
- live ruleset names: main-protect-checks carries the code-owner rule and main-protect does not, so CLAUDE.md is right and 0007 is out of date

## D11-s2-05: verify, low

Metric: distinct merged pulls whose `## Friction` section has an entry with exactly that id, or whose blocked verdict has that class; record = a document, not a data table.

Method: friction_recount.py over the raw bodies and comments.

- finder harness re-run: not re-run to a value: policy_lint --stats could not read the pulls (HTTP error or rate limit) and prints no histogram, so its 33 and 26 are unreproduced here; a further run would cost thousands of API calls and was not made; the seven counts are confirmed from the raw records
- counts: mine equal the finder's for six keys; features-freeze is 4 with its one blocked verdict against 3
- record exists under dev/audit/rca: only as raw data in r11-friction-families/*.txt and *.tsv, a directory with no conclusion
- rule: ruling card L8 asks for friction causes by family at round end, not per key; none of the seven is in a declared family, so L8 does not cover them either

## D11-s2-06: verify, low

Metric: entries above `## Superseded`; of the finder's six, those with no clause left that no policy file states.

Method: rulings_and_records.py, and reading the six entries in full.

- finder harness re-run: 103 and 6; --drop freeze gives 5: reproduced. The six pairs are typed by the author, only their presence is computed
- residual clause: the `raise` entry also says a seat's denial is never laundered through the mandate; no policy file says so, and dropping the entry would lose it
- the file already points: the raise, freeze, re-read and advisory entries name the policy file that owns the rule, so the duplication is known and was left

## D11-s2-07: verify, low

Metric: status word in front matter against body, or accepted with a non-empty superseded-by; owner patterns no tracked file matches under git's own exclude matcher; distinct backticked paths in decisions absent from the tree.

Method: owners_dead.py, rulings_and_records.py.

- finder harness re-run: 3, 51 of 140, 7 of 86, 1 unowned; --fix-status gives 1: reproduced, in a git tree (it needs one, the header does not say so)
- 0018: reads `proposed ...; in force from the owner's approving review of the pull request that lands it`: conditional, true and landed. Stale wording, not a contradiction, so 2 and not 3
- dead paths: the finder counts citations, I count distinct paths; 28 of my 35 were tracked once and moved, 7 never existed under that name. A dated decision may cite the path of its day
- owner patterns: same seven by an independent matcher; null pattern /README.md matches, /no/such does not

## D11-s3-01: verify, medium

Metric: refusing statements whose emptied form leaves the tool's own --self-test at exit 0, over a seeded sample of 60 of the finder's 1067 sites.

Method: refusal_sample.py (seed 12): my own edit, an exit falls through instead of exiting 0; every edited file must parse; one clone per worker, no network.

- site-by-site agreement: 58 of 58: 26 survive and 32 go red in both; 1 site my edit could not express, 1 tool's control timed out unedited. No survivor is an edited file that fails to parse
- finder harness re-run: ci_priority.py alone: 10 of 13; with an arm for check_setting([]) 9: reproduced. The full 1067 were not re-run (hours); the sample stands for them
- dead or equivalent sites: the harness has no reachability test, so 477 is an upper bound. One headline example is backed by a second guard: merge_pr.sh:519 can be emptied, but line 560 merges with --match-head-commit, so GitHub refuses a moved head
- other controls: only the tool's own self-test is asked; a refusal another test covers still counts

## D11-s3-02: verify, medium

Metric: controls by file name under tools/ whose basename or module no tracked workflow, script or module calls; and controls naming remerge_main.sh that exit 0 when its refused-push exit is made 0.

Method: uncalled_controls.py, remerge_push_blind.py.

- finder harness re-run: 5 unseen of 26; stale plants 20 of 276 in the unwired, 0 of 195 in the wired: reproduced
- my count: 4 by basename search; the fifth, remerge_main_selftest.py, appears elsewhere only in two allow-list strings and no call, so 5
- the check is alive: selftest_wiring.py --check passes the tree (exit 0) and refuses it when a wired --self-test line is removed (exit 1)
- consequence: with the refused-push exit made 0, remerge_main_selftest.py goes red and ci_pause, ci_rerun, merge_train, tmp_paths, toolchain, train, policy_lint, app_approve and app_push stay green; bus.sh and pr_args.sh timed out edited and unedited, so they are not counted. The unedited arm ran on main's tree and the edited one on the baseline's; remerge_main.sh is the same in both
- overlap with s3-01: none: that one is about refusals a run control misses, this one about controls that never run

## D11-s3-03: verify, medium

Metric: controls naming selftest_step.sh that exit non-zero when -e is dropped from one branch of the wrapper.

Method: wrapper_errexit.py: the script `false; true` run through the wrapper with SELFTEST_TRACE unset and set, edited and unedited.

- finder harness re-run: 4 of 4 blind, 105 multi-command steps; --with-arm gives 2: reproduced
- behaviour: unedited, `false; true` exits 1 in both branches; edited, 0 in the edited branch only; `true` always 0
- denominator: 2 of the 4 controls (wiring, shards) are blind to either branch and were never a control of this; the fair reading is 0 of 2
- null edit: a trailing comment keeps all four green

## Not done

- `policy_lint.mjs --stats` was not reproduced (D11-s2-05), so the finder's 33 keys at the threshold and 26 with a record are unconfirmed.
- The full run of 1067 refusals (D11-s3-01) was sampled, not repeated.
- About 7,600 GitHub API calls were made before the stop at 09:30Z, plus one or two `--stats` runs that were not counted, and 76 after 13:30Z.

## Harness notes

- `stale_records.py` and `corpus_health.py` fail in a plain export, because `policy_lint.mjs --corpus-filter` needs a git tree. They ran in a clone.
- `conformance.py` asks the API for one comparison per moved head and caches it; its first run took over 200 s here.
- `raw/` holds the per-site sample and the push-failure rows.
