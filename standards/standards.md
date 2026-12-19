# D11 step M2: standards scorecard (sub-seat `standards`; OpenSSF Scorecard is owned by another sub-seat)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Window: 116 first-parent merges in (2026-12-12T14:15:42Z, 2026-12-19T14:15:42Z].
Standard texts fetched 2026-12-19 (curl): slsa.dev/spec/v1.2 (build-track-basics, build-requirements; v1.2 is current, and v1.0's levels page was fetched too),
bestpractices.dev/en/criteria/0, NIST.AI.100-1.pdf and NIST.AI.600-1.pdf (nvlpubs), genai.owasp.org LLM01/LLM05/LLM06 (2025).
ISO/IEC 42001 is paywalled (iso.org OBP answered 403). Its clause 10 items are taken from the harmonized-structure wording, as published secondary summaries
render it (see gaps.md).
Universe: `python3 dev/audit/rounds/round12/D11/s2/criteria.py` gives 64 criteria. (d) is also applied per site: `untrusted_sites.py` gives 49 files.
Findings are F1-F5 in findings.jsonl, in file order.

| # | criterion | standard | executed check | result | gap |
|---|---|---|---|---|---|
| S1 | Choose an appropriate build platform | SLSA v1.2 Build | `gh api .../attestations/sha256:<tar of v10.4.22>`: predicate buildType actions.github.io/buildtypes/workflow/v1, runner_environment github-hosted | met (GitHub Actions, hosted) | - |
| S2 | Follow a consistent build process | SLSA v1.2 Build | release.yml: both triggers (tag push and dispatch) run one job; `Refuse a commit that is not on main` and `Refuse a tag whose tree does not carry its version` steps; release-tags-protect ruleset (creation/update/deletion/non_fast_forward on refs/tags/v*) | met | v10.4.3 was completed by hand after its run failed (F4) |
| S3 | Distribute provenance | SLSA v1.2 Build | attestations API per window release: tar subject 21/22 present; zip asset 0/22 (`slsa_asset.py`) | **not met for the installed artefact** | F4 |
| S4 | Provenance Exists (L1) | SLSA v1.2 Build | same; provenance names the tag's `git archive` tar, not heatpump_optimizer.zip | met for the tar subject, not met for the zip | F4 |
| S5 | Provenance Authentic (L2) | SLSA v1.2 Build | attestation bundle is a Sigstore DSSE envelope minted by actions/attest-build-provenance with `id-token: write` | met for the tar subject | zip unattested (F4) |
| S6 | Provenance Unforgeable (L3) | SLSA v1.2 Build | release.yml: the attest step runs in the same job as the user-defined steps (`release`), which holds `id-token: write` for every step | **not met**: the signing credential is reachable from user-defined build steps | next level: attest from an isolated reusable workflow, or slsa-github-generator's builder |
| S7 | Hosted (L2) | SLSA v1.2 Build | provenance runner_environment github-hosted; release author github-actions[bot] in 21/22 window releases | met, except v10.4.3 (asset uploaded by a user account) | F4 |
| S8 | Isolated (L3) | SLSA v1.2 Build | ephemeral GitHub-hosted runner; but no isolation of the signing step from build steps (S6) | not met as a level | as S6 |
| | **Level reached** | | | **Build L2 for the attested tar subject; L0 for the zip users install** | to reach L3: attest the zip, from an isolated (reusable-workflow) signer |
| B1 | repo_public | Badge passing | `gh api repos/tvofi/heatpump_optimizer` gives private=false, visibility public | met | - |
| B2 | repo_track | Badge | git log records author, committer and date for each commit (merge commits are by the GitHub merge actor) | met | - |
| B3 | repo_interim | Badge | 116 merges in one week against 22 releases | met | - |
| B4 | repo_distributed | Badge | git | met | - |
| B5 | version_unique | Badge | `git ls-remote --tags origin`: 225 `vN.N.N` tags (tag refs are unique); stamp.py rule 3 refuses an existing tag | met | - |
| B6 | version_semver | Badge | release.yml's Resolve step refuses a tag that is not `^v\d+\.\d+\.\d+$`; origin has 225 such tags plus 1 `v2.3.0-beta.1` (pre-release form, still SemVer) | met | 11,869 `archive/...` and 1 `audit-round2-evidence` tags share the tag namespace with releases (hygiene) |
| B7 | version_tags | Badge | each window release has its tag (`gh api .../tags`) | met | - |
| B8 | release_notes | Badge | the 22 window release bodies: none empty, none the fallback text, none git-log-shaped; median 933 chars; release.yml refuses a tag with no `## vX` notes section | met | - |
| B9 | release_notes_vulns | Badge | `gh api .../security-advisories` gives [] (no published advisory) | N/A (no publicly known vulnerability) | - |
| B10 | report_process | Badge | has_issues=true; SECURITY.md routes vulnerabilities away from issues | met | - |
| B11 | report_tracker | Badge | 1,100 issues since 2025-12-19 | met | - |
| B12 | report_responses | Badge | issues by accounts other than owner, seat or bot: 14 since 2025-12-19, all from the last 2 months; 14/14 got a response from another account (first response between 21 min and 3 days later) | met (no external reports fall in the 2-12-month window; all recent ones answered) | - |
| B13 | enhancement_responses | Badge | same 14, all closed after a response | met | - |
| B14 | report_archive | Badge | public issue tracker | met | - |
| B15 | vulnerability_report_process | Badge | SECURITY.md exists at the root with the advisory form URL | met | - |
| B16 | vulnerability_report_private | Badge | `gh api .../private-vulnerability-reporting` gives enabled=true; SECURITY.md names the private form | met | - |
| B17 | vulnerability_report_response | Badge | the received advisories cannot be read without admin; SECURITY.md says "no response time is promised" | **unknown** (not checkable from this seat) | the policy does not commit to the badge's 14 days |
| B18 | test | Badge | tests/ (FLOSS, in repo); tests/README.md (461 lines) documents how to run them; ci.yml runs them | met | - |
| B19 | test_invocation | Badge (SHOULD) | no pytest/unittest config (`ls pytest.ini pyproject.toml setup.cfg`: none); tests run as `python3 tests/<x>.py` / tests/run.sh | **SHOULD not met** | not a standard Python test invocation; low |
| B20 | test_most | Badge (SUGGESTED) | tests/coverage_ratchet.py runs as the coverage-ratchet job, which stamp.py rule 2 requires | met | - |
| B21 | test_continuous_integration | Badge (SUGGESTED) | ci.yml `on: pull_request` / push / merge_group | met | - |
| B22 | test_policy | Badge | fixer.md step 2 "Failing test first"; tests/README.md | met | - |
| B23 | tests_are_added | Badge | window merges touching custom_components/heatpump_optimizer/*.py: 59; of those touching tests/: 59 | met (59/59) | - |
| B24 | tests_documented_added | Badge (SUGGESTED) | PULL_REQUEST_TEMPLATE.md headings: Head, Mutation proof, Null control, Figures, Red checks, Forward-carry, Friction, Contribution licence (no Tests heading; "Mutation proof" carries it) | met in effect | no CONTRIBUTING.md; the instruction lives in role contracts, which an outside contributor does not load |
| N1 | GOVERN 1.1 legal/regulatory | NIST AI 100-1 | LICENSE/NOTICE in the tree and in the release zip (release.yml check step); DX0 (privacy) dimension exists | partially met | no record of AI-specific legal requirements (for example licensing of model-generated code) |
| N2 | GOVERN 1.2 trustworthy characteristics in policy | NIST AI 100-1 | `ls dev/governance/dimensions`: 20 files (D0-D17, DX0, criteria) | met | - |
| N3 | GOVERN 1.3 risk tolerance sets the RM level | NIST AI 100-1 | severity scales in COMMON.md and D11.md; ratchets in tests/structure_budgets.json | met | - |
| N4 | GOVERN 1.4 transparent policies/controls | NIST AI 100-1 | policy set in tree, policy_lint, code-owner review rule (ruleset 23698884 require_code_owner_review=true) | met on paper; see N12 | F1, F2 |
| N5 | GOVERN 1.5 ongoing monitoring, periodic review, frequency | NIST AI 100-1 / 600-1 GV-1.5-001 (after-action review) | audit rounds (D11/D13 every round); 201 records in dev/audit/rca | met | - |
| N6 | GOVERN 1.6 inventory of AI systems | NIST AI 100-1 / 600-1 GV-1.6 | grep dev/governance for an inventory of seat harnesses/models: none (AGENTS.md names harnesses; orchestrator.md:126 picks "the cheapest model") | **not met** | no record of which model/harness ran which seat on which PR |
| N7 | GOVERN 1.7 decommissioning | NIST AI 100-1 | retired roles/skills marked (standing-tick.md, standing-roster.md "retired"; skills audit-fix/audit-wave "RETIRED") | met | - |
| N8 | GOVERN 2.1 roles and responsibilities documented | NIST AI 100-1 / 600-1 GV-2.1 | `ls dev/governance/roles`: 18 contracts; CLAUDE.md role table | met | identity of role holders not provable (F2) |
| N9 | GOVERN 2.2 training | NIST AI 100-1 | harness auto-loads CLAUDE.md and `.claude/rules` by path glob; rules_sync --check in governance.yml | met (as the LLM-seat equivalent) | - |
| N10 | GOVERN 2.3 leadership takes responsibility | NIST AI 100-1 | policy changes need the owner's approving review (code-owner rule); but 109 window owner-account approvals were posted by agents under mandates an agent posted (`mandate_selfgrant.py`) | **partially met** | F1 |
| N11 | GOVERN 3.1 diverse team | NIST AI 100-1 | multiple harnesses (Claude Code, Cursor, ZCode/Codex via AGENTS.md); one human | partially met | N/A-ish for a one-person project |
| N12 | GOVERN 3.2 human-AI roles and oversight defined | NIST AI 100-1 / 600-1 GV-3.2 | `accountability.py`: provably_distinct_principal=0/116; zero_approval_merges=8 (6 with red gate); `mandate_selfgrant.py`: 109 approvals rest on agent-posted grants | **not met as provable from records** | F1, F2, F3 |
| N13 | GOVERN 4.1 safety-first / critical thinking | NIST AI 100-1 | adversarial fix-review and judge contracts (a void rule for unmoved harnesses) | met | - |
| N14 | GOVERN 4.2 risks/impacts documented | NIST AI 100-1 / 600-1 GV-4.2 | dimension briefs, findings register, DX0 channel | met | - |
| N15 | GOVERN 4.3 testing, incident identification, information sharing | NIST AI 100-1 / 600-1 GV-4.3-002 | defect-root-cause.md (cause, process state a-d, countermeasure); 201 rca records; #3394 record issue | met | - |
| N16 | GOVERN 5.1 external feedback | NIST AI 100-1 | 14/14 external issues answered (B12) | met | - |
| N17 | GOVERN 5.2 adjudicated feedback incorporated | NIST AI 100-1 | proposal-triage.md, judge.md, RULINGS.md | met | - |
| N18 | GOVERN 6.1 third-party risk (incl. IP) | NIST AI 100-1 / 600-1 GV-6.1 | Dependabot + pinned actions (`uses:` pinned by SHA in release.yml); LICENSE/NOTICE; no record covering third-party AI vendors | partially met | AI-vendor terms and data-flow not recorded |
| N19 | GOVERN 6.2 contingency for third-party failures | NIST AI 100-1 / 600-1 GV-6.2 | decision 0011 (the seat account's spam flag led to an App identity); fail-soft paths in dependabot-automerge | met | - |
| I1 | 10.1 continual improvement | ISO/IEC 42001 | D11's own improvement half; ratchets only move down (structure.py) | met | - |
| I2 | 10.2 a) control and correct | ISO/IEC 42001 | ci-autofix jobs; hotfix path; stamp rule refusals | met | - |
| I3 | 10.2 a) deal with consequences | ISO/IEC 42001 | release.yml refuses an off-main or unstamped tag; drafts unpublished on asset failure | met | v10.4.3 published by hand after the guard failed (F4) |
| I4 | 10.2 b) review the nonconformity | ISO/IEC 42001 | root-cause.md seat; 201 rca records | met | - |
| I5 | 10.2 b) determine causes | ISO/IEC 42001 | defect-root-cause.md "process root cause" states (a)-(d) | met | - |
| I6 | 10.2 b) similar nonconformities exist or could occur | ISO/IEC 42001 | COMMON.md: a finding states the property plus the enumerating rule; bugclasses.json fold | met | - |
| I7 | 10.2 c) implement action | ISO/IEC 42001 | "a countermeasure is a change like any other" (defect-root-cause.md step 5) | met | - |
| I8 | 10.2 d) review effectiveness | ISO/IEC 42001 | recurrence counted by `policy_lint.mjs --stats` and the third-instance rule; 165/201 rca records mention recurrence or effectiveness (grep) | partially met | no per-countermeasure effectiveness re-measurement is required at a fixed time |
| I9 | 10.2 e) change the management system | ISO/IEC 42001 | 18 window merges touch dev/governance, CLAUDE.md or .claude/rules | met | - |
| I10 | 10.2 documented information | ISO/IEC 42001 | rca records, decisions (`ls dev/governance/decisions`), RULINGS.md | met | - |
| O1 | LLM01 prompt injection: segregate external content, least privilege, human approval for high-risk actions | OWASP LLM Top 10 2025 | 49 files read untrusted text (`untrusted_sites.py`); each examined (nonfindings.md, section O) | **gap**: grant text authored by an agent is obeyed (F1); comment text is taken as a verdict with no author check (F5) | F1, F5 |
| O2 | LLM05 improper output handling: context-aware encoding, no untrusted text in shell | OWASP 2025 | 57 untrusted `${{ }}` expressions in workflows; 0 reach a `run:` line except 3 `inputs.*` that prelude.py computes from fixed lane names; no `shell=True` on untrusted text in the surface; record_row.row_line flattens newlines and pipes; build_docs escapes titles | met | - |
| O3 | LLM06 excessive agency: minimize permissions, human approval, complete mediation | OWASP 2025 | seats hold the owner's token and both App keys (decision 0011; merge_pr.sh owner mode); agy_cloud_admin_merge.py turns off the ruleset on the strength of branch files it does not authenticate (8 merges, 0 approvals, 6 red gate) | **not met** | F1, F2, F3 |

## Ranked changes (standard moved, cost)

1. Retire agy_cloud_admin_merge's disable-merge-restore path, and carry the Cloud CI receipt as a required status check instead (moves O3, N12, critical F3). Cost: one status-posting step, about 0 s per merge on the normal path; deletes about 400 lines.
2. Refuse an agent-declared mandate in budget_raise_gate.mandate_state (moves O1/O3, N10, F1). Cost: one predicate line plus a self-test arm; 0 s per merge.
3. Keep seats off the owner's credential: approve only through Apps the owner alone holds, or a GitHub Environment reviewer step (moves N12/F2). Cost: process change; one owner click per code-owned merge.
4. Attest the zip and move the attest steps before publish (moves SLSA S3/S4 to L1/L2 for the installed artefact, F4). Cost: about 5 lines; about 10 s per release. For L3, sign from a reusable workflow (about 30 lines).
5. Author-check the verdict word in cancel_superseded (moves O1, F5). Cost: 1 line; 0 s.
6. Record a seat/model inventory per PR, for example a `Seat:` trailer that pr-contract checks (moves N6). Cost: 1 body line per PR plus a lint class.
