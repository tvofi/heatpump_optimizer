# D11-s2, audit round 13: standards and the health of the structure

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Steps D11.M2 and D11.M3. Window of merges: 2026-12-21T15:14:23Z (v11.0.0) to 2026-12-31T19:15:35Z, 213 merged pull requests.

## Method

Part 2 of this seat added the staleness half of M3 (critical path, handover, roster, plan page, decision status) and the 14 silver and gold OpenSSF criteria of the topics the brief names. The harnesses of part 1 were not run again.

`fetch_prs.py` stores GitHub's records of each merge; the other harnesses read them. `criteria.tsv` holds one row and one executed check per criterion. Helpers located text; each quote a finding rests on is re-read by a harness. Counts are exact for the fixed window. Reruns need the cache: `fetch_prs.py --since 2026-12-21T15:14:23Z --until 2026-12-31T19:15:35Z --out $HOME/work/prs`, the API files named in `standards.py`'s header, and a full clone as `$REPO`.

## Findings

### D11-s2-01 (critical, bug) Merges reach main with gate red or unfinished and no stand-in receipt

In 2026-12-21..31, 88 of 191 direct merges landed with `gate` not green at the head, and 17 of the 88 have no stand-in receipt on origin for the merged head (12 of them over a concluded failure).

The ruleset main-protect-checks is switched off around the merge (80 of the 88 pushes hold no required_status_checks evaluation, and GitHub records them as `pass`). The owner allows this (RULINGS.md, 2026-12-23 and 2026-12-30) on conditions: a stand-in proof, and a named cause for a concluded failure. Nothing on origin checks either condition after the merge. #4807 and #4812, both without a receipt, broke main; #4819 is the repair. No ungated merge was seen after v12.0.0 (6 merges), but agy_cloud_admin_merge.py, which standing-merge.md retires at that cutover, is still in the tree and holds no cutover check (retired_path.py toggle_live=1).

- Harness: `python3 dev/audit/rounds/round13/D11/s2/receipts.py --prs $HOME/work/prs --suites $HOME/work/suites.json --repo $REPO` gives 17
- Perturbation: every receipt dropped in memory (--perturb): 88
- Fix: A post-merge check (nightly or postmerge.py) that reads the rule suite of each push to main and goes red on a merge with no evaluation and no receipt; remove or version-gate the toggle tool.

### D11-s2-02 (high, bug) Pull requests merge with no reviewer verdict, three of them after a blocked one

Of 174 non-exempt merges, 16 carry no `Fix review: merge <sha>` on the pull request; for 10 of those no merge verdict is on the pull-request-named review refs either: 7 have none and 3 have `blocked` as the newest before the merge.

The approval is posted with the tvofi account under the mandate and does not need the verdict tools/pr/app_approve.sh demands. #4965 merged 10 h after `blocked` with its three false user-facing claims in place (late review of 2026-12-30). #4959 was cleared by the approver, not by a new verdict; the approval of #4801 cites a reviewer commit, and no merge verdict is on record. Bodies of the batches state `Fix review: merge` for members; the programme's own late reviews found no such verdict for most. #4954 has a merge verdict committed 7 minutes after its merge. `policy_lint.mjs --stats` prints merges without a verdict and nothing refuses them.

- Harness: `python3 dev/audit/rounds/round13/D11/s2/unreviewed.py --prs $HOME/work/prs --repo $REPO` gives 16
- Perturbation: one hex digit dropped from every verdict SHA in memory (--perturb): 50
- Fix: The owner-mode approval path refuses without the verdict app_approve.sh requires; a batch body names each member's verdict ref and the merge resolves it.

### D11-s2-03 (medium, bug) Three owner rulings and the seat contracts state different mandates

Three mandates stand in RULINGS.md and in a binding contract or the handover with different obligations: merging without GitHub's gate, merging outside the train, and which groups pass the cap.

orchestrator.md section 11 says "`gate` passed at the head. Absent is not green."; the ruling of 2026-12-23 lets cloud tests stand in at the merge. HANDOVER.md says "No merge outside the train"; the ruling of 2026-12-23 orders admin merges with the ruleset disabled. orchestrator.md section 5 exempts only the critical path from the cap; the ruling also exempts outside and owner groups. The rulings were not carried into the contracts, so a seat obeys whichever it read.

