# D11-s2, round 12: standards (M2) and the structure's own health (M3)

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Window: the round 11 baseline `92d38ecb640bd462f2e19c0814d0f0b7df1ee692` to it, 717 first-parent commits, 618 merged pull requests, 0 API failures.

## Method

`fetch_window.py` reads GitHub's records once into a cache; every other harness reads the cache, the tree or git. Run from the export root; each header holds its command. `<checkout>` is a clone with history and tags. M3's `--corpus` file is the brief's own corpus command; `recurrence.py` reads the output of `policy_lint.mjs --stats` with `origin/main` at the baseline.

## Findings

### D11-s2-01 (critical, bug): 77 of 618 merges reached main with no green `gate` run at the merged head

Of the 618 pull requests merged in the window, 77 had no `gate` check-run that concluded success at the merged head before merged_at; 60 of them had a concluded red one, 42 touch custom_components/, and 67 carry no reason on the pull request or in a #3394 line.

Ruleset 23698884 requires `gate`, and orchestrator.md section 11 says `gate` passed at the head, absent is not green, with the train's batch as the only bypass. tools/audit/seat/agy_cloud_admin_merge.py writes that ruleset's enforcement to disabled, merges and restores it, and RULINGS.md line 42 allows a toggle under the mandate if it is logged. Nothing reads a merge afterwards: postmerge.py classifies the reds that are not required, so a lifted gate leaves no trace a job checks. Ten pulls of the window also merged with no approving review, which the same ruleset requires. Main needed a repair of its fast shards in #4819, itself in the set.

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/red_gate_merges.py --cache DIR` = 77 pulls
- Perturbation: --grant 10 plants a success run at the head of ten of the pulls: 67
- Null control: 3: the same count for the `prelude` job of the same runs: 3, none concluded red
- Fix: A post-merge check that lists each merge with no green `gate` or no approval at the head and fails until a reason line names it; the lift instrument writes that line itself; section 11 names the lift or refuses it.

### D11-s2-02 (high, bug): 143 of 618 merges carry no merge verdict for the merged head

143 of 618 merged pull requests have neither a `Fix review: merge` verdict from an account other than the author's at (or carried to) the merged head, nor an earlier merge verdict with an approval at that head; 35 of them touch custom_components/.

orchestrator.md section 11 asks for a merge verdict that measured this head, or a carry. The required check does not read verdicts, and the ruleset counts any approval, so the obligation rests on the seat that merges. No rule of the tree exempts record or bot pull requests, the largest group.

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/conformance.py --cache DIR` = 143 pulls
- Perturbation: --mangle-verdict 5 moves five verdict comments outside the grammar; the count of pulls with a verdict at the head falls from 407 to 402: 402
- Null control: 608/618: an approving review by another account is present on 608 of the same pulls: that obligation is enforced by the ruleset, this one by nothing
- Fix: State which classes are exempt (record, absorb, bot bumps), then have pr-contract or the merge instrument refuse the rest without a verdict at the head.

### D11-s2-03 (medium, bug): The release ZIP users install has no build provenance; only a source tar is attested

None of the last 5 releases' heatpump_optimizer.zip, the file hacs.json installs, has a build-provenance attestation for its digest, while the tar of the tag's tree, which no user downloads, has one in 5 of 5; the release path so stops short of SLSA Build L1.

release.yml digests `git archive --format=tar <tag>` and gives that digest to attest-build-provenance. SLSA asks for provenance that unambiguously identifies the output package by cryptographic digest and is distributed to its consumers; the package is the ZIP. Hosted and isolated runners already meet the L2 and L3 platform rows.

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/release_provenance.py --repo <checkout>` = 0 of 5 releases with an attested asset
- Perturbation: --subject zip-of-tree asks for the attested tar's digest in place of the ZIP's: 5
- Null control: 5/5: the tar's digest is attested in all five, so the query and the token see attestations
- Fix: Pass the ZIP as subject-path to the existing attest step (one line), beside the tree digest; a release self-check reads it back.

### D11-s2-04 (medium, bug): Three mandates are stated in two or more policy files with different answers

Six mandates are stated in full in two policy files, and three of them give a seat different answers: what an unanswered red check costs, which ruleset carries the code-owner rule, and whether a per-pull-request delivery row is written.

Red checks: defect-root-cause.md says 'Only a red on a required check is owed an answer' and 'an unanswered red is the note'; steward SKILL.md S8 says 'An unanswered one is a blocked verdict'; orchestrator.md section 11 says 'Any red check on the branch is answered in the body'. Ruleset: CLAUDE.md names `main-protect-checks`, decision 0007 `main-protect`; the live rule is on the first. Row: delivery-status-tracking.md says 'No seat writes a per-PR' row, decision 0015 'A Delivery-status row is written per pull request at its merge'. The three that agree are the conflict-by-merge rule (fixer.md, orchestrator.md), the lease queue (gate-scoping.md, tests/README.md) and CLAUDE.md with orchestrator.md section 8, which CLAUDE.md records as deliberate, for the owner to rule.

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/divergent_rules.py` = 3 mandates
- Perturbation: --point red-check turns the later statements into pointers in memory: 2
- Null control: 3: three more mandates are stated twice and agree: the harness does not call every restatement divergent
- Fix: Keep each sentence in its owning file (defect-root-cause.md, delivery-status-tracking.md, CLAUDE.md) and replace the others by a pointer.

