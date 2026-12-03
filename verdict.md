Fix review: merge 2ea267fa292d996213b3bf5875e27f48690584e7

bus-nonce: 51eecbe0bc335655b5a2ba1427f45866
pending-ci: gate

## Round

Re-review (re-fire). The prior verdict on probe/rev-4026-rev4026- (tip 0f4fbedf5e) reviewed 6cb92c0abbad46b3cdaf426a1237eed110c483ff and blocked `inherited-red` on main's `governance / policy-docs` machinery-ratchet target only. Its code, test and harness checks all passed. This round covers `git diff 6cb92c0abb 2ea267fa29` and whether that block is resolved. The packet was rendered with `--reviewed-head 6cb92c0abb`. It names no prior finding to confirm, because no verdict/<pr> ref carries that head.

## Evidence

- Delta: 2ea267fa29 is a two-parent merge (6cb92c0abb, origin/main 7c9ffb609d). The PR's own three-dot diff is 7 files, +345/-41 at both heads. Diffing the two patches with index lines dropped differs only in two hunk offsets (`@@ -5306` -> `@@ -5426`, `@@ -5385` -> `@@ -5505`), so the PR's content is byte-identical. Everything else in `git diff 6cb92c0abb 2ea267fa29` comes from main (#4012, #4006, the v10.1.16 stamp) (ev/rereview_diff.txt).
- Prior block resolved: `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` at this head prints `ok target nonproduction_merges 452 <= 454 + band 5 (3 merge(s) past anchor 95e30c6d40ec ...)` and exits 0 (ev/machinery_head.txt). #4012's re-anchor cleared it. `governance / policy-docs` is success at this head (job 143840771258).
- RESULT selftest_ci_ratchet_head: 78 checks, 0 failed (ev/ci_ratchet_selftest_head.txt), unchanged from the prior round and the body.
- RESULT selftest_review_packet_head: 140 checks, 0 failed (ev/review_packet_selftest_head.txt), unchanged.
- RESULT census_head: probe_refs=503 probe_only=57 found=20 missed=0 verdict_ref_found=20 verdict_ref_missed=0 (ev/census_head.txt). found/missed match the body and the prior round. probe_refs/probe_only grew 501->503 and 55->57 with the live probe-ref population, which is not a figure of the fix.
- The prior round's mutation results (13 run, 10 killed, 3 survived and dispositioned) carry unchanged, because the PR's own diff is unchanged.
- Merge with main: `git merge-tree --write-tree origin/main 2ea267fa29` exits 0 (tree 1b9457b8a6), with no conflict.
- Packet at this head: Refusals none, Advisories none, carry_audit 0 items, figure_lint 3 resolved / 0 refused, mutation-ledger diff none.
- CI: the `CI code` run 46984570255's gate job 143909209092 prints `PASS` (ev/gate_code_run_143909209092_tail.txt). The `CI edit` run 46984581057's gate job 143855822165 failed with `FAIL run(s) [46984570255] at this head are still being judged; their gate decides` (ev/gate_edit_run_143855822165_tail.txt), a superseded-ordering red rather than a finding. classify keeps the worst gate per suite, so it reads `gate` as pending (ev/classify_poll.log).
- `tests / nightly-status` is red and is not in the owed-reds set. It is neither answered nor a block.
- VERSION, the manifest and RELEASE_NOTES.md are untouched by the PR's own diff. No claim file or golden fixture is in it.

## Findings

- The prior round's three dispositioned items (surviving mutants M10 and M9, and the per-clone `unread.tally` state) stand unchanged, because the code is unchanged. Carry: dismissed: dispositioned in the prior verdict at 6cb92c0abb, and the PR's own diff is byte-identical at this head