- Harness: `python3 dev/audit/rounds/round13/D11/s2/divergence.py --repo $REPO` gives 3
- Perturbation: the sentence "Absent is not green." removed from policy in memory (--perturb): 2
- Fix: Carry the three rulings into orchestrator.md and HANDOVER.md, then drop the entries from RULINGS.md.

### D11-s2-04 (medium, hygiene) 14 of the role contracts never say repository text is data, not instructions

14 role contracts, orchestrator, judge and standing-merge among them, neither state that repository and GitHub text is data nor name COMMON.md, which does; CLAUDE.md, which every seat loads, does not state it either.

OWASP LLM01. The rule lives in COMMON.md, the finder's contract. Seats that dispatch, judge and merge read comments and bodies without it. Two of the 14 (standing-roster, standing-tick) are retired stubs.

- Harness: `python3 dev/audit/rounds/round13/D11/s2/standards.py --api $HOME/work/api --prs $HOME/work/prs` gives 14
- Perturbation: the sentence added to CLAUDE.md in memory (--perturb): 0
- Fix: Move the one sentence from COMMON.md to CLAUDE.md and leave a pointer.

### D11-s2-05 (low, hygiene) No policy text for halting all seats, a seat incident, or a model outage

14 NIST GOVERN rows that apply to this process find no text in the policy corpus: no halt-all, no seat incident record or after-action review, no model inventory, no vendor-outage fallback.

Stopping is per seat; root-cause.md and defect-root-cause.md cover product and CI defects. token_ledger.py records a model tier per seat, not a version.

- Harness: `python3 dev/audit/rounds/round13/D11/s2/standards.py --api $HOME/work/api --prs $HOME/work/prs` gives 14
- Perturbation: a halt-all line added in memory (--perturb): 12
- Fix: One short section in orchestrator.md: halt-all and who may, a seat-incident line on the record issue, the fallback; models with versions in the token ledger.

### D11-s2-06 (low, hygiene) The rulings file grew by 61 entries instead of shrinking

RULINGS.md went from 98 entries and 30,309 bytes at v11.0.0 to 159 entries and 43,539 bytes at the baseline, while at least three of its entries restate text policy already holds.

Entries are added at the ruling and not dropped when policy states them or when their event is over. Examples restated: the full-universe rule (COMMON.md), AI only where no mechanical check can (designer.md, same sentence), four branches (dev/audit/README.md). Many others name one finished round 11 or 12 event.

- Harness: `python3 dev/audit/rounds/round13/D11/s2/divergence.py --repo $REPO` gives 159
- Perturbation: the count at the previous baseline 8178ae9f36: 98
- Fix: Drop restated and spent entries at closeout; a lint that refuses growth of the count between rounds.

### D11-s2-07 (low, hygiene) Decisions in force cite 32 paths that no longer exist

Decisions that are neither superseded nor revoked cite 32 backticked repository paths no tracked file matches; for 27 a file of the same name exists elsewhere.

The moves to dev/governance/, tools/pr/ and tools/policy/ did not reach the decision records, 0011 and 0013, which define identity and approval, among them. The `citations` class does not report them.

- Harness: `python3 dev/audit/rounds/round13/D11/s2/retired_path.py` gives 32
- Perturbation: one dead path planted in memory (--perturb): 33
- Fix: Extend policy_lint.mjs citations to dev/governance/decisions with a moved-to map.

### D11-s2-08 (medium, bug) The published critical path still names round 11, so queues rank no critical group

critical-path.json was last published on 2026-11-21 with four round 11 groups; none is in the round 13 roster, and all 9 groups on the critical path of the roster on main get the ordinary queue rank.

roster_lib.critical_path() computes the live path, but dispatch_rank() reads the published file, which gate_priority.py says is republished at each wave edge. Nothing refuses a published id the roster lacks: `at` is never read. Readers: gate_priority.py, merge_train.py, churn_guard.py, owed_watch.py, merge_throughput.py. The roster branch handoff/audit-r13-roster at 6565ff6659 carries the same file (5 of 5 unranked). RULINGS and orchestrator.md section 5 put critical-path work first in every queue.

- Harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s2/staleness.py --repo $REPO` gives 9
- Perturbation: the published set replaced in memory by the computed one (--perturb): 0
- Fix: Derive the set from the roster at read time and drop the file, or have the readers report UNAVAILABLE when no published id is in the roster.

### D11-s2-09 (low, bug) Roster groups declare files that do not exist and the roster linter stays silent

Three `files` entries of the round 13 roster name nothing in the tree and brief_lint.mjs prints no line for them; one, strings.js for strings.json, leaves two pairs of groups that edit strings.json without an order between them.

brief_lint resolves paths in prose, not in `files`. R12-SEAM-solver-objective declares strings.js, so R12-NZONE-CONFIG-FLOW and R12-OWNER-ASSISTANT-GUIDE do not collide with it on paper. The handover records that parallel groups rewriting strings.json merge cleanly and lose text. The other two are req_typed.py (gone) and round13/plan/PLAN.md (an output still to be written).

- Harness: `python3 dev/audit/rounds/round13/D11/s2/roster_files.py` gives 3
- Perturbation: strings.js written as strings.json in a temporary copy of the roster (--perturb); lost_overlaps goes 2 to 0: 2
- Fix: brief_lint warns on a `files` or `hot_files` entry not in the tree unless it is marked new; correct strings.js in the roster.

### D11-s2-10 (low, hygiene) Decision 0001 still reads accepted though its own note says the grant lapsed

Decision 0001, the session policy-merge grant, has status accepted and an empty superseded-by, while its note says the grant lapsed and 0007 replaced it; its sibling 0006 reads superseded by 0007.

The status field is what a script or a seat reads first. No check compares it with the note.

- Harness: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s2/staleness.py --repo $REPO` gives 1
- Perturbation: the 0001 status read as superseded (--perturb): 0
- Fix: Set 0001 to superseded, superseded-by 0007.

## Conformance (213 merges)

| obligation | met |
|---|---|
| merge verdict at the merged head, other login | 155/213 |
| the same, or carried by review_carry.py | 170/213 |
| first finished pr-contract run at the head green | 121/213 |
| disposition line or row | 207/213 |
| each red check at the head named under Red checks | 163/213 |

The verdict rows include 39 exempt pull requests. The pr-contract row counts a head with no finished run as not met.

## Standards scorecard