### D11-s2-05 (low, hygiene): Seven recurring friction keys are past the threshold with no root-cause record

Of 33 verdict classes and friction ids at or over the threshold of 3 merged pulls, 7 are named in no root-cause record or decision: prepr-closures (8 pulls), seat-identity (7), absorb-verify (5), frugal-routing (5), carry-audit (5), fixer-step-2 (4) and features-freeze (3).

policy_lint.mjs --stats prints WOULD OPEN and opens nothing, and it reads no record, so no run says which key still owes the analysis CLAUDE.md asks for at about the third instance.

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/recurrence.py --stats FILE` = 7 keys
- Perturbation: --record prepr-closures adds one record naming that key in memory: 6
- Null control: 26/33: 26 keys at the threshold do match a record; the match is by whole word and errs towards finding one, so 7 is a floor
- Fix: --stats prints, beside each WOULD OPEN key, the record it found or `owed`.

### D11-s2-06 (low, hygiene): The rulings file grew from 88 to 103 entries and holds six that policy states

dev/programme/RULINGS.md went from 88 entries and 26,389 bytes at the round 11 baseline to 103 and 32,017 at this one, and 6 entries state what a policy file already states, which the file's own header says are dropped.

The header says an entry belongs there only while no policy file states it and that a growing file is a signal. No check compares the two. The six: budget raises under a mandate (CLAUDE.md rule 2), the whole-dimension rule (COMMON.md), owner and outside items folding in (dev/audit/README.md, Round start), the instrument freeze and the re-read rule (orchestrator.md sections 5 and 0), the advisory fork (CLAUDE.md).

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/rulings_stated.py` = 6 entries
- Perturbation: --drop freeze removes one of the six in memory: 5
- Null control: 88: the previous baseline's count by the same rule
- Fix: Drop the six; graduate candidates that still bind every session (the list is in REPORT.md) on the owner's ruling.

### D11-s2-07 (low, hygiene): Decision statuses, CODEOWNERS patterns and handover traps no longer match the tree

3 of 18 decision records carry a status their own text contradicts, 51 of the 140 repository paths the decisions cite are not tracked, 7 of 86 CODEOWNERS patterns match no file, and 3 checked handover statements are false.

0005 is superseded in its front matter and accepted in its body; 0006 is accepted and superseded-by 0007; 0018 reads proposed while in force. The paths are left from the moves to dev/governance/, tools/policy/ and tools/pr/; the plan of record has the same (49 of 115). The dead owner patterns leave no policy file unowned: only COMMON.md has no owner, by design. The handover says CADENCE is in audit-find.js, closeout.py defaults --orch-root, and an RCA is only on a ref; the tree says otherwise.

- Evidence: `python3 dev/audit/rounds/round12/D11/s2/stale_records.py --repo <checkout> --ref 3b7bae2f984dbdc4b29666e326816db30af4c2ce` = 3 records
- Perturbation: --fix-status drops the stale superseded-by and proposed words in memory: 1
- Null control: 1: policy files with no owner: 1 of 86, COMMON.md, so the dead patterns cost no protection
- Fix: One status vocabulary read by policy_lint's citations class, decisions included; delete the seven dead patterns.

## Conformance over every merged pull request

| obligation | satisfied |
|---|---|
| merged_pulls | 618 pulls |
| gate_ever_green | 541/618 pulls |
| gate_latest | 529/618 pulls |
| verdict | 407/618 pulls |
| verdict_carried | 408/618 pulls |
| verdict_or_approval | 475/618 pulls |
| verdict_any | 485/618 pulls |
| approval | 608/618 pulls |
| approval_at_head | 593/618 pulls |
| contract_ran | 586/618 pulls |
| contract_first | 535/618 pulls |
| red_answered | 58/66 pulls |
| record_line | 590/618 pulls |
| no_verdict | 143 pulls |
| no_verdict_touching_production | 35 pulls |
| no_verdict_no_approval | 8 pulls |

