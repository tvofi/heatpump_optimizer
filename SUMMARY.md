STATUS: FINAL

# R12 pre-intake judge, dimension D11

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Input: refs/heads/r12pre/find/D11-k1 (10), -k2 (29), -k3 (33) = 72 findings; verdicts from refs/heads/r12pre/verify/D11-L1, -L2, -L3 (L1 72 confirm; L2 72 confirm; L3 71 confirm, 1 refute).

## Rulings
- real: 69, filed as 52 issues (critical 1, high 3, medium 27, low 21). The issues are in issues.jsonl and the per-finding rulings in JUDGE.json.
- duplicate: 2.
  - D11-k2-24 duplicates D13's "[D13] policy_lint --stats prints no histogram when one stamp subject ends (#N)". It is the same stamp commit and the same window abort.
  - D11-k2-28 duplicates D6's "[D6] dev/programme/plan-2026-09-open-issues.md cites 29 moved paths and stale counts". It is the same wave-roster citations in the same file.
- void: 1. D11-k2-9's claimed CI reach does not exist at the baseline. has_merge_verdict is consulted only behind priority_cancel, which is false in dev/audit/config/ci_priority.json, and ci.yml calls `run`, not `sweep --priority`.
- Security or privacy findings dropped by the judge: 0. The finders held 6 locally and never pushed them.

## Grouping (one owning seam, one fix)
- k2-7 + k2-10 + k3-9 + k3-8: the ruleset-toggle admin merge path, agy_cloud_admin_merge.py (critical).
- k1-3 + k3-1 + k1-1: .github/CODEOWNERS ownership gaps. COMMON.md and the ratchet graders have no owner.
- k2-13 + k2-15: restatements in the steward skill.
- k2-16..k2-21: agreeing duplicated mandates.
- k2-14 + k2-27: decision records stale against the tree.
- k2-3 + k2-8: the release zip has no provenance.
- k1-4 + k3-2 + k3-3 + k3-4: policy_lint passes and classes that policy_lint_mutants does not cover.
- k1-8 + k1-9: refusals in the App-identity shell tools are asserted by exit status only.
- Every other finding is one issue.
- k2-29 partly overlaps D6's HANDOVER issue: the closeout trap is in both. The D11 issue covers the five traps D6 does not.
- k3-13 is not a duplicate of D14's ci_probe cancel issue. D14 reports a guard that is absent; k3-13 reports guards that exist but have no test.

## Judge re-runs (detached worktree at the baseline, load1 0.16-0.40; every metric is a count or an exit status)
All of these reproduced. In each, the perturbation moved the reading in the stated direction and the null control held.
- k3-9 admin_merge arms: 1/1 before, 0/0 after; the null arm read 0/0.
- k2-10 conformance: 80/116 at baseline. The gate:4154 perturbation read 79/116, and the gate:4339 null read 80/116.
- k2-11 conformance: 41/91.
- k1-1 G1_1.sh: grader_edit_owner_gated=0, and the brg control fired.
- k3-1 policy_owner_gap: 1 at baseline, 0 under the perturbation, 11 under the null.
- k2-5 mandate_selfgrant: 109/2 at baseline, 0/0 under the perturbation; null 1 in both arms; thread_factor 1.000.
- k3-20 tmp_paths: 0 refused at baseline, 14 with the pathspec widened. The finder reported 16, because it also counted its control plant.
- k2-9 was re-read at the code. It is void (see above).

The other confirmed findings were not re-run. For each of them, all three lenses reproduced the reading and saw it move.

## Severity changes from the finders
- k2-5: high to medium. RULINGS.md records that the owner directed the mandate posting, so no unauthorised approval is shown. The defect is that the gate cannot tell who wrote the mandate text.
- k2-13: high to medium.
- k2-14, k2-15, k2-22: medium to low.
- k1-8: medium to low.
- k3-21: medium to low.
- k3-31: medium to low.
- k3-8 is filed inside the critical issue. On its own it is medium.
- The reasons for each change are in the issue bodies and in JUDGE.json.

## Not done
- The API-only accountability.py was not re-run (it needs the window fetch). k2-7's reading rests on three verifier reproductions and the finder's parent re-run.
- Ruleset history and bypass_actors are unreadable with this token, so the toggle windows for the critical issue are inferred, not observed.