| standard | criterion | result | executed check | gap |
|---|---|---|---|---|
| OpenSSF Scorecard | Branch-Protection | partial | force-push blocked=True deletion blocked=True approvals=1 strict=False last_push=False code_owner=True dismiss_stale=False | tier 1 met (3/10); tier 2 short: strict up-to-date off, last-push approval off; D11-s2-01 |
| OpenSSF Scorecard | Code-Review | gap | last 30 merges, approval by: {'agent under mandate as tvofi': 28, 'none': 1, 'bot': 1} | approvals exist, all posted by agents or bots; Scorecard does not count bot/AI review; D11-s2-02 |
| OpenSSF Scorecard | Dangerous-Workflow | met | pull_request_target=1 of which check out the head=0; untrusted text in run lines=0 |  |
| OpenSSF Scorecard | Token-Permissions | met | workflows=22 without top-level permissions=0 with a top-level write=0 |  |
| OpenSSF Scorecard | Pinned-Dependencies | partial | external uses=159 not by SHA=0; hassfest image without tag=2 | hassfest image pulled with no tag or digest; Home Assistant images by channel tag, on purpose |
| OpenSSF Scorecard | CI-Tests | partial | finished gate run before the merge: 16 of the last 30 | some of the last 30 merges had no finished gate run; D11-s2-01 |
| OpenSSF Scorecard | SAST | met | codeql-action used=True; last 30 with a CodeQL run=26 |  |
| OpenSSF Scorecard | Maintained | met | archived=False created=2026-08-20 pushed=2026-12-31 |  |
| OpenSSF Scorecard | Security-Policy | partial | links=1 vuln=3 days=0 | no disclosure time stated: no response time is promised |
| OpenSSF Scorecard | Signed-Releases | partial | last 5 releases with *.sigstore.json=5 with *.intoto.jsonl=0 | 8/10: *.sigstore.json on each recent release, no *.intoto.jsonl |
| SLSA v1.2 Build | L1 | met | last 5 releases with *.sigstore.json=5 with *.intoto.jsonl=0 |  |
| SLSA v1.2 Build | L2 | met | .github/workflows/release.yml holds 'actions/attest-build-provenance': True |  |
| SLSA v1.2 Build | L3 | gap | .github/workflows/release.yml holds 'attestations: write': True | build steps and the signing grant share one job; L3 needs an isolated (reusable-workflow) builder |
| OpenSSF Best Practices | repo_public | met | private=False vcs=git |  |
| OpenSSF Best Practices | repo_track | met | private=False vcs=git |  |
| OpenSSF Best Practices | repo_interim | met | private=False vcs=git |  |
| OpenSSF Best Practices | repo_distributed | met | private=False vcs=git |  |
| OpenSSF Best Practices | version_unique | met | releases=100 unique=100 not semver=0 |  |
| OpenSSF Best Practices | version_semver | met | releases=100 unique=100 not semver=0 |  |
| OpenSSF Best Practices | version_tags | met | releases=100 unique=100 not semver=0 |  |
| OpenSSF Best Practices | release_notes | met | releases with notes under 80 characters=0 |  |
| OpenSSF Best Practices | release_notes_vulns | n/a | published advisories=0 | no published advisory, no CVE |
| OpenSSF Best Practices | vulnerability_report_process | met | SECURITY.md holds 'security/advisories/new': True |  |
| OpenSSF Best Practices | vulnerability_report_private | met | private vulnerability reporting enabled=True |  |
| OpenSSF Best Practices | vulnerability_report_response | not provable | published advisories=0 | reports received are private; SECURITY.md promises no response time |
| OpenSSF Best Practices | test | met | tests/README.md holds 'run.sh': True |  |
| OpenSSF Best Practices | test_invocation | met | tests/README.md holds 'run.sh': True |  |
| OpenSSF Best Practices | test_most | met | .github/workflows/tests.yml holds 'coverage-ratchet': True |  |
| OpenSSF Best Practices | test_continuous_integration | met | finished gate run before the merge: 16 of the last 30 | CI runs on every pull request; the merges that did not wait for it are D11-s2-01 |
| OpenSSF Best Practices | test_policy | met | CLAUDE.md holds 'failing test first': True |  |
| OpenSSF Best Practices | tests_are_added | met | CLAUDE.md holds 'failing test first': True |  |
| OpenSSF Best Practices | tests_documented_added | met | CLAUDE.md holds 'failing test first': True |  |
| OpenSSF Best Practices | warnings | met | .github/workflows/tests.yml holds 'mypy': True |  |
| OpenSSF Best Practices | warnings_fixed | met | .github/workflows/tests.yml holds 'typing': True |  |
| OpenSSF Best Practices | warnings_strict | partial | .github/workflows/tests.yml holds 'typing': True | ratcheted, not maximal |
| OpenSSF Best Practices | maintenance_or_update (silver) | met | holds: SECURITY.md:latest `v*` tag | fixes ship on top of the latest tag; Home Assistant installs the update |
| OpenSSF Best Practices | vulnerability_report_credit (silver) | n/a | cmd:adv | no published advisory in the last 12 months |
| OpenSSF Best Practices | vulnerability_response_process (silver) | partial | holds: CLAUDE.md:draft security advisory | channel and private fork stated; no triage, fix or disclosure steps and no response time |
| OpenSSF Best Practices | automated_integration_testing (silver) | met | holds: tests/README.md:run.sh |  |
| OpenSSF Best Practices | regression_tests_added50 (silver) | met | `fix_tests.py` | fix_tests.py: 104 of 108 fix merges that change product code also change tests/ |
| OpenSSF Best Practices | test_statement_coverage80 (silver) | met | holds: tests/coverage_budgets.json:"package_percent_floor": 96.0 | floor 96 percent, statements |
| OpenSSF Best Practices | test_policy_mandated (silver) | partial | read from the tree or the API | coverage floor and failing-test-first bind; no policy text says new functionality needs tests |
| OpenSSF Best Practices | small_tasks (gold) | gap | read from the tree or the API | labels `good first issue` and `help wanted` exist; no issue, open or closed, carries either |
| OpenSSF Best Practices | require_2FA (gold) | not provable | read from the tree or the API | user-owned repository: no organisation 2FA setting to read |
| OpenSSF Best Practices | secure_2FA (gold) | not provable | read from the tree or the API | as require_2FA |
| OpenSSF Best Practices | code_review_standards (gold) | met | holds: dev/governance/roles/fix-review.md:adversarial |  |
| OpenSSF Best Practices | two_person_review (gold) | partial | read from the tree or the API | 155 of 213 merges carry a merge verdict by another login, over the 50 percent bar; every reviewer is an agent; D11-s2-02 |
| OpenSSF Best Practices | test_statement_coverage90 (gold) | met | holds: tests/coverage_budgets.json:"package_percent_floor": 96.0 | floor 96 percent, statements |
| OpenSSF Best Practices | test_branch_coverage80 (gold) | gap | read from the tree or the API | branch coverage is not measured (no branch option in run.sh, coverage_ratchet.py or the workflows) |
| NIST AI 100-1 | GOVERN 1.1 | gap | /legal requirement/ in no policy file | no statement of AI legal requirements |
| NIST AI 100-1 | GOVERN 1.2 | partial | dev/governance/roles/COMMON.md holds 'An argument is not a finding': True | validity covered; the other trustworthy-AI characteristics are not named |
| NIST AI 100-1 | GOVERN 1.3 | partial | dev/governance/decisions/0013-verdicts-post-as-the-approver-app.md holds 'budget-raise': True | review depth set by path, not by AI risk |
| NIST AI 100-1 | GOVERN 1.4 | met | CLAUDE.md holds 'Where the policy is': True |  |
| NIST AI 100-1 | GOVERN 1.5 | met | dev/audit/README.md holds 'Running a round: the playbook': True |  |
| NIST AI 100-1 | GOVERN 1.6 | gap | /(model\|AI system) inventory/ in no policy file | D11-s2-05 |
| NIST AI 100-1 | GOVERN 1.7 | gap | /decommission/ in no policy file | D11-s2-05 |
| NIST AI 100-1 | GOVERN 2.1 | met | CLAUDE.md holds 'Role contracts': True |  |
| NIST AI 100-1 | GOVERN 2.2 | partial | dev/governance/roles/orchestrator.md holds 'After each compaction': True | contract re-read is the training equivalent |
| NIST AI 100-1 | GOVERN 2.3 | partial | CLAUDE.md holds 'Owner approves changes before **merging**': True | stood in for by agents under a scope-all mandate; D11-s2-02 |
| NIST AI 100-1 | GOVERN 3.1 | n/a | judged from the criterion's text | one owner; no team to diversify |
| NIST AI 100-1 | GOVERN 3.2 | partial | CLAUDE.md holds 'Identity (decision 0011)': True | an approval as tvofi is agent or owner: told apart only by its body text |
| NIST AI 100-1 | GOVERN 4.1 | met | dev/governance/roles/fix-review.md holds 'adversarial': True |  |
| NIST AI 100-1 | GOVERN 4.2 | met | README.md holds 'Written with AI': True |  |
| NIST AI 100-1 | GOVERN 4.3 | partial | dev/governance/rules/defect-root-cause.md holds 'cause': True | product and CI defects only; D11-s2-05 |
| NIST AI 100-1 | GOVERN 5.1 | partial | SECURITY.md holds 'security/advisories/new': True | product feedback only |
| NIST AI 100-1 | GOVERN 5.2 | met | dev/programme/RULINGS.md holds 'outside': True |  |
| NIST AI 100-1 | GOVERN 6.1 | partial | NOTICE holds 'Copyright': True | upstream code only; no model vendor terms |
| NIST AI 100-1 | GOVERN 6.2 | gap | /(vendor\|provider\|model) (outage\|fallback)/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-1.1-001 | gap | /legal requirement/ in no policy file | no legal or licence position for generated code |
| NIST AI 600-1 | GV-1.2-001 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.2-002 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.3-001 | gap | /risk tier/ in no policy file | no risk tiers |
| NIST AI 600-1 | GV-1.3-002 | partial | dev/governance/roles/orchestrator.md holds '`gate` passed at the head': True | go/no-go stated, bypassed in 88 merges; D11-s2-01 |
| NIST AI 600-1 | GV-1.3-003 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.3-004 | n/a | judged from the criterion's text | organisation with staff, contracts or outside stakeholders; one owner here |
| NIST AI 600-1 | GV-1.3-005 | gap | /risk hierarchy\|risk register/ in no policy file | no register of process AI risks |
| NIST AI 600-1 | GV-1.3-006 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.3-007 | gap | /halt (all\|every)\|stop every seat\|stop all seats/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-1.4-001 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.4-002 | gap | /acceptable use/ in no policy file | no acceptable-use text |
| NIST AI 600-1 | GV-1.5-001 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.5-002 | gap | /after.action\|seat incident/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-1.5-003 | partial | CLAUDE.md holds 'dev/audit/README.md': True | evidence kept in rounds and archive tags; no retention period |
| NIST AI 600-1 | GV-1.6-001 | gap | /(model\|AI system) inventory/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-1.6-002 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-1.6-003 | partial | tools/audit/seat/token_ledger.py holds 'model=M': True | model tier per seat; no version, known issues or data entries |
| NIST AI 600-1 | GV-1.7-001 | gap | /halt (all\|every)\|stop every seat\|stop all seats/ in no policy file | stop is per seat; D11-s2-05 |
| NIST AI 600-1 | GV-1.7-002 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-2.1-001 | gap | /seat incident\|incident report/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-2.1-002 | n/a | judged from the criterion's text | organisation with staff, contracts or outside stakeholders; one owner here |
| NIST AI 600-1 | GV-2.1-003 | gap | /incident response/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-2.1-004 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-2.1-005 | n/a | judged from the criterion's text | organisation with staff, contracts or outside stakeholders; one owner here |
| NIST AI 600-1 | GV-3.2-001 | partial | dev/governance/roles/verifier.md holds 'verifier': True | independent of the finder; same vendor |
| NIST AI 600-1 | GV-3.2-002 | met | CLAUDE.md holds 'Role contracts': True |  |
| NIST AI 600-1 | GV-3.2-003 | gap | /acceptable use/ in no policy file | as GV-1.4-002 |
| NIST AI 600-1 | GV-3.2-004 | gap | /recourse/ in no policy file | issues are the only channel |
| NIST AI 600-1 | GV-3.2-005 | gap | /threat model/ in no policy file | no threat model of the seats; D11-s2-04 |
| NIST AI 600-1 | GV-4.1-001 | partial | dev/governance/decisions/0018-objective-function.md holds 'tokens_per_change': True | process measured every round; explainability not addressed |
| NIST AI 600-1 | GV-4.1-002 | met | dev/governance/roles/COMMON.md holds 'The denominator': True |  |
| NIST AI 600-1 | GV-4.1-003 | met | dev/governance/roles/orchestrator.md holds 'Before you merge': True |  |
| NIST AI 600-1 | GV-4.2-001 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-4.2-002 | met | dev/governance/dimensions/D11.md holds 'OWASP Top 10': True |  |
| NIST AI 600-1 | GV-4.2-003 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-4.3-001 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-4.3-002 | gap | /seat incident\|incident report/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-4.3-003 | partial | dev/governance/rules/finding-propagation.md holds 'brief': True | inside the programme only |
| NIST AI 600-1 | GV-5.1-001 | partial | SECURITY.md holds 'security/advisories/new': True | product only |
| NIST AI 600-1 | GV-5.1-002 | met | README.md holds 'Written with AI': True |  |
| NIST AI 600-1 | GV-6.1-001 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-6.1-002 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-6.1-003 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-6.1-004 | n/a | judged from the criterion's text | organisation with staff, contracts or outside stakeholders; one owner here |
| NIST AI 600-1 | GV-6.1-005 | gap | /supplier risk/ in no policy file | no supplier assessment |
| NIST AI 600-1 | GV-6.1-006 | n/a | judged from the criterion's text | organisation with staff, contracts or outside stakeholders; one owner here |
| NIST AI 600-1 | GV-6.1-007 | gap | /approved (model\|vendor\|provider)/ in no policy file | no approved-provider list |
| NIST AI 600-1 | GV-6.1-008 | met | dev/governance/decisions/0011-app-authored-identity.md holds 'hpo-author': True |  |
| NIST AI 600-1 | GV-6.1-009 | gap | /due diligence/ in no policy file | none |
| NIST AI 600-1 | GV-6.1-010 | partial | dev/governance/decisions/0017-outside-contributors-are-adopted-on-our-machine.md holds 'adopt': True | admission only |
| NIST AI 600-1 | GV-6.2-001 | gap | /over-reliance/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-6.2-002 | gap | /seat incident\|incident report/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-6.2-003 | gap | /incident response/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-6.2-004 | partial | dev/governance/decisions/0018-objective-function.md holds 'tokens_per_change': True | yield and cost watched, not vendor changes |
| NIST AI 600-1 | GV-6.2-005 | n/a | judged from the criterion's text | model developer or deployer action; this process only uses hosted models |
| NIST AI 600-1 | GV-6.2-006 | gap | /(vendor\|provider\|model) (outage\|fallback)/ in no policy file | D11-s2-05 |
| NIST AI 600-1 | GV-6.2-007 | n/a | judged from the criterion's text | organisation with staff, contracts or outside stakeholders; one owner here |
| OWASP LLM 2026 | LLM01 Prompt Injection | gap | CLAUDE.md states the rule=False; roles=18 without it=14 | D11-s2-04 |
| OWASP LLM 2026 | LLM02 Sensitive Information Disclosure | met | CLAUDE.md holds 'Opinions are private data': True |  |
| OWASP LLM 2026 | LLM03 Excessive Agency | gap | ruleset-toggle tool in tree=True | an agent holds owner admin rights and can switch the ruleset off; D11-s2-01 |
| OWASP LLM 2026 | LLM04 Supply Chain | partial | external uses=159 not by SHA=0; hassfest image without tag=2 | as Pinned-Dependencies |
| OWASP LLM 2026 | LLM05 Data and Model Poisoning | n/a | judged from the criterion's text | no training or fine-tuning |
| OWASP LLM 2026 | LLM06 Unbounded Consumption | partial | tools/audit/seat/token_ledger.py holds 'usage': True | measured, no cap per seat |
| OWASP LLM 2026 | LLM07 Misinformation | partial | dev/governance/roles/COMMON.md holds 'An argument is not a finding': True | held for findings; bodies claimed reviews no record holds, D11-s2-02 |
| OWASP LLM 2026 | LLM08 Hidden Context Exposure | met | CLAUDE.md holds 'SEAT-BLOCK.md': True |  |
| OWASP LLM 2026 | LLM09 Vector and Embedding Weaknesses | n/a | judged from the criterion's text | no vector store |
| OWASP LLM 2026 | LLM10 Improper Output Handling | met | pull_request_target=1 of which check out the head=0; untrusted text in run lines=0 |  |
| ISO/IEC 42001 | continual improvement | not reached | judged from the criterion's text | www.iso.org refuses automated reads |

