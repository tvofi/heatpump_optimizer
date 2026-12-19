STATUS: READY

Issue: #4596 (D11-k2-11). Branch: prework/r12/4596.
Base SHA (origin/main at branch time): 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
Head SHA measured (code head; this file's commit sits on top of it): 0746ef50c2bddf59feb9abe2a21b19498033a487
Measured: 2026-12-19, roughly 20:20 to 21:10 UTC, on Linux.

## What still reproduces at origin/main

The finding's harness counts merges that were already made, so it reproduces exactly at any tree:
`PYTHONPATH=tests/hastub python3 $EXPORT/dev/audit/rounds/round12/D11/s2/conformance.py`
(EXPORT = `git archive 0f7fc846b1238a82205ecfac5ff90f0b62ce3dc5` of refs/heads/r12pre/find/D11-k2;
conformance.py sha1 9aea3c46f83b23d68031b69609600d3f4381c803), run from a checkout of the base:
`RESULT verdict_merge_at_head=41/91`, `verdict_merge_at_head_any_channel=76/91`,
`verdict_merge_at_head_any_channel_or_carry=91/91`. Same result at the head: no fix can move
a count of past merges.

The cause that is still live at the base: `tools/audit/seat/agy_cloud_admin_merge.py`
(the merge that turns the ruleset off and back on), in `verify_verdict`, accepted a merge verdict read only from
`refs/heads/verdict/<pr>`'s VERDICT.md. Nothing authenticates who wrote that commit. The path never read the
approver App's comment. No commit between the issue's baseline 20d2f3a9 and the base touched
tools/pr, bus.sh, cloud_relay.sh or the merge tools (`git diff --stat 20d2f3a9e583 346ae68de9 -- tools/pr
tools/audit/seat/bus.sh tools/audit/seat/cloud_relay.sh` is empty).

## The fix

- `proof_watch.newest_app_verdict(comments, allow)`: a pure function implementing app_approve.sh's own
  comment filter (an allowlisted login, user type Bot AND the allowlisted id; the first line starts
  `Fix review:` in any case; the newest by created_at, then id). `ProofWatch.verdict_comment` now calls it in
  place of its own copy of that filter, so the duplicate is gone.
- `agy_cloud_admin_merge.verify_app_verdict`: before the ruleset is touched, it refuses unless the approver
  App's newest `Fix review:` comment parses (via `proof_watch.parse_verdict`) as `merge <reviewed>`, where
  `<reviewed>` is the head named by the verdict ref. The identity comes from `proof_watch.verdict_allowlist`
  over `tools/pr/app_approve.sh`, which refuses (fails closed) when it cannot be read. An unreadable comments
  page also refuses. `verify_verdict` now takes `repo` as a required argument.
- Alternatives considered and not taken:
  - Running `app_approve.sh --dry-run`: it refuses code-owned pull requests and missing App key files,
    which is not this path's question.
  - Retiring the toggle path: it is cited in RULINGS.md (the owner's rulings), so retiring it is the owner's
    decision, not a fixer's.
  - Signed verdict refs: that is a redesign of the bus.sh ref channel.

## Harness before/after

The finding's harness reads 41/91 at both ends: it counts history (fixer.md step 3). Companion harness:
`dev/audit/harnesses/r12_4596_admin_merge_verdict.py` (sha1 5cbc4ef45a54d88c571eab3af2459ecfbc1089e7). It
drives the tree's own `verify_verdict` over the same cache. Its input set: the non-exempt merges, by
conformance.py's own exemption tables, whose `refs/verdict/<n>` history holds `Fix review: merge <merged head>`.

    python3 -I dev/audit/harnesses/r12_4596_admin_merge_verdict.py --tree <T> \
      --cache $EXPORT/dev/audit/rounds/round12/D11/s2/cache --conformance $EXPORT/dev/audit/rounds/round12/D11/s2/conformance.py

| tree | ref_verdict_at_head | admitted | admitted_without_app_verdict | refused_with_app_verdict (null control) |
|---|---|---|---|---|
| base 346ae68de9 | 59 | 59/59 | 18/59 | 0/59 |
| head 31272ffa4c (code; later commits add only the harness and its closures entry) | 59 | 41/59 | 0/59 | 0/59 |

Perturbation: in a copy of the cache, the one App `Fix review: merge <head>` comment on #4154 was given user id 1.
- Base: admitted_without_app_verdict went from 18 to 19, and admitted stayed 59/59.
- Head: admitted went from 41 to 40, and admitted_without_app_verdict stayed 0.

The harness moves under its own perturbation.

## PROOF lines (mutant_run.py --probe --diff 346ae68de9...HEAD)

The killing check is the script's own self-test: `--cmd 'python3 -I tools/audit/seat/agy_cloud_admin_merge.py --self-test'`,
or `--cmd 'python3 -I tools/audit/seat/proof_watch.py --self-test'` for the two proof_watch.py lines.

    PROOF tools/audit/seat/agy_cloud_admin_merge.py:220 LINE_REVERT: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/agy_cloud_admin_merge.py:131 CALL_DEL: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/agy_cloud_admin_merge.py:99 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/agy_cloud_admin_merge.py:102 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/agy_cloud_admin_merge.py:105 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/agy_cloud_admin_merge.py:108 GUARD_OFF: killed by tools/audit/seat/agy_cloud_admin_merge.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/proof_watch.py:302 LINE_REVERT: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit
    PROOF tools/audit/seat/proof_watch.py:308 GUARD_OFF: killed by tools/audit/seat/proof_watch.py, which the diff changed; green on the head and on an inert edit

Failing test first: commit a75dcc82d0 adds the 1c cases. On that commit the self-test reports 6 FAIL lines
(a ref-only verdict merges), then raises a TypeError. It reports 26 checks with 0 failed at the head.
Self-tests: agy_cloud_admin_merge 26 checks, 0 failed; proof_watch 56 checks, 0 failed.

## Every merge path (step 8)

The rule: `git grep -n -E '"gh", "pr", "merge"|gh pr merge|pulls/[^"]*/merge"' -- tools .github ':!*.md'`, minus
self-test, fake and comment lines. Each production call site and its disposition:
- `agy_cloud_admin_merge.py` (`gh pr merge`): closed in this diff.
- `merge_train.py` (`land`, and `sweep_bots` for the record PR): step 6 runs `app_approve.sh`, which checks the
  App verdict (line 589) before the code-owned refusal (line 740). The mandate approval fires only on that
  code-owned line, so the App verdict check has already passed. The record PR is exempt (nightly.yml predicate).
  Already guarded.
- `merge_pr.sh`: it posts the App verdict via `app_comment.sh` (exiting on failure) before either the owner
  approval or `app_approve.sh`. Already guarded.
- `.github/workflows/nightly.yml` REST merge: record/autofix, exempt (conformance.py EXEMPT_VERDICT_REFS).
- `.github/workflows/dependabot-automerge.yml`: exempt (EXEMPT_VERDICT_AUTHORS).

Residual, which no code can close: REST does not record who pushed a verdict ref. After this diff, no tool
admits a merge on such a ref alone.

## Tests run (PYTHONPATH=tests/hastub, at the code head)

- Scoped gate (`tests/closure.py select --diff 346ae68de9`): `MODE: SCOPED -- 2 script(s) run, 41 scoped out`.
  - tests/doc_claims.py: ALL 476 checks PASSED
  - tests/entities.py: ALL 3238 ENTITY CHECKS PASSED
- run_always:
  - tests/closure.py selftest: 118 pins PASSED
  - tests/layout.py: ok
  - tests/harness_headers.py: ALL 112 PASSED
- tests/structure.py: STRUCTURE RATCHET PASSED. No budget was touched or needed.
- `tools/audit/archscore/score.py --diff 346ae68de9`: `Architecture score: dS +0.0000 NULL`.
- `tools/pr/ci_predict.py --base 346ae68de9 --apply-inert`: it applied the harness's INERT READS entry in
  tests/closures.json, then reported "no closures, fast, governance or instrument red predicted".
- governance.yml's self-test grep: `agy_cloud_admin_merge self-test: 26 checks, 0 failed`.

No golden, claim file, VERSION, manifest, RELEASE_NOTES heading, budget or policy file is touched.

## What the round-12 fixer must still do to open the PR

1. Delete this PREWORK.md (a new unclassified tracked file trips tests/entities.py's classification check),
   and merge origin/main if it has moved. Then re-run steps 2–8: the mutant probes, the companion harness at
   both ends, the scoped gate and structure.py.
2. Run `tools/pr/prepr.sh` with `PREPR_SKIP_CLOSURES=1` on the committed tree, with a body built from
   `.github/PULL_REQUEST_TEMPLATE.md`. Put the figures above in `## Figures` with this head and
   `date -u`, and add `Closes #4596`.
3. Push via handoff/<topic> and body_push.sh (`tools/pr/app_push.sh` identity), and hand off to fix review.
4. Have the orchestrator confirm one assumption: the new requirement is already in force under decision 0013
   (verdicts post only as hpo-approver), so the diff enforces it in one more tool and changes no seat's
   duty. If the orchestrator reads it as a policy change, it needs the owner's approval instead.