Definitions are in `conformance.py`'s header. `verdict` is at the merged head exactly; `verdict_or_approval` also accepts an earlier merge verdict with an approval at that head.

## Standards scorecard

| criterion | result | executed reading |
|---|---|---|
| scorecard Branch-Protection | partial | approvals=1, code owner=True, required=['gate']; bypass actors=2, dismiss_stale=False, last_push_approval=False, up_to_date=False |
| scorecard Code-Review | partial | last 30 merges: approved 30, by a human account 14; the check does not count a bot's review |
| scorecard Dangerous-Workflow | met | the tool scores 0 on dependabot-automerge.yml's checkout of base.sha, which is main's code, not the head's; untrusted text interpolated in a run line: 0 |
| scorecard Token-Permissions | partial | tool score 0: 17 job-level write grants; top level read-only or empty in 19/20 workflows |
| scorecard Pinned-Dependencies | met | 142 external actions, 0 not at a 40-hex commit; tool score 6: 30 warnings |
| scorecard CI-Tests | met | tests / fast green before the merge in 25/30 of the last merges |
| scorecard SAST | met | SAST tool detected: CodeQL |
| scorecard Maintained | met | 717 first-parent commits on 37 days of the window |
| scorecard Security-Policy | met | security policy file detected |
| scorecard Signed-Releases | gap | signed or provenance file among the assets: 0/5 releases |
| slsa Build L1 build platform | met | release.yml on ubuntu-latest |
| slsa Build L1 consistent process | met | one workflow builds every release: git archive of the tag's component tree |
| slsa Build L1 distribute provenance | gap | release_provenance.py: 0/5 assets |
| slsa Build L1 provenance exists | gap | the attested subject is `tvofi/heatpump_optimizer ${{ env.TAG }} source tree (git archive tar)`; the ZIP a subject: False |
| slsa Build L2 provenance authentic | gap | attest-build-provenance signs on the platform, but for the source tar only; the package has no provenance to authenticate |
| slsa Build L2 hosted | met | GitHub-hosted runner |
| slsa Build L3 provenance unforgeable | gap | attest-build-provenance signs on the platform, but for the source tar only; the package has no provenance to authenticate |
| slsa Build L3 isolated | met | ephemeral hosted runner; self-hosted labels in workflows: 0 |
| badge repo_public | met | private=False |
| badge repo_track | met | git |
| badge repo_interim | met | 717 first-parent commits in the window, all public |
| badge repo_distributed | met | git |
| badge version_unique | met | 228 version tags, all unique |
| badge version_semver | met | 227/228 tags are X.Y.Z |
| badge version_tags | met | 228 tags |
| badge release_notes | met | 54/54 releases of the window carry notes |
| badge release_notes_vulns | n-a | published advisories: 0 |
| badge report_process | met | docs/CONTRIBUTING.md and issues enabled=True |
| badge report_tracker | met | GitHub issues |
| badge report_responses | n-a | 0/0 issues of outside users answered (of 221 issues read) |
| badge enhancement_responses | n-a | the same population; no label separates enhancements |
| badge report_archive | met | issues are public and searchable |
| badge vulnerability_report_process | met | SECURITY.md names the private advisory form |
| badge vulnerability_report_private | met | private vulnerability reporting enabled=True |
| badge vulnerability_report_response | gap | the criterion asks a first response within 14 days; SECURITY.md: 'no response time is promised' |
| badge test | met | 64 test scripts |
| badge test_invocation | met | tests/run.sh exists=True |
| badge test_most | met | a coverage ratchet is a required job=True |
| badge test_continuous_integration | met | 607/618 merges of the window had green tests / fast |
| badge test_policy | met | fixer.md: 'Failing test first'=True |
| badge tests_are_added | met | 175/175 merges touching component Python also touch tests/ |
| badge tests_documented_added | met | docs/CONTRIBUTING.md: 'failing test'=True |
| ai-rmf GOVERN 1.1 | partial | LICENSE=True, NOTICE=True; files of the policy set naming the AI Act or another AI regulation: 0 |
| ai-rmf GOVERN 1.2 | met | 0018 objective function in force=True |
| ai-rmf GOVERN 1.3 | met | owner_criteria names in objective.json: 2 |
| ai-rmf GOVERN 1.4 | met | 18 decision records |
| ai-rmf GOVERN 1.5 | met | an audit round per major version, decision 0016=True |
| ai-rmf GOVERN 1.6 | partial | 18 role contracts; policy files naming a model tier: 6, no field of the config files does |
| ai-rmf GOVERN 1.7 | met | retired seats keep a stub: 2 |
| ai-rmf GOVERN 2.1 | met | 18 role contracts, CLAUDE.md 'Identity'=True |
| ai-rmf GOVERN 2.2 | n-a | one human maintainer; a seat's briefing is its role contract |
| ai-rmf GOVERN 2.3 | met | code-owner review by the owner=True |
| ai-rmf GOVERN 3.1 | n-a | one human maintainer |
| ai-rmf GOVERN 3.2 | partial | approving account other than the author's 608/618, a human account 299/618, approval only at an older head 15; red_gate_merges.py: the machine oversight point was passed round 77 times |
| ai-rmf GOVERN 4.1 | met | null controls and perturbations are mandatory in COMMON.md=True |
| ai-rmf GOVERN 4.2 | met | RELEASE_NOTES.md 68040 characters |
| ai-rmf GOVERN 4.3 | partial | defect-root-cause.md is in force, but no instrument lists merges with a red gate (red_gate_merges.py: 67/77 unrecorded) |
| ai-rmf GOVERN 5.1 | met | outside_intake.py present=True |
| ai-rmf GOVERN 5.2 | met | bugclasses.json classes: 86 |
| ai-rmf GOVERN 6.1 | partial | 142/142 actions pinned, dependabot=True; licence review of dependencies is not a check |
| ai-rmf GOVERN 6.2 | partial | policy files naming a fallback model: 1 |
| ai-600-1 GOVERN actions | unread | nvlpubs.nist.gov is outside the seat's network policy; no other copy of the text was found |
| iso-42001 10.1 | partial | improvement runs through rounds, triage and ratchets; the rulings file grew (corpus_health.py: 88 to 103 entries) |
| iso-42001 10.2 | partial | defect-root-cause.md asks cause and countermeasure; conformance.py gives the measured share |
| owasp-llm LLM01 | met | untrusted text interpolated in a run line: 0; body figures are looked up in figure_registry.json, never run from the body |
| owasp-llm LLM02 | met | pull_request_target workflows: 1, checking out the base |
| owasp-llm LLM03 | met | 0 unpinned actions |
| owasp-llm LLM04 | n-a | no model is trained or retrieved from by the process |
| owasp-llm LLM05 | met | a verdict is parsed by an anchored grammar and an account id, app_approve.sh=True |
| owasp-llm LLM06 | gap | a seat can lift the ruleset that holds the required check: agy_cloud_admin_merge.py writes enforcement disabled=True |
| owasp-llm LLM07 | n-a | contracts are public files and hold no secret |
| owasp-llm LLM08 | n-a | no vector store |
| owasp-llm LLM09 | met | a claim needs an executed number: figure_lint.mjs=True |
| owasp-llm LLM10 | partial | concurrency groups in 9/20 workflows; seat token use is capped by policy budgets only |