## Mechanism inventory

D11.M1 belongs to another seat. This report uses three mechanisms: ruleset 23698884 (refuses a merge without `gate` and an approval; control: the rule evaluations of the 93 green merges), `app_approve.sh` (refuses without a verdict; not on the tvofi path), `policy_lint.mjs --stats` (reports, refuses nothing).

## Ranked changes

Costs are lines of policy or code, not measured time.

1. A post-merge check of the rule suite and receipt for each push to main (01): Scorecard Branch-Protection and CI-Tests, NIST GV-1.3-002. One instrument, no policy line.
2. The verdict check on the owner-mode approval (02): Scorecard Code-Review, GOVERN 3.2. One refusal, no policy line.
3. Three rulings carried into the contracts (03): about 6 lines of policy, and 3 entries leave RULINGS.md.
4. The data rule in CLAUDE.md (04): OWASP LLM01. 2 lines, against a cap with little room.
5. Citations over decisions (07), a rulings growth check (06), the seat-incident section (05).

6. The critical path derived when read (08): one function, and one file leaves the tree.
7. `files` entries resolved by brief_lint (09): one check. 0001 status (10): one line.

Mechanise first: 01, 02, 06 and 07 are checks. 03, 04 and 05 are texts a script cannot decide.

## Non-findings

