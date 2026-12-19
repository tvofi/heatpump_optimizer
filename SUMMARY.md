STATUS: FINAL
# D11 slice 2 of 3 — seat D11-s2 (method steps M2 standards scorecard, M3 structure health)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (detached worktrees). Slice rule: scopes.json D11 `seats` {s1,s2,s3}; index 1 (s2) has remainder k-1=1, so this seat owns s2 = steps M2+M3 over every universe file.
Cells: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e5 --seat D11-s2` prints universe=1719 (file x M2+M3); all are inside the measurements below (they range over the whole universe), examined=1719 at the file level.
Merge window: first-parent merges on main in (2026-12-12T14:15:42Z, 2026-12-19T14:15:42Z] = 116 (`git log --first-parent --merges --since=2026-12-12T14:15:42Z --format=%H 20d2f3a9e5`). The PR set from `/commits/<sha>/pulls` equals the set parsed from merge subjects (set difference 0 both ways, api_failures=0).

## Findings: 29 (findings.jsonl)
Severity: 2 critical, 3 high, 7 medium, 17 low. Every harness was run at baseline and under its perturbation by the sub-seat, and both readings are quoted in each record. The parent seat re-ran D11-k2-10 (ruleset_met_at_merge 80/116, then 79/116 under `--perturb gate:4154`) and D11-k2-7 (zero_approval_merges=8, zero_approval_red_gate=6). The `related` field marks overlapping findings: 10/7/2 are the ruleset-off/bypass merge path, and 11/6 are reviewer≠author not provable from GitHub records. The judge may merge them.
Harnesses are at dev/audit/rounds/round12/D11/s2/ in this tree. To run one, overlay this tree on the baseline and run it from the root. The cached API JSON is alongside: conformance `cache/` (slimmed), scorecard `data/`, standards `raw/`.

| id | sev | step | claim (short) |
|---|---|---|---|
| 1-4 | low | M2 | Scorecard: Token-Permissions 0 (top-level write grants), Code-Review 0 (11/30 commits without PR; the stamp.py "only bypass" claim is contradicted), Signed-Releases 0 (the installed zip has no provenance), Branch-Protection 4 (strict checks and last-push approval are off) |
| 5 | high | M2 | budget_raise_gate.py mandate_state accepts a mandate whose body says an agent posted it; 109 window approvals rest on two such mandates |
| 6 | medium | M2 | NIST GOVERN 2.1/3.2: 0/116 merges have an approval from a principal no seat tool can post as |
| 7 | critical | M2 | 8/116 merges had no APPROVED review; 6 of them had no green gate at head (ruleset-off admin merge path) |
| 8 | low | M2 | SLSA: the installed zip is unattested (L0); the tar is at L2; v10.4.3 is unattested |
| 9 | low | M2 | cancel_superseded.has_merge_verdict accepts a verdict from any account |
| 10 | critical | M3 | 36/116 merges landed with main-protect-checks unmet; the substitute record is not required by anything on GitHub (4 lack it) |
| 11 | high | M3 | "verdict from a seat other than author" is provable from GitHub records for 41/91 |
| 12 | medium | M3 | #3394 disposition line present for 82/116; the record and self-test-absorb merge paths never post one |
| 13 | high | M3 | the red-checks answer rule is stated three times, and the copies diverge (steward SKILL, defect-root-cause.md, fix-review.md) |
| 14 | medium | M3 | CLAUDE.md and decision 0007 name different rulesets for the code-owner rule |
| 15 | medium | M3 | the steward skill restates four mandates owned elsewhere |
| 16-21 | low | M3 | duplicated mandates: gate lease, root-cause product, harness contract, rulings-bind, 20% exemption, "finding names the statement" |
| 22 | medium | M3 | systemic: live decisions and their implementing contracts state rules in full (9 clusters, already drifting) |
| 23 | low | M3 | 7 RULINGS.md entries are now stated in policy (drop candidates) |
| 24 | medium | M3 | the policy_lint window enumerator reads a stamp subject suffix as a PR, which aborts --stats/--record/--sunset |
| 25 | medium | M3 | the recurring-friction detector, run per release window, sees 1/14 recurring ids at the current stamp cadence |
| 26 | low | M3 | 4 recurring friction ids have no RCA record |
| 27 | low | M3 | decisions 0013 and 0018 are stale against the tree |
| 28 | low | M3 | the plan cites rosters at pre-archive paths |
| 29 | low | M3 | 6/7 checkable HANDOVER traps state already-closed defects |

## Items covered (enumerator | universe | examined | not_reached)
- M2 Scorecard checks | `scorecard_checks.py --check all --enumerate` | 10 | 10 | 0 (per-check sub-universes 1424 items, all examined; see scorecard/coverage.json)
- M2 SLSA/Badge/NIST/ISO/OWASP criteria | `criteria.py` | 64 | 64 | 0; untrusted-text sites | `untrusted_sites.py` | 49 | 49 | 0; merges 116 | 116 | 0
- M3 conformance | the window merges via /commits/<sha>/pulls | 116 | 116 | 0
- M3 duplication units | the D11.md text_ledger command | 4141 | 4141 | 0 (378 units are rules_sync copies; 345 candidate pairs judged); rulings entries 98 | 98 | 0 (30309 bytes; first reading)
- M3 caps 63/63; direction merges 116/116 (11 added / 11 deleted, ratio 1.0); recurrence ids 14/14; decisions 18/18; traps 48/48; plan citations 640/640; CLAUDE.md index 115/115; rule sources 10/10
Per-sub-seat coverage.json, nonfindings.md, gaps.md and tables (scorecard.md, standards.md, conformance.md) are in the subdirectories of this commit.

## Non-findings examined
Scorecard: 9 (Pinned-Dependencies 156/156 uses pinned; CI-Tests; SAST; Maintained; Security-Policy; Dangerous-Workflow read against its text: 0 PR-code checkouts, 0 injection sites over 493 steps; and others). Standards: 50/64 criteria met or N/A; 46/49 untrusted-text sites held. Conformance: 8 (enumeration sets agree; no off-grammar verdicts; every owed red was answered wherever the ruleset was in force). Duplication: 345 pairs judged (pointers, headings, index rows, lapsed decisions), with a null control of 0 pairs on a shuffled corpus; for the owner, CLAUDE.md and orchestrator.md section 8 is a deliberate restatement, and it is reported as such with no contradiction found. Health: all 58 per-file caps hold (34 at zero line headroom), caps alive, direction flat, index has no orphans, rules_sync ok.

## Coverage gaps (with reason)
- Scorecard binary not run: no Go, release download refused by proxy (403), and the tool needs GraphQL, which is refused here. The checks were re-implemented from the fetched upstream scoring code.
- Live ruleset bypass_actors read null and the ruleset history endpoint returned 403. A ruleset switch-off cannot be told apart from an admin bypass, so findings 7/10 infer the windows from comments and code.
- ISO/IEC 42001 text is paywalled (403). Clause 10 was scored from the harmonized-structure wording. NIST AI 600-1 actions were folded into their AI 100-1 subcategories (the PDF table did not extract).
- #3394 comments and seat refs were read at fetch time (after the baseline). The verdict-carry check is approximate (91/91 is an upper bound). The code-owner review requirement was not checked per PR.
- 41/48 HANDOVER traps have premises not checkable against the tree (read, not probed); trap 1466 was not traced.
- Duplication recall is limited for multi-sentence paraphrase. The 79 judgement calls had no second reader.
- Leads (no harness): CODEOWNERS lines 50/83 name nonexistent README paths; delivery-status-tracking.md:14 cites the old roster path; stamp.py pr_from_subject likely misreads the same stamp commit as finding 24; the CI lint prints `fatal: Not a valid object name audit-round2-evidence` and continues; decision 0008:85 says GitHub enforces stale-review dismissal, but the live ruleset has it off; the RULINGS "Current mandate" entry is dated to 2026-12-15T12:00Z, so by its own words it has lapsed.

## Exposure
GitHub REST GETs only: rulesets, commits/<sha>/pulls, check-runs, PR reviews/comments, issues/3394 and comments, releases, attestations, seat refs. Standards text was fetched from ossf/scorecard, slsa.dev, bestpractices.dev, NIST and genai.owasp.org. Nothing was written to GitHub except this ref.

DX0 (owner-only, kept local, never pushed): 2 items.