Texts read: Scorecard's checks.md, SLSA's build requirements, the badge criteria, the OWASP list and, through a third party's copy, AI 100-1's GOVERN. ISO/IEC 42001 was read as clause titles only: its text is sold.

## The structure's health

| reading | round 11 baseline | this baseline |
|---|---|---|
| policy set, files | 84 | 87 |
| policy set, words | 82,157 | 85,038 |
| rulings entries | 88 | 103 |
| rulings bytes | 26,389 | 32,017 |

798 lines added against 505 deleted over the policy set, 1.58 per line deleted. 218 friction and verdict keys, 33 at the threshold.

Rulings older than a round that still bind every session and that no policy file was found to state, for the owner to graduate or keep: lines 42 and 44 (ruleset toggles and admin rights under the mandate), 187 (CI capacity), 287 (a pull request needs valid evidence), 298 (reviewer model at least the fixer's), 350 (cheaper sub-seats), 365 (no footers). Not found is by search and one full reading, not proof.

## Ranked changes

| change | standard it moves | cost |
|---|---|---|
| post-merge list of merges with no green gate or approval, failing until a reason is recorded | Scorecard Branch-Protection; GOVERN 3.2, 4.3 | one API read per merge, about 1 s |
| exempt classes named, a verdict required on the rest | GOVERN 2.1; Scorecard Code-Review | about 3 lines of policy; one read per merge |
| the ZIP as an attested subject | SLSA Build L1 to L3; Signed-Releases | one workflow line; 0 s per merge |
| one owner per duplicated mandate | ISO/IEC 42001 10.1 | about 8 policy lines fewer |
| `owed` beside each recurring key | ISO/IEC 42001 10.2 | 0 s per merge |
| drop six rulings; repair statuses and patterns | ISO/IEC 42001 10.1 | about 20 lines fewer |

## Non-findings

- Every pull request of the window was approved by an account other than its author, 10 apart (counted in finding 01): approval 608/618; approval at the merged head 593/618 (`python3 dev/audit/rounds/round12/D11/s2/conformance.py --cache DIR`)
- The first pr-contract run at the merged head was green on most merges: 535/618; 32 heads never ran it (`python3 dev/audit/rounds/round12/D11/s2/conformance.py --cache DIR`)
- Red required checks before the merge are named under Red checks: 58/66 pulls (`python3 dev/audit/rounds/round12/D11/s2/conformance.py --cache DIR`)
- Merges reach the delivery record on #3394: 590/618 (`python3 dev/audit/rounds/round12/D11/s2/conformance.py --cache DIR`)
- Every external action is pinned to a commit: 0 unpinned of 142; --unpin gives 1 (`python3 dev/audit/rounds/round12/D11/s2/standards.py --repo <checkout> --cache DIR --scorecard FILE`)
- No workflow interpolates a title, body, comment or branch name into a run line: 0 (`python3 dev/audit/rounds/round12/D11/s2/standards.py --repo <checkout> --cache DIR --scorecard FILE`)
- Scorecard's Dangerous-Workflow score of 0 is a gap of the tool: the flagged checkout is base.sha, main's own code: 1 warning, dependabot-automerge.yml:66 (`scorecard --local=. --checks Dangerous-Workflow`)
- The policy budgets hold: rc 0; corpus 72240 tokens against 72206 plus a band of 500 (`node tools/policy/policy_lint.mjs --budgets`)
- The first-parent history and the API agree on the merged set: 717 commits: 618 pulls, 99 without one (ledger pushes and stamps), 0 API failures (`python3 dev/audit/rounds/round12/D11/s2/fetch_window.py --repo <checkout> --since 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 --base 3b7bae2f984dbdc4b29666e326816db30af4c2ce --cache DIR`)
- Tests accompany component changes: 175/175 merges touching component Python touch tests/ (`python3 dev/audit/rounds/round12/D11/s2/standards.py --repo <checkout> --cache DIR --scorecard FILE`)
- No D11.M2 or D11.M3 step could be mechanised as one check at a lower cost than the two proposals of findings 01 and 05: the standards' texts change and need a reader: 74 criteria (`python3 dev/audit/rounds/round12/D11/s2/standards.py --list`)

## Harnesses

- `dev/audit/rounds/round12/D11/s2/envtail.py`
- `dev/audit/rounds/round12/D11/s2/fetch_window.py`
- `dev/audit/rounds/round12/D11/s2/m3_universe.py`
- `dev/audit/rounds/round12/D11/s2/standards.py`
- `dev/audit/rounds/round12/D11/s2/release_provenance.py`
- `dev/audit/rounds/round12/D11/s2/conformance.py`
- `dev/audit/rounds/round12/D11/s2/red_gate_merges.py`
- `dev/audit/rounds/round12/D11/s2/corpus_health.py`
- `dev/audit/rounds/round12/D11/s2/dup_units.py`
- `dev/audit/rounds/round12/D11/s2/divergent_rules.py`
- `dev/audit/rounds/round12/D11/s2/rulings_stated.py`
- `dev/audit/rounds/round12/D11/s2/recurrence.py`
- `dev/audit/rounds/round12/D11/s2/stale_records.py`

## Not finished

- NIST AI 600-1's GOVERN actions: nvlpubs.nist.gov was not reachable from the seat and no copy of the text was found.

## Exposure

GitHub: rulesets 22628467, 23698884 and 23937752; the pulls, comments, reviews, check-runs and files of the 618 merged pull requests; issue #3394's comments; releases and attestations; issue metadata since 2026-01-01. Tree: decisions, RULINGS.md, HANDOVER.md, the plan of record, RELEASE_NOTES.md; bugclasses.json `_rca` and dev/audit/rca/ searched for key names; the baseline_sha field of round 11's reports, for the window. #3394 comments and pull bodies can name earlier findings; none was used as evidence.

## Leads

- D13-s2: `tools/policy/policy_lint.mjs` frictionKey: --stats prints the most frequent friction id as tools/audit/briefs/fixer.md, a path that left the tree; the live file is dev/governance/roles/fixer.md
- D11-s1: `tools/audit/seat/agy_cloud_admin_merge.py` restore of enforcement: whether the control covers a process that dies between the disable and the restore