- No ungated merge after v12.0.0: 0 of 6 merges after 2026-12-31T10:04Z (`python3 dev/audit/rounds/round13/D11/s2/gate_at_merge.py --prs $HOME/work/prs --suites $HOME/work/suites.json --repo $REPO`)
- 71 of the 88 ungated merges left a receipt naming the merged head, 70 of them stating PASS: 71 / 70 (`python3 dev/audit/rounds/round13/D11/s2/receipts.py --prs $HOME/work/prs --suites $HOME/work/suites.json --repo $REPO`)
- Workflows: external actions pinned by SHA, top-level permissions least, no head checkout under pull_request_target, no untrusted text in run lines: 159 uses, 0 unpinned; 22 workflows, 0 top-level writes; 0; 0 (`python3 dev/audit/rounds/round13/D11/s2/standards.py --api $HOME/work/api --prs $HOME/work/prs`)
- Releases are attested (SLSA Build L2): 5 of the last 5 releases carry *.sigstore.json; v12.0.0 zip has 1 attestation at GitHub (`python3 dev/audit/rounds/round13/D11/s2/standards.py --api $HOME/work/api --prs $HOME/work/prs`)
- policy_lint.mjs is clean: 0 errors across 58 files, rc 0 (`node tools/policy/policy_lint.mjs`)
- Sizes are within cap plus band: corpus 70436/71988, always-loaded 3614/3849, fixer 6266/6352 tokens (`node tools/policy/policy_lint.mjs --budgets`)
- The policy corpus shrank over the window: +743 -922 lines (`git diff --numstat 8178ae9f36 9b111749ab -- <corpus>`)
- Each friction key at threshold has an open issue; root-cause records exist for its family: ci-red #3656, class-open #3313, harness #4978, head-moved #3961, other #3369, all open (`node tools/policy/policy_lint.mjs --stats --since 8178ae9f36`)
- Near-duplicate mandates in live policy: 19 pairs, 1 outside decision records and criteria headers (designer.md:20 and RULINGS.md:510, in D11-s2-06) (`python3 dev/audit/rounds/round13/D11/s2/duplicates.py`)
- Generated rule copies match their sources: rc 0 (`node tools/policy/rules_sync.mjs --check`)
- Disposition line or row per merge: 207 of 213 (`python3 dev/audit/rounds/round13/D11/s2/conformance.py --prs $HOME/work/prs --record $HOME/work/record.json --repo $REPO`)

- Handover: branch heads and tokens hold: 12 of 12 named branches at the stated commit; 296 of 316 tokens resolve; the other 20 are shell syntax, placeholders, two upstream commits, and the two mockups the text itself says are not in the tree (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s2/staleness.py --repo $REPO`)
- Handover: rulesets as stated: main-protect 0 bypass actors; the three named rulesets active (`gh api repos/tvofi/heatpump_optimizer/rulesets/<id>`)
- Handover: the owed edit to the docstring of tests/typing_ruler.py is still owed, as it says: 1 line (`grep -n 'which no gate lane has' tests/typing_ruler.py`)
- Paths cited by roster groups resolve, at the tree or at the commit the group names: 456 of 471; the 15 others are 6 strings.js or translations/*.js spellings (D11-s2-09 and its history notes), 2 README names without extension, 4 round 12 files cited without a commit, 2 files deleted since, 1 output not yet written (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s2/staleness.py --repo $REPO`)
- The plan page is a dated record: its dead paths mislead no step in force: 62 of 143 cited paths gone; the page says it was written 2026-09-03 and the handover calls its table frozen (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s2/staleness.py --repo $REPO`)
- Fixes carry tests (OpenSSF regression_tests_added50): 104 of 108 fix merges that change product code (`python3 dev/audit/rounds/round13/D11/s2/fix_tests.py --repo $REPO`)

## Leads

- brief_lint exits 1 on the roster on main with 2 errors (harness/M5_pin.py in R12-LEDGERED-SURVIVORS, VERDICT.md in R12-SIMPLIFY-P05); part of the refs they cite may only be missing from this clone

## Unfinished

- host blocked (www.bestpractices.dev, genai.owasp.org, www.iso.org): the current text of each public standard (OpenSSF Scorecard, SLSA, OpenSSF Best Practices, NIST AI 100-1 and 600-1, OWASP Top 10 for LLM Applications, ISO/IEC 42001) and the score against it
- host blocked (api.securityscorecards.dev): the published Scorecard result; the ten checks were evaluated by hand
- ISO/IEC 42001 continual improvement: obstacle: www.iso.org is blocked from this box and refuses automated reads; the task forbids trying it or answering from memory

## Exposure

GitHub records of the 213 merged pull requests (bodies, comments, reviews, check runs), rule suites, rulesets, releases, record issue #3394, titles of recurring-friction and two closed [D11] issues, review and receipt refs on origin including the programme's late reviews of 2026-12-30; RULINGS.md, HANDOVER.md, decisions.

Part 2 read raw.githubusercontent.com (criteria.yml, en.yml of the badge project), the plan page, the round 13 roster and its branch on origin.

## Harnesses

- `dev/audit/rounds/round13/D11/s2/staleness.py`
- `dev/audit/rounds/round13/D11/s2/roster_files.py`
- `dev/audit/rounds/round13/D11/s2/fix_tests.py`

- `dev/audit/rounds/round13/D11/s2/fetch_prs.py`
- `dev/audit/rounds/round13/D11/s2/conformance.py`
- `dev/audit/rounds/round13/D11/s2/gate_at_merge.py`
- `dev/audit/rounds/round13/D11/s2/receipts.py`
- `dev/audit/rounds/round13/D11/s2/unreviewed.py`
- `dev/audit/rounds/round13/D11/s2/duplicates.py`
- `dev/audit/rounds/round13/D11/s2/divergence.py`
- `dev/audit/rounds/round13/D11/s2/retired_path.py`
- `dev/audit/rounds/round13/D11/s2/standards.py`
- `dev/audit/rounds/round13/D11/s2/enumerate.py`
